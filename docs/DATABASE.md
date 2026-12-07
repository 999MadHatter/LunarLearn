# Database setup (SQLite, Supabase, Databricks Lakebase)

## Default: SQLite

On Wasmer, the app uses SQLite at `/tmp/subject.sqlite3` unless you opt into Postgres.
That file can reset on redeploy — fine for UI testing, not for lasting student accounts.

## Postgres (recommended for real data)

Works with **Supabase**, **Databricks Lakebase**, Railway, Neon, etc.

### Env vars (Wasmer or any host)

```env
USE_POSTGRES=true
DATABASE_URL=postgresql://USER:PASSWORD@HOST:PORT/DATABASE?sslmode=require
```

Also keep:

```env
DJANGO_SECRET_KEY=...
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=lunarlearn.wasmer.app,.wasmer.app,localhost
CSRF_TRUSTED_ORIGINS=https://lunarlearn.wasmer.app
```

### Databricks Lakebase

1. Open your Lakebase project → **Connect**.
2. Copy the **connection string** (postgresql://...).
3. Important:
   - The UI may show an **OAuth / connection token that expires in 1 hour**. That is **not** ideal for a web app that must stay online.
   - Prefer a **durable database password / long-lived credential** from Databricks docs for app backends (not a one-hour token).
4. URL-encode special characters in the username or password:
   - `@` in an email username becomes `%40`
   - Example shape: `postgresql://17128%40andersonprep.org:YOUR_PASSWORD@ep-....database.us-east-2.cloud.databricks.com/databricks_postgres?sslmode=require`
5. Put the full string in Wasmer **Environment Variables** as `DATABASE_URL`.
6. Set `USE_POSTGRES=true`.
7. Redeploy, then hit the site once so migrations can create tables.

**Never commit** the real connection string or password to GitHub.

### Driver package

Django needs a Postgres driver on the **app host**:

```text
psycopg[binary]>=3.1
```

- **Normal Linux hosts** (Railway, Render, a VPS, local): install it; works.
- **Wasmer Edge (WASM)**: native drivers often **do not** install. If Postgres fails on Wasmer, keep SQLite on Wasmer for demos and run the real app + Lakebase on a Linux host.

### After connecting

Tables are created by Django migrations (auto on first request, or):

```bash
python manage.py migrate
python manage.py seed_catalog
python manage.py seed_curriculum
```

You do **not** paste CREATE TABLE SQL by hand.

### Security

- Rotate any password that was pasted into chat, screenshots, or tickets.
- Prefer env vars in the host dashboard only.
