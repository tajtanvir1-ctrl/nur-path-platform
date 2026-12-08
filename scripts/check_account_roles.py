"""Read-only development acceptance probe. Emit status only, even on driver failure."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from sqlalchemy import text
from app.main import create_development_app


def check_roles():
    store = create_development_app().state.account_service.resolver
    for engine, identity in ((store.identity_engine, True), (store.member_engine, False)):
        with store._scope(engine, identity=identity) as conn:
            # _scope verifies session identity and group separation before SET LOCAL ROLE.
            flags = conn.execute(text("""
                SELECT count(*) = 4 AND bool_and(c.relrowsecurity AND c.relforcerowsecurity)
                    AND NOT bool_or(pg_has_role(session_user, c.relowner, 'MEMBER'))
                    AND NOT bool_or(pg_has_role(session_user, n.nspowner, 'MEMBER'))
                    AND NOT has_schema_privilege(current_user, 'nurpath', 'CREATE')
                FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'nurpath' AND c.relkind = 'r'
                  AND c.relname IN ('principals','preferences','external_identities','principal_roles')
            """)).scalar_one()
            if flags is not True:
                raise RuntimeError('role scope rejected')
            if not identity:
                visible = conn.execute(text(
                    'SELECT EXISTS (SELECT 1 FROM nurpath.preferences)')).scalar_one()
                if visible is not False:
                    raise RuntimeError('unscoped preference visibility')


if __name__ == '__main__':
    try:
        check_roles()
    except Exception:
        sys.exit('FAIL: protected development account role check')
    print('PASS: authenticated identity/member scopes, ownership, forced RLS and default visibility')
