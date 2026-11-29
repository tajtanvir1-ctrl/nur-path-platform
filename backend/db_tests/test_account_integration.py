"""Real disposable PostgreSQL + FastAPI + synthetic signed tokens.

The session-purpose callback is a test fixture, not Neon provider verification.
"""
import os
import secrets
import sys
from pathlib import Path
from time import time
from uuid import uuid4

import jwt
import pytest
from alembic import command
from alembic.config import Config
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, pool, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.account_api import AccountService
from app.account_store import DatabaseAccountStore
from app.auth_boundary import AccessDenied
from app.jwt_boundary_adapter import JwtBoundaryAdapter
from app.jwt_verifier import JwtProof
from app.main import app

PATH = '/api/v1/account/me'
ISSUER = 'https://integration.invalid'
AUDIENCE = 'nurpath-integration'


@pytest.fixture
def environment():
    if os.environ.get('NP_DB_ALLOW_CI_MIGRATIONS') != '1':
        pytest.skip('Disposable PostgreSQL CI not supplied')
    url = make_url(os.environ['NP_DB_MIGRATION_URL'])
    assert (url.drivername, url.host, url.port, url.database, url.username, dict(url.query)) == (
        'postgresql+psycopg', '127.0.0.1', 5432, 'nurpath_ci', 'nurpath_ci', {})
    command.upgrade(Config(str(ROOT / 'alembic.ini')), 'head')
    owner = create_engine(url, poolclass=pool.NullPool, hide_parameters=True)
    engines = []
    a, b, disabled = uuid4(), uuid4(), uuid4()
    try:
        with owner.begin() as c:
            assert tuple(c.execute(text('SELECT current_database(), current_user')).one()) == ('nurpath_ci', 'nurpath_ci')
            for name, group in (('nurpath_identity_login','nurpath_identity_reader'),
                                ('nurpath_member_login','nurpath_member_scope')):
                password = secrets.token_hex(32)
                # Generated disposable test-only hex, fixed identifiers, never external credentials.
                c.execute(text(f"CREATE ROLE {name} LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD '{password}'"))
                c.execute(text(f'GRANT {group} TO {name}'))
                engines.append(create_engine(url.set(username=name,password=password),
                                             poolclass=pool.NullPool, hide_parameters=True))
            for uid, state, locale, role in ((a,'active','bn','member'),(b,'active','en','admin'),
                                             (disabled,'disabled','ar','member')):
                c.execute(text('INSERT INTO nurpath.principals(id,state) VALUES (:id,:state)'), {'id':uid,'state':state})
                c.execute(text('INSERT INTO nurpath.external_identities VALUES (:iss,:sub,:id)'), {'iss':ISSUER,'sub':str(uid),'id':uid})
                c.execute(text('INSERT INTO nurpath.principal_roles VALUES (:id,:role)'), {'id':uid,'role':role})
                c.execute(text('INSERT INTO nurpath.preferences(principal_id,locale) VALUES (:id,:locale)'), {'id':uid,'locale':locale})
        yield owner, engines, a, b, disabled
    finally:
        for engine in engines:
            engine.dispose()
        owner.dispose()


def test_real_http_database_account_isolation(environment, monkeypatch):
    owner, engines, a, b, disabled = environment
    store = DatabaseAccountStore(*engines)
    key = Ed25519PrivateKey.generate()
    sessions = {str(a), str(b), str(disabled)}
    proof = JwtProof(ISSUER, AUDIENCE, 'integration-key', key.public_key(),
                     lambda claims: claims.get('purpose') == 'session-fixture' and claims['sub'] in sessions)
    monkeypatch.setattr(app.state, 'account_service',
                        AccountService(JwtBoundaryAdapter(proof), store, store.read_locale), raising=False)

    def token(uid, *, purpose='session-fixture', signing_key=key):
        now = int(time())
        return jwt.encode(dict(iss=ISSUER,aud=AUDIENCE,sub=str(uid),iat=now,exp=now+120,purpose=purpose),
                          signing_key, algorithm='EdDSA', headers={'kid':'integration-key'})

    def request(raw):
        return client.get(PATH + '?principal_id=' + str(b) + '&role=admin',
                          headers={'Authorization':'Bearer ' + raw})

    with TestClient(app) as client:
        assert client.get(PATH).status_code == 401
        response = request(token(a))
        assert response.status_code == 200
        assert response.json() == {'id':str(a),'roles':['member'],'locale':'bn'}
        assert response.headers['cache-control'] == 'no-store'
        response = request(token(b))
        assert response.status_code == 200
        assert response.json() == {'id':str(b),'roles':['admin'],'locale':'en'}
        assert request(token(disabled)).status_code == 401
        assert request(token(uuid4())).status_code == 401
        assert request(token(a, purpose='oauth-fixture')).status_code == 401
        assert request(token(a, signing_key=Ed25519PrivateKey.generate())).status_code == 401
        sessions.remove(str(a))
        assert request(token(a)).status_code == 401

    # Independent login credentials cannot switch into the other group or
    # read its protected tables; owner credentials are not valid runtime input.
    for engine, forbidden in zip(engines, ('nurpath_member_scope','nurpath_identity_reader')):
        with engine.connect() as c:
            with pytest.raises(DBAPIError):
                c.execute(text('SET ROLE ' + forbidden))
    with pytest.raises(AccessDenied):
        DatabaseAccountStore(owner, engines[1]).resolve(ISSUER,str(b))
    with pytest.raises(AccessDenied):
        DatabaseAccountStore(engines[1], engines[0]).resolve(ISSUER,str(b))
