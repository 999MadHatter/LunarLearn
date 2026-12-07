"""
Auto-migrate on first request when core tables are missing.
Must run BEFORE SessionMiddleware.
"""


class EnsureMigratedMiddleware:
    _checked = False

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not EnsureMigratedMiddleware._checked:
            self._run_migrate_if_needed()
            EnsureMigratedMiddleware._checked = True
        else:
            # Occasionally re-check (Wasmer can wipe /tmp between instances)
            try:
                from django.db import connection
                tables = connection.introspection.table_names()
                if 'auth_user' not in tables:
                    self._run_migrate_if_needed()
            except Exception:
                self._run_migrate_if_needed()
        return self.get_response(request)

    @staticmethod
    def _run_migrate_if_needed():
        try:
            from django.db import connection
            tables = connection.introspection.table_names()
            if 'django_session' in tables and 'auth_user' in tables:
                return
        except Exception as e:
            print(f'[subject] table check failed: {e}')
        try:
            from django.core.management import call_command
            call_command('migrate', interactive=False, verbosity=1)
            print('[subject] migrate completed')
        except Exception as e:
            print(f'[subject] migrate failed: {e}')
