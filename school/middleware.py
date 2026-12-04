"""
Auto-migrate on first request when SQLite has no tables.
Must run BEFORE SessionMiddleware (django_session required).
"""


class EnsureMigratedMiddleware:
    _checked = False

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not EnsureMigratedMiddleware._checked:
            EnsureMigratedMiddleware._checked = True
            try:
                from django.db import connection
                tables = connection.introspection.table_names()
                if 'django_session' not in tables or 'auth_user' not in tables:
                    from django.core.management import call_command
                    call_command('migrate', interactive=False, verbosity=0)
            except Exception as e:
                print(f'[subject] auto-migrate error: {e}')
                try:
                    from django.core.management import call_command
                    call_command('migrate', interactive=False, verbosity=0)
                except Exception as e2:
                    print(f'[subject] migrate retry failed: {e2}')
        return self.get_response(request)
