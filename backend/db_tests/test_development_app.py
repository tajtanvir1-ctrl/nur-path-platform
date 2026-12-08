"""Explicit development ASGI entry point, using fixture secrets only."""
import sys
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app, create_development_app


def test_development_factory_requires_opt_in(monkeypatch):
    for key in ('NP_ENV', 'NP_ACCOUNT_RUNTIME_ENABLED'):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(ValueError):
        create_development_app()


def test_private_runtime_is_scoped_to_new_app(monkeypatch):
    monkeypatch.setenv('NP_ENV', 'development')
    monkeypatch.setenv('NP_ACCOUNT_RUNTIME_ENABLED', '1')
    monkeypatch.setenv('NP_NEON_IDENTITY_PASSWORD', 'fixture-identity@/:')
    monkeypatch.setenv('NP_NEON_MEMBER_PASSWORD', 'fixture-member@/:')
    instance = create_development_app()
    assert not hasattr(app.state, 'account_service')
    service = instance.state.account_service
    assert service.resolver.identity_engine.url.password == 'fixture-identity@/:'
    assert service.resolver.member_engine.url.password == 'fixture-member@/:'
    with TestClient(instance) as client:
        assert client.get('/api/v1/account/me').status_code == 401
        assert client.get('/api/v1/health/live').status_code == 200


@pytest.mark.parametrize('key', ['NP_NEON_IDENTITY_PASSWORD', 'NP_NEON_MEMBER_PASSWORD'])
def test_partial_credentials_rejected(monkeypatch, key):
    monkeypatch.setenv('NP_ENV', 'development')
    monkeypatch.setenv('NP_ACCOUNT_RUNTIME_ENABLED', '1')
    for name in ('NP_NEON_IDENTITY_PASSWORD', 'NP_NEON_MEMBER_PASSWORD'):
        monkeypatch.setenv(name, 'fixture')
    monkeypatch.delenv(key)
    with pytest.raises(ValueError, match='configuration rejected'):
        create_development_app()
