"""Ensure Django tables exist on ephemeral SQLite (Wasmer /tmp)."""
from django.db import connection, OperationalError
from django.db.utils import ProgrammingError


def tables():
    try:
        return set(connection.introspection.table_names())
    except Exception:
        return set()


def needs_migrate():
    t = tables()
    return 'auth_user' not in t or 'django_session' not in t


def run_migrate():
    """Run migrate; return (ok: bool, message: str)."""
    from django.core.management import call_command
    from io import StringIO
    out = StringIO()
    err = StringIO()
    try:
        call_command('migrate', interactive=False, verbosity=2, stdout=out, stderr=err)
        if needs_migrate():
            # Last resort for broken migration graph on empty DB
            call_command('migrate', interactive=False, run_syncdb=True, verbosity=2, stdout=out, stderr=err)
        ok = not needs_migrate()
        msg = out.getvalue() + err.getvalue()
        return ok, msg or ('ok' if ok else 'tables still missing')
    except Exception as e:
        return False, f'{type(e).__name__}: {e}\n{out.getvalue()}\n{err.getvalue()}'


def ensure_db():
    if not needs_migrate():
        return True, 'already migrated'
    return run_migrate()
