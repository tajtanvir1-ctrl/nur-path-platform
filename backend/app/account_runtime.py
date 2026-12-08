"""Explicit development-only account-service composition; never auto-enable live Auth."""
from sqlalchemy import create_engine, event, pool
from sqlalchemy.engine import make_url

from app.account_api import AccountService
from app.account_store import DatabaseAccountStore, IDENTITY_LOGIN, MEMBER_LOGIN
from app.database_config import HOSTNAME, DATABASE, REQUIRED_QUERY
from app.neon_session import NeonSessionVerifier


def _runtime_url(raw, *, role, host, database):
    try:
        if (role not in (IDENTITY_LOGIN, MEMBER_LOGIN)
                or not isinstance(raw, str) or not raw or any(c.isspace() for c in raw)
                or not isinstance(host, str) or not HOSTNAME.fullmatch(host)
                or not isinstance(database, str) or not DATABASE.fullmatch(database)):
            raise ValueError
        url = make_url(raw)
        if (url.drivername != 'postgresql+psycopg' or url.username != role
                or not url.password or url.host != host or url.port != 5432
                or url.database != database or dict(url.query) != REQUIRED_QUERY):
            raise ValueError
        return url
    except Exception:
        raise ValueError('account runtime configuration rejected') from None


def _require_client_tls(connection, _record):
    if connection.pgconn.ssl_in_use is not True:
        raise RuntimeError('account runtime TLS required')


def build_development_account_service(*, environment, enabled, auth_url,
                                      expected_auth_url, identity_url, member_url,
                                      expected_host, expected_database):
    """Construct only for explicit development opt-in and independently pinned targets.

    No credentials are read from requests, no owner URL is accepted, and no network
    is opened during construction. Caller supplies protected secrets; real
    provider session and role-scope acceptance are separate requirements.
    """
    if environment != 'development' or enabled is not True:
        raise ValueError('account runtime disabled')
    verifier = NeonSessionVerifier(auth_url, expected_base_url=expected_auth_url)
    identity = _runtime_url(identity_url, role=IDENTITY_LOGIN,
                            host=expected_host, database=expected_database)
    member = _runtime_url(member_url, role=MEMBER_LOGIN,
                          host=expected_host, database=expected_database)
    if identity.password == member.password:
        raise ValueError('account runtime configuration rejected')
    engines = []
    try:
        for url in (identity, member):
            engine = create_engine(url, poolclass=pool.NullPool, hide_parameters=True,
                                   connect_args={'connect_timeout': 5,
                                                 'application_name': 'nurpath_account_dev'})
            engines.append(engine)
            event.listen(engine, 'connect', _require_client_tls)
        store = DatabaseAccountStore(*engines)
        return AccountService(verifier, store, store.read_locale)
    except Exception:
        for engine in engines:
            try:
                engine.dispose()
            except Exception:
                # Attempt every cleanup without exposing driver error details.
                pass
        raise RuntimeError('account runtime unavailable') from None
