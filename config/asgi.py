"""
ASGI config for Subject.
Used by uvicorn on Wasmer Edge.
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()

# Ensure DB tables exist (Wasmer /tmp SQLite starts empty each cold start sometimes)
def _ensure_db():
    try:
        from django.core.management import call_command
        call_command('migrate', interactive=False, verbosity=0)
    except Exception as e:
        print(f'[subject] asgi migrate: {e}')

_ensure_db()
