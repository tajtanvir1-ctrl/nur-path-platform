"""Server-only identity mapping and owner-scoped preferences; no login roles."""
from alembic import op
import sqlalchemy as sa

revision = '0002_identity_access'
down_revision = '0001_identity_foundation'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'principal_roles',
        sa.Column('principal_id', sa.Uuid(), sa.ForeignKey('nurpath.principals.id'), primary_key=True),
        sa.Column('role', sa.String(16), primary_key=True),
        sa.CheckConstraint("role IN ('member', 'scholar', 'admin')", name='ck_principal_role'),
        schema='nurpath',
    )
    op.execute('REVOKE ALL ON TABLE nurpath.principal_roles FROM PUBLIC')
    op.execute('ALTER TABLE nurpath.principal_roles ENABLE ROW LEVEL SECURITY')
    op.execute('ALTER TABLE nurpath.principal_roles FORCE ROW LEVEL SECURITY')
    for role in ('nurpath_identity_reader', 'nurpath_member_scope'):
        op.execute(f'CREATE ROLE {role} NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB NOREPLICATION')
        op.execute(f'GRANT USAGE ON SCHEMA nurpath TO {role}')
    # Identity mapping is a trusted server-only function, never a client SQL role.
    for table in ('principals', 'external_identities', 'principal_roles'):
        op.execute(f'GRANT SELECT ON nurpath.{table} TO nurpath_identity_reader')
        op.execute(f'CREATE POLICY identity_lookup ON nurpath.{table} FOR SELECT TO nurpath_identity_reader USING (true)')
    op.execute('GRANT SELECT ON nurpath.principals, nurpath.preferences TO nurpath_member_scope')
    op.execute('GRANT UPDATE (locale, updated_at) ON nurpath.preferences TO nurpath_member_scope')
    owner = "id::text = current_setting('nurpath.principal_id', true) AND state = 'active'"
    op.execute(f'CREATE POLICY own_active_principal ON nurpath.principals FOR SELECT TO nurpath_member_scope USING ({owner})')
    pref = """principal_id::text = current_setting('nurpath.principal_id', true)
        AND EXISTS (SELECT 1 FROM nurpath.principals p WHERE p.id = preferences.principal_id AND p.state = 'active')"""
    op.execute(f'CREATE POLICY own_preferences_read ON nurpath.preferences FOR SELECT TO nurpath_member_scope USING ({pref})')
    op.execute(f'CREATE POLICY own_preferences_update ON nurpath.preferences FOR UPDATE TO nurpath_member_scope USING ({pref}) WITH CHECK ({pref})')


def downgrade():
    raise RuntimeError('Destructive downgrade disabled; use reviewed recovery plan')
