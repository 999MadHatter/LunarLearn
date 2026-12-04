from django.apps import AppConfig


class SchoolConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'school'

    def ready(self):
        import school.signals  # noqa: F401
        # Wasmer after_deploy can miss migrations if the instance is new.
        # Run migrate once at startup so SQLite tables always exist.
        import os
        if os.environ.get('SKIP_AUTO_MIGRATE') == '1':
            return
        try:
            from django.core.management import call_command
            call_command('migrate', interactive=False, verbosity=0)
        except Exception as exc:
            # Don't crash the app if migrate fails; logs will show it.
            print(f'[subject] auto-migrate warning: {exc}')
