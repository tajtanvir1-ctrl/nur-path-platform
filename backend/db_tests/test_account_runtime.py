"""Configuration-only tests; no real credentials, network or live activation."""
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from sqlalchemy import pool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.account_runtime import build_development_account_service, _require_client_tls
from app.account_api import AccountService

HOST = 'ep-fixture.example.neon.tech'
AUTH = 'https://ep-fixture.neonauth.c-15.us-east-1.aws.neon.tech/neondb/auth'
Q = '?sslmode=verify-full&sslrootcert=system'


def config():
    return dict(environment='development', enabled=True, auth_url=AUTH,
                expected_auth_url=AUTH, expected_host=HOST, expected_database='neondb',
                identity_url=f'postgresql+psycopg://nurpath_identity_login:fixture-one@{HOST}:5432/neondb{Q}',
                member_url=f'postgresql+psycopg://nurpath_member_login:fixture-two@{HOST}:5432/neondb{Q}')


def test_explicit_composition_separate_engines_and_tls():
    a, b = Mock(), Mock()
    with patch('app.account_runtime.create_engine', side_effect=[a,b]) as make, patch('app.account_runtime.event.listen') as listen:
        service = build_development_account_service(**config())
        assert isinstance(service, AccountService)
        assert service.resolver.identity_engine is a
        assert service.resolver.member_engine is b
        assert service.read_locale.__self__ is service.resolver
        assert make.call_count == 2
        for call in make.call_args_list:
            assert call.kwargs['poolclass'] is pool.NullPool
            assert call.kwargs['hide_parameters'] is True
        assert listen.call_count == 2
        assert all(c.args[1:] == ('connect', _require_client_tls) for c in listen.call_args_list)


@pytest.mark.parametrize('field,value', [
    ('environment','production'), ('enabled',False), ('enabled',1),
    ('expected_host','wrong.example.com'), ('expected_database','other'),
    ('expected_auth_url', AUTH.replace('fixture','other')),
    ('identity_url',f'postgresql+psycopg://neondb_owner:fixture-secret@{HOST}:5432/neondb{Q}'),
    ('member_url',f'postgresql+psycopg://nurpath_identity_login:fixture-secret@{HOST}:5432/neondb{Q}'),
    ('member_url',f'postgresql+psycopg://nurpath_member_login:fixture-one@{HOST}:5432/neondb{Q}'),
    ('member_url',f'postgresql+psycopg://nurpath_member_login:fixture-secret@{HOST}:5432/neondb?sslmode=require'),
    ('member_url',f'postgresql+psycopg://nurpath_member_login:fixture-secret@{HOST}:5432/neondb{Q}&options=-csearch_path%3Dpublic'),
])
def test_reject_before_engine_creation(field,value):
    cfg = config()
    cfg[field] = value
    with patch('app.account_runtime.create_engine') as make, pytest.raises(ValueError) as failure:
        build_development_account_service(**cfg)
    assert 'fixture-secret' not in str(failure.value)
    make.assert_not_called()


def test_tls_guard():
    connection = Mock()
    connection.pgconn.ssl_in_use = False
    with pytest.raises(RuntimeError):
        _require_client_tls(connection, None)
    connection.pgconn.ssl_in_use = True
    _require_client_tls(connection, None)


def test_partial_engine_creation_disposes_first():
    engine = Mock()
    with patch('app.account_runtime.create_engine', side_effect=[engine, RuntimeError('fixture-secret')]), patch('app.account_runtime.event.listen'), pytest.raises(RuntimeError,match='^account runtime unavailable$'):
        build_development_account_service(**config())
    engine.dispose.assert_called_once()


def test_cleanup_failure_does_not_leak_or_skip_remaining_engines():
    first, second = Mock(), Mock()
    first.dispose.side_effect = RuntimeError('fixture-private-cleanup')
    with patch('app.account_runtime.create_engine', side_effect=[first, second]), \
            patch('app.account_runtime.event.listen'), \
            patch('app.account_runtime.DatabaseAccountStore', side_effect=RuntimeError('fixture-private-store')), \
            pytest.raises(RuntimeError, match='^account runtime unavailable$') as failure:
        build_development_account_service(**config())
    first.dispose.assert_called_once()
    second.dispose.assert_called_once()
    assert failure.value.__suppress_context__ is True
