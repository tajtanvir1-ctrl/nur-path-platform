"""Server-only account store with independent least-privilege database connections.

No provider or external database configuration is implicitly enabled.
"""
from contextlib import contextmanager
from sqlalchemy import text
from app.auth_boundary import AccessDenied, Principal
from app.identity_repository import DatabasePrincipalResolver, read_preferences

IDENTITY_LOGIN = 'nurpath_identity_login'
MEMBER_LOGIN = 'nurpath_member_login'
IDENTITY_GROUP = 'nurpath_identity_reader'
MEMBER_GROUP = 'nurpath_member_scope'

_SCOPE_SQL = text("""
SELECT current_user = :login AND session_user = :login AS correct_login,
       pg_has_role(current_user, :group_name, 'MEMBER') AS required_group,
       NOT pg_has_role(current_user, :other_group, 'MEMBER') AS isolated_group,
       NOT EXISTS (
           SELECT 1 FROM pg_roles r WHERE pg_has_role(current_user, r.oid, 'MEMBER')
             AND (r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication)
       ) AS unprivileged
""")


class DatabaseAccountStore:
    def __init__(self, identity_engine, member_engine):
        if identity_engine is member_engine:
            raise ValueError('separate account engines required')
        self.identity_engine = identity_engine
        self.member_engine = member_engine

    @staticmethod
    @contextmanager
    def _scope(engine, *, identity: bool):
        login, group, other = ((IDENTITY_LOGIN, IDENTITY_GROUP, MEMBER_GROUP) if identity
                               else (MEMBER_LOGIN, MEMBER_GROUP, IDENTITY_GROUP))
        with engine.begin() as conn:
            conn.execute(text('SET TRANSACTION READ ONLY'))
            row = conn.execute(_SCOPE_SQL, {'login': login, 'group_name': group,
                                           'other_group': other}).mappings().one()
            if not all(row[k] is True for k in ('correct_login', 'required_group',
                                               'isolated_group', 'unprivileged')):
                raise AccessDenied('access denied')
            # Fixed allowlist, never derived from request input.
            conn.execute(text('SET LOCAL ROLE nurpath_identity_reader' if identity
                              else 'SET LOCAL ROLE nurpath_member_scope'))
            yield conn

    def resolve(self, issuer: str, subject: str) -> Principal | None:
        with self._scope(self.identity_engine, identity=True) as conn:
            return DatabasePrincipalResolver(conn).resolve(issuer, subject)

    def read_locale(self, actor: Principal) -> str | None:
        with self._scope(self.member_engine, identity=False) as conn:
            return read_preferences(conn, actor)
