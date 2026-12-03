"""Provision only missing Nur Path development logins using a trusted operator runtime.

Use project-scoped NEON_API_KEY via protected process injection, authenticated gh with
environment-secret access, Python 3.12+ and psycopg 3. No input or output files.
The caller must have direct TLS access to the approved child endpoint.
"""
import json
import os
import secrets
import subprocess
import sys
from urllib.parse import urlencode, urlsplit
from urllib.error import HTTPError
from urllib.request import build_opener, Request, HTTPRedirectHandler

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

PROJECT = 'quiet-pine-36166577'
BRANCH = 'br-muddy-star-bbdbtqt0'
HOST = 'ep-blue-hat-bbcq2heq.c-15.us-east-1.aws.neon.tech'
REPO = 'tajtanvir1-ctrl/nur-path-platform'
ENVIRONMENT = 'nur-path-neon-verification'
ROLES = (
    ('nurpath_identity_login', 'nurpath_identity_reader', 'NP_NEON_IDENTITY_PASSWORD'),
    ('nurpath_member_login', 'nurpath_member_scope', 'NP_NEON_MEMBER_PASSWORD'),
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def neon(path, params=None):
    url = 'https://console.neon.tech/api/v2/projects/' + PROJECT + path
    if params:
        url += '?' + urlencode(params)
    req = Request(url, headers={'Authorization': 'Bearer ' + os.environ['NEON_API_KEY']})
    with build_opener(NoRedirect()).open(req, timeout=20) as response:
        return json.load(response)


def github(args, value=None):
    return subprocess.run(['gh', *args], input=value, text=True, capture_output=True,
                          check=True, timeout=60).stdout


def provision():
    print('Checking approved project metadata')
    project = neon('')['project']
    print('Checking approved development branch')
    branch = neon('/branches/' + BRANCH)['branch']
    endpoints = neon('/endpoints')['endpoints']
    if (project['id'] != PROJECT or branch['id'] != BRANCH or branch['name'] != 'nur-path-dev'
            or branch['project_id'] != PROJECT or not branch.get('parent_id')
            or branch['default'] or branch['protected'] or not any(e['branch_id'] == BRANCH and e['host'] == HOST
            and e['type'] == 'read_write' for e in endpoints)):
        raise ValueError('unexpected target')
    print('Target identity confirmed')
    databases = neon('/branches/' + BRANCH + '/databases')['databases']
    owner = next(d['owner_name'] for d in databases if d['name'] == 'neondb')
    print('Resolving isolated SQL connection')
    uri = neon('/connection_uri', dict(branch_id=BRANCH, database_name='neondb',
                                        role_name=owner, pooled='false'))['uri']
    if urlsplit(uri).hostname != HOST:
        raise ValueError('unexpected host')
    kwargs = conninfo_to_dict(uri)
    if kwargs.get('dbname') != 'neondb' or kwargs.get('user') != owner:
        raise ValueError('unexpected database')
    prestaged = os.environ.get('NP_PROVISION_PRESTAGED') == '1'
    if not prestaged:
        github(['api', f'repos/{REPO}/environments/{ENVIRONMENT}/secrets/public-key'])
    print('Opening verified TLS provisioning transaction')
    with psycopg.connect(host=HOST, dbname='neondb', user=owner, password=kwargs['password'],
                         sslmode='verify-full', sslrootcert='system', connect_timeout=10) as conn:
        print("TLS transaction connected")
        conn.execute("SELECT pg_advisory_xact_lock(hashtext('nurpath.development.account_roles'))")
        if conn.execute('SELECT current_database(), session_user').fetchone() != ('neondb', owner):
            raise ValueError('unexpected SQL target')
        print("Target SQL identity and transaction lock confirmed")
        changes = []
        for login, group, secret in ROLES:
            group_flags = conn.execute("""SELECT rolcanlogin, rolsuper, rolbypassrls, rolcreaterole,
                rolcreatedb, rolreplication FROM pg_roles WHERE rolname=%s""", (group,)).fetchone()
            if group_flags != (False,) * 6:
                raise ValueError('group precondition failed')
            if conn.execute('SELECT 1 FROM pg_roles WHERE rolname=%s', (login,)).fetchone():
                print(login, 'already exists; retained for protected verification')
                continue
            password = os.environ.get(secret, '') if prestaged else secrets.token_urlsafe(48)
            if len(password) < 48:
                raise ValueError('protected credential missing')
            print("Preparing isolated login", login)
            verifier = conn.pgconn.encrypt_password(password.encode(), login.encode(), b'scram-sha-256')
            conn.execute(sql.SQL('CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER NOBYPASSRLS '
                                 'NOCREATEROLE NOCREATEDB NOREPLICATION PASSWORD {}').format(
                                     sql.Identifier(login), sql.Literal(verifier.decode())))
            conn.execute(sql.SQL('GRANT {} TO {} WITH ADMIN FALSE, INHERIT FALSE, SET TRUE').format(
                sql.Identifier(group), sql.Identifier(login)))
            changes.append((secret, password))
            if prestaged:
                # Neon password synchronization processes one role per transaction.
                # Both passwords are already protected; repeat retains prior roles.
                conn.commit()
                conn.execute("SELECT pg_advisory_xact_lock(hashtext('nurpath.development.account_roles'))")
        # On a secret-store failure SQL rolls back. An already-staged password is
        # inert and a retry replaces it only while its login is absent.
        for secret, password in ([] if prestaged else changes):
            github(['secret', 'set', secret, '--repo', REPO, '--env', ENVIRONMENT], password)
    print('Development provisioning transaction completed; run protected connection verification.')


if __name__ == '__main__':
    try:
        provision()
    except HTTPError as error:
        sys.exit('BLOCKED: Neon API HTTP ' + str(error.code))
    except Exception as error:
        print('Failure category:', type(error).__name__, 'SQLSTATE:', getattr(error, 'sqlstate', None))
        for marker in ('permission denied', 'unsupported', 'password', 'sslrootcert', 'root certificate', 'certificate verify failed'):
            if marker in str(error).lower():
                print('Diagnostic category:', marker)
        sys.exit('BLOCKED: development target, credentials, SQL or secret-store precondition failed')
