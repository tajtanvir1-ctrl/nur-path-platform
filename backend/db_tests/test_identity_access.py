"""Real PostgreSQL integration, disposable CI only. No cloud writes."""
import os
from pathlib import Path
import sys
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.auth_boundary import Principal, Role, AccessDenied
from app.identity_repository import DatabasePrincipalResolver, read_preferences, bind_member_context


def test_authoritative_mapping_and_owner_isolation():
    if os.environ.get('NP_DB_ALLOW_CI_MIGRATIONS') != '1':
        pytest.skip('Disposable PostgreSQL CI not supplied')
    url = make_url(os.environ['NP_DB_MIGRATION_URL'])
    assert (url.drivername, url.host, url.port, url.database, url.username, dict(url.query)) == (
        'postgresql+psycopg', '127.0.0.1', 5432, 'nurpath_ci', 'nurpath_ci', {})
    command.upgrade(Config(str(ROOT / 'alembic.ini')), 'head')
    engine = create_engine(url, hide_parameters=True)
    a, b, disabled = uuid4(), uuid4(), uuid4()
    issuer = 'https://issuer.invalid'
    try:
        with engine.connect() as c:
            assert tuple(c.execute(text('SELECT current_database(), current_user')).one()) == ('nurpath_ci', 'nurpath_ci')
            for uid, state, locale, role in ((a, 'active', 'bn', 'member'), (b, 'active', 'en', 'admin'), (disabled, 'disabled', 'ar', 'member')):
                c.execute(text('INSERT INTO nurpath.principals(id,state) VALUES (:id,:state)'), {'id': uid, 'state': state})
                c.execute(text('INSERT INTO nurpath.external_identities VALUES (:issuer,:subject,:id)'), {'issuer': issuer, 'subject': str(uid), 'id': uid})
                c.execute(text('INSERT INTO nurpath.principal_roles VALUES (:id,:role)'), {'id': uid, 'role': role})
                c.execute(text('INSERT INTO nurpath.preferences(principal_id,locale) VALUES (:id,:locale)'), {'id': uid, 'locale': locale})
            c.execute(text('SET LOCAL ROLE nurpath_identity_reader'))
            resolver = DatabasePrincipalResolver(c)
            actor = resolver.resolve(issuer, str(a))
            admin = resolver.resolve(issuer, str(b))
            assert actor == Principal(a, True, frozenset({Role.MEMBER}))
            assert admin == Principal(b, True, frozenset({Role.ADMIN}))
            assert resolver.resolve(issuer, str(disabled)) is None
            assert resolver.resolve('https://wrong.invalid', str(a)) is None
            assert resolver.resolve(issuer, "' OR true --") is None
            with pytest.raises(DBAPIError), c.begin_nested():
                c.execute(text('UPDATE nurpath.principal_roles SET role=\'admin\''))
            with pytest.raises(DBAPIError), c.begin_nested():
                c.execute(text('SELECT * FROM nurpath.preferences'))
            c.execute(text('RESET ROLE'))
            c.execute(text('SET LOCAL ROLE nurpath_member_scope'))
            assert c.execute(text('SELECT count(*) FROM nurpath.preferences')).scalar_one() == 0
            assert read_preferences(c, actor) == 'bn'
            assert c.execute(text('SELECT principal_id FROM nurpath.preferences')).scalars().all() == [a]
            assert c.execute(text("UPDATE nurpath.preferences SET locale='ur' WHERE principal_id=:id"), {'id': b}).rowcount == 0
            assert c.execute(text("UPDATE nurpath.preferences SET locale='ur' WHERE principal_id=:id"), {'id': a}).rowcount == 1
            with pytest.raises(DBAPIError), c.begin_nested():
                c.execute(text('UPDATE nurpath.preferences SET principal_id=:id'), {'id': b})
            with pytest.raises(DBAPIError), c.begin_nested():
                c.execute(text('SELECT * FROM nurpath.external_identities'))
            with pytest.raises(DBAPIError), c.begin_nested():
                c.execute(text('SELECT * FROM nurpath.principal_roles'))
            assert read_preferences(c, admin) == 'en'
            assert c.execute(text('SELECT principal_id FROM nurpath.preferences')).scalars().all() == [b]
            forged_disabled = Principal(disabled, True, frozenset({Role.MEMBER}))
            bind_member_context(c, forged_disabled)
            assert c.execute(text('SELECT count(*) FROM nurpath.preferences')).scalar_one() == 0
            with pytest.raises(AccessDenied):
                resolver.resolve(issuer, str(a))
            c.rollback()
        with engine.begin() as c:
            c.execute(text('SET LOCAL ROLE nurpath_member_scope'))
            assert c.execute(text("SELECT coalesce(current_setting('nurpath.principal_id', true), '')")).scalar_one() == ''
            assert c.execute(text('SELECT count(*) FROM nurpath.preferences')).scalar_one() == 0
    finally:
        engine.dispose()
