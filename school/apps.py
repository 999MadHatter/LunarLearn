from django.apps import AppConfig


class SchoolConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'school'

    def ready(self):
        # Import signals so they are registered when the app starts
        import school.signals  # noqa: F401
