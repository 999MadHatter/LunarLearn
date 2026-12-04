"""
Ensure database tables exist on the first request.
Wasmer SQLite at /tmp starts empty; after_deploy migrate can miss.
"""


class EnsureMigratedMiddleware:
    _checked = False

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not EnsureMigratedMiddleware._checked:
            EnsureMigratedMiddleware._checked = True
            try:
                from django.contrib.auth.models import User
                User.objects.exists()
            except Exception:
                try:
                    from django.core.management import call_command
                    call_command('migrate', interactive=False, verbosity=1)
                except Exception as e:
                    print(f'[subject] migrate-on-request failed: {e}')
        return self.get_response(request)
