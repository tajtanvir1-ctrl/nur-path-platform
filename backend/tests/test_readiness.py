from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app import readiness
from app.main import app

client = TestClient(app)
PATH = '/api/v1/health/ready'
CONFIG = {'NP_ENV': 'development', 'NP_DB_READINESS_ENABLED': '1',
          'NP_DB_RUNTIME_URL': 'fixture-only', 'NP_DB_EXPECTED_HOST': 'db.example.invalid',
          'NP_DB_EXPECTED_DATABASE': 'neondb'}


@pytest.fixture
def configured(monkeypatch):
    for key, value in CONFIG.items():
        monkeypatch.setenv(key, value)
    probe = Mock()
    monkeypatch.setattr(readiness, 'probe_database', probe)
    return probe


def test_ready_on_success(configured):
    response = client.get(PATH)
    assert response.status_code == 200
    assert response.json() == {'status': 'ready'}
    configured.assert_called_once_with('fixture-only', expected_host='db.example.invalid',
                                       expected_database='neondb')


@pytest.mark.parametrize('key', list(CONFIG))
def test_missing_configuration_fails_closed(configured, monkeypatch, key):
    monkeypatch.delenv(key)
    response = client.get(PATH)
    assert response.status_code == 503
    assert response.json() == {'status': 'not_ready'}
    configured.assert_not_called()


@pytest.mark.parametrize('environment', ['production', 'staging', 'test'])
def test_other_environments_not_enabled(configured, monkeypatch, environment):
    monkeypatch.setenv('NP_ENV', environment)
    assert client.get(PATH).status_code == 503
    configured.assert_not_called()


def test_failure_redacted_and_recovery(configured):
    configured.side_effect = [RuntimeError('fixture-secret'), None, RuntimeError('fixture-secret')]
    for code in (503, 200, 503):
        response = client.get(PATH)
        assert response.status_code == code
        assert 'fixture-secret' not in response.text
    assert configured.call_count == 3


def test_liveness_does_not_probe(configured):
    assert client.get('/api/v1/health/live').status_code == 200
    configured.assert_not_called()
