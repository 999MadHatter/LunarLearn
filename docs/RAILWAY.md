# Railway Postgres + Subject

## Why Wasmer failed

Wasmer builds for **WASM** and does not ship a working `psycopg` / `psycopg2` wheel.
Django then crashes with:

```text
ImproperlyConfigured: Error loading psycopg2 or psycopg module
```

The app now **falls back to SQLite** on Wasmer when the driver is missing so deploys succeed.
SQLite on Wasmer can still reset on redeploy.

## Recommended: run the app on Railway (same place as Postgres)

1. Railway project (you already have Postgres).
2. **New** → **GitHub Repository** → `999MadHatter/LunarLearn`.
3. Add variables on the **web service** (not only Postgres):

```env
DJANGO_SECRET_KEY=long-random-string
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=.up.railway.app,localhost
CSRF_TRUSTED_ORIGINS=https://YOUR-APP.up.railway.app
USE_POSTGRES=true
DATABASE_URL=${{Postgres.DATABASE_URL}}
```

Railway can inject the internal URL with `${{Postgres.DATABASE_URL}}` when the app is in the same project.

4. Start command examples:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
uvicorn config.asgi:application --host 0.0.0.0 --port $PORT
```

Add to `requirements.txt` for Railway (Linux):

```text
psycopg[binary]>=3.1
```

5. After deploy: open the Railway URL → `/setup/bootstrap/` → Install curricula.

## Security

- Rotate the Postgres password if it was pasted into chat or build logs.
- Never commit `DATABASE_URL` to GitHub.
