"""Disposable PostgreSQL + FastAPI with synthetic JWT and managed session fixtures.

Neither the JWT callback nor the mock managed HTTP transport is live provider proof.
"""
from datetime import datetime, timedelta, timezone
import os
import secrets
import sys
from pathlib import Path
from time import time
from uuid import uuid4

import httpx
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
from app.neon_session import NeonSessionVerifier

PATH = '/api/v1/account/me'
ISSUER = 'https://ep-fixture.neonauth.c-15.us-east-1.aws.neon.tech/neondb/auth'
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

    _verify_managed_session_http(store, a, b, disabled, monkeypatch)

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


def _verify_managed_session_http(store, a, b, disabled, monkeypatch):
    """Exercise real database roles/RLS through the managed session adapter.

    Reuse the same disposable database fixture; no cloud requests or credentials.
    """
    unknown = uuid4()
    revoked = set()
    calls = []
    subjects = {'fixture-a': a, 'fixture-b': b,
                'fixture-disabled': disabled, 'fixture-unknown': unknown,
                'fixture-unverified': a, 'fixture-expired': a,
                'fixture-mismatch': a, 'fixture-banned': a}

    def handle(request):
        assert request.url.path == '/neondb/auth/get-session'
        assert request.url.params['disableCookieCache'] == 'true'
        assert 'cookie' not in request.headers
        token = request.headers['authorization'].removeprefix('Bearer ')
        calls.append(token)
        if token in revoked or token not in subjects:
            return httpx.Response(200, json=None)
        subject = str(subjects[token])
        expiry = datetime.now(timezone.utc) + timedelta(
            seconds=-60 if token == 'fixture-expired' else 120)
        return httpx.Response(200, json={
            'user': {'id': subject, 'emailVerified': token != 'fixture-unverified',
                     'role': 'admin', 'banned': token == 'fixture-banned'},
            'session': {'id': 'fixture-session',
                        'userId': str(b) if token == 'fixture-mismatch' else subject,
                        'expiresAt': expiry.isoformat()},
        }, headers={'Set-Cookie': 'fixture=must-not-reuse'})

    verifier = NeonSessionVerifier(ISSUER, expected_base_url=ISSUER,
                                   transport=httpx.MockTransport(handle))
    monkeypatch.setattr(app.state, 'account_service',
                        AccountService(verifier, store, store.read_locale), raising=False)
    with TestClient(app) as client:
        def request(token):
            return client.get(PATH + '?principal_id=' + str(b) + '&role=admin',
                              headers={'Authorization': 'Bearer ' + token})
        assert client.get(PATH).status_code == 401
        assert calls == []
        member = request('fixture-a')
        assert member.status_code == 200
        assert member.json() == {'id': str(a), 'roles': ['member'], 'locale': 'bn'}
        assert member.headers['cache-control'] == 'no-store'
        admin = request('fixture-b')
        assert admin.status_code == 200
        assert admin.json() == {'id': str(b), 'roles': ['admin'], 'locale': 'en'}
        for token in ('fixture-disabled', 'fixture-unknown', 'fixture-unverified',
                      'fixture-expired', 'fixture-mismatch', 'fixture-banned', 'fixture-invalid'):
            response = request(token)
            assert response.status_code == 401
            assert response.json() == {'detail': 'authentication rejected'}
            assert response.headers['cache-control'] == 'no-store'
        revoked.add('fixture-a')
        assert request('fixture-a').status_code == 401
        assert calls.count('fixture-a') == 2
        assert request('fixture-b').status_code == 200
