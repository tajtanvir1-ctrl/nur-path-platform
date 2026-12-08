"""Server-only SQL repositories. Never give these group roles to clients."""
from uuid import UUID
from sqlalchemy import text
from app.auth_boundary import Principal, Role, AccessDenied, require_owner


class DatabasePrincipalResolver:
    def __init__(self, connection):
        self.connection = connection

    def resolve(self, issuer: str, subject: str) -> Principal | None:
        conn = self.connection
        if not conn.in_transaction() or conn.execute(text('SELECT current_user')).scalar_one() != 'nurpath_identity_reader':
            raise AccessDenied('access denied')
        rows = conn.execute(text("""
            SELECT p.id, p.state, r.role
            FROM nurpath.external_identities i
            JOIN nurpath.principals p ON p.id = i.principal_id
            JOIN nurpath.principal_roles r ON r.principal_id = p.id
            WHERE i.issuer = :issuer AND i.subject = :subject
        """), {'issuer': issuer, 'subject': subject}).all()
        if not rows or rows[0].state != 'active':
            return None
        return Principal(rows[0].id, True, frozenset(Role(row.role) for row in rows))


def bind_member_context(connection, principal: Principal) -> None:
    # A trusted server binds an authenticated actor, never a request-supplied UUID.
    require_owner(principal, principal.id if isinstance(principal, Principal) else UUID(int=0))
    if not connection.in_transaction() or connection.execute(text('SELECT current_user')).scalar_one() != 'nurpath_member_scope':
        raise AccessDenied('access denied')
    connection.execute(text("SELECT set_config('nurpath.principal_id', :id, true)"),
                       {'id': str(principal.id)})


def read_preferences(connection, principal: Principal) -> str | None:
    bind_member_context(connection, principal)
    return connection.execute(text('SELECT locale FROM nurpath.preferences WHERE principal_id = :id'),
                              {'id': principal.id}).scalar_one_or_none()
