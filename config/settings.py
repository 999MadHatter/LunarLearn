"""
Django settings for Subject (LunarLearn).
SQLite by default. Postgres when USE_POSTGRES=true, DATABASE_URL is set, AND psycopg is installed.
Wasmer (WASM): usually no psycopg → SQLite fallback.
Railway/Linux: install psycopg via requirements.txt → real Postgres + lasting logins.
"""
from pathlib import Path
import os
from urllib.parse import urlparse, unquote, parse_qs
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-dev-only-change-me')
DEBUG = os.getenv('DJANGO_DEBUG', 'True').lower() in ('true', '1', 'yes')

ALLOWED_HOSTS = [h.strip() for h in os.getenv(
    'DJANGO_ALLOWED_HOSTS',
    'localhost,127.0.0.1,.wasmer.app,.wasmer.dev,.up.railway.app,lunarlearn.wasmer.app,*'
).split(',') if h.strip()]
if '*' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append('*')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'school.apps.SchoolConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'school.middleware.EnsureMigratedMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


def _sqlite():
    return {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': os.getenv('DATABASE_PATH', '/tmp/subject.sqlite3'),
        }
    }


def _postgres_from_url(url: str):
    # Railway sometimes gives postgres:// — normalize
    if url.startswith('postgres://'):
        url = 'postgresql://' + url[len('postgres://'):]
    parsed = urlparse(url)
    if parsed.scheme not in ('postgres', 'postgresql'):
        raise ValueError('DATABASE_URL must start with postgresql://')
    name = (parsed.path or '/').lstrip('/') or 'postgres'
    opts = {}
    if parsed.query:
        q = parse_qs(parsed.query)
        if 'sslmode' in q:
            opts['sslmode'] = q['sslmode'][0]
    return {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': unquote(name),
            'USER': unquote(parsed.username or ''),
            'PASSWORD': unquote(parsed.password or ''),
            'HOST': parsed.hostname or '',
            'PORT': str(parsed.port or 5432),
            'OPTIONS': opts,
            'CONN_MAX_AGE': int(os.getenv('DB_CONN_MAX_AGE', '60')),
        }
    }


def _has_psycopg():
    try:
        import psycopg  # noqa: F401
        return True
    except Exception:
        pass
    try:
        import psycopg2  # noqa: F401
        return True
    except Exception:
        return False


USE_POSTGRES = os.getenv('USE_POSTGRES', '').lower() in ('1', 'true', 'yes')
DATABASE_URL = os.getenv('DATABASE_URL', '').strip()

if USE_POSTGRES and DATABASE_URL and _has_psycopg():
    try:
        DATABASES = _postgres_from_url(DATABASE_URL)
        print('[subject] Using PostgreSQL')
    except Exception as e:
        print(f'[subject] DATABASE_URL invalid, SQLite fallback: {e}')
        DATABASES = _sqlite()
elif USE_POSTGRES and DATABASE_URL and not _has_psycopg():
    print('[subject] USE_POSTGRES set but psycopg not installed; using SQLite (common on Wasmer)')
    DATABASES = _sqlite()
else:
    DATABASES = _sqlite()

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/Chicago'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
}

MEDIA_URL = 'media/'
MEDIA_ROOT = Path(os.getenv('MEDIA_ROOT', '/tmp/subject_media'))

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'login'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'Subject <noreply@andersonprep.local>'

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in os.getenv(
        'CSRF_TRUSTED_ORIGINS',
        'https://lunarlearn.wasmer.app,https://*.wasmer.app,https://*.up.railway.app'
    ).split(',') if o.strip()
]
