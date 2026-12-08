from time import time
from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.auth_boundary import Principal, Role, VerifiedIdentity
from app.account_api import AccountService
from app.main import app

PATH = '/api/v1/account/me'
ACTOR = Principal(UUID(int=1), True, frozenset({Role.MEMBER}))
AUTH = {'Authorization': 'Bearer fixture-token'}


@pytest.fixture
def configured(monkeypatch):
    verifier = Mock()
    verifier.verify.return_value = VerifiedIdentity('https://issuer.invalid', 'fixture', int(time()) + 60)
    resolver = Mock()
    resolver.resolve.return_value = ACTOR
    locale = Mock(return_value='bn')
    monkeypatch.setattr(app.state, 'account_service', AccountService(verifier, resolver, locale), raising=False)
    return verifier, resolver, locale


def test_unconfigured_is_unavailable(monkeypatch):
    monkeypatch.setattr(app.state, 'account_service', None, raising=False)
    r = TestClient(app).get(PATH, headers=AUTH)
    assert r.status_code == 503 and r.json() == {'detail': 'account unavailable'}
    assert r.headers['cache-control'] == 'no-store'


def test_current_account_only(configured):
    verifier, resolver, locale = configured
    r = TestClient(app).get(PATH + '?principal_id=00000000-0000-0000-0000-000000000002&role=admin', headers=AUTH)
    assert r.status_code == 200
    assert r.json() == {'id': str(ACTOR.id), 'roles': ['member'], 'locale': 'bn'}
    assert r.headers['cache-control'] == 'no-store'
    verifier.verify.assert_called_once_with('fixture-token')
    resolver.resolve.assert_called_once_with('https://issuer.invalid', 'fixture')
    locale.assert_called_once_with(ACTOR)


@pytest.mark.parametrize('headers', [[], [('Authorization','Basic fixture')],
    [('Authorization','Bearer a'), ('Authorization','Bearer b')],
    [('Authorization','Bearer a, Bearer b')]])
def test_invalid_header_denied(configured, headers):
    verifier, resolver, locale = configured
    r = TestClient(app).get(PATH, headers=headers)
    assert r.status_code == 401 and r.json() == {'detail': 'authentication rejected'}
    assert r.headers['www-authenticate'] == 'Bearer'
    assert r.headers['cache-control'] == 'no-store'
    verifier.verify.assert_not_called()
    resolver.resolve.assert_not_called()
    locale.assert_not_called()


@pytest.mark.parametrize('failure', ['verifier', 'disabled', 'unmapped'])
def test_invalid_identity_denied(configured, failure):
    verifier, resolver, locale = configured
    if failure == 'verifier':
        verifier.verify.side_effect = RuntimeError('fixture-secret')
    elif failure == 'disabled':
        resolver.resolve.return_value = Principal(ACTOR.id, False, ACTOR.roles)
    else:
        resolver.resolve.return_value = None
    r = TestClient(app).get(PATH, headers=AUTH)
    assert r.status_code == 401 and 'fixture-secret' not in r.text
    locale.assert_not_called()


@pytest.mark.parametrize('failure', ['exception', None, 'invalid'])
def test_missing_or_unavailable_preferences_fail_closed(configured, failure):
    _, _, locale = configured
    if failure == 'exception':
        locale.side_effect = RuntimeError('fixture-secret')
    else:
        locale.return_value = failure
    r = TestClient(app).get(PATH, headers=AUTH)
    assert r.status_code == 503 and r.json() == {'detail': 'account unavailable'}
    assert r.headers['cache-control'] == 'no-store'
