"""
WSGI config for Subject.
Exposes both `application` (Django default) and `app` (Wasmer examples).
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
app = application  # alias used by some Wasmer Django templates
