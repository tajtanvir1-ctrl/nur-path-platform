"""Development-only readiness; missing configuration or probe failure is not ready."""
import os


def probe_database(raw: str, *, expected_host: str, expected_database: str) -> None:
    # Keep the default, unconfigured health shell usable without database extras.
    from app.database_probe import probe_runtime_database
    probe_runtime_database(raw, expected_host=expected_host,
                           expected_database=expected_database)


def database_ready() -> bool:
    if (os.environ.get('NP_ENV') != 'development'
            or os.environ.get('NP_DB_READINESS_ENABLED') != '1'):
        return False
    try:
        raw = os.environ['NP_DB_RUNTIME_URL']
        host = os.environ['NP_DB_EXPECTED_HOST']
        database = os.environ['NP_DB_EXPECTED_DATABASE']
        probe_database(raw, expected_host=host, expected_database=database)
    except Exception:
        # Do not disclose connection strings, network errors or database internals.
        return False
    return True
