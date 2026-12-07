# Deploy Subject on Railway (persistent logins)

Wasmer cannot keep student/teacher accounts:
- SQLite lives in `/tmp` and can reset
- Postgres drivers (`psycopg`) do not work on Wasmer WASM

**Fix:** run the Django app on Railway next to your Railway Postgres.

## Steps

1. Open your Railway project that already has **Postgres**.
2. **New** → **GitHub Repository** → select `999MadHatter/LunarLearn`.
3. Railway builds from `main` with Nixpacks.

### Variables on the **web service** (not only on Postgres)

```env
DJANGO_SECRET_KEY=generate-a-long-random-string
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=.up.railway.app,localhost
CSRF_TRUSTED_ORIGINS=https://YOUR-SERVICE.up.railway.app
USE_POSTGRES=true
DATABASE_URL=${{Postgres.DATABASE_URL}}
```

How to set `DATABASE_URL`:
- In the web service → **Variables** → **Add variable** → **Reference** → pick your Postgres service’s `DATABASE_URL`
- Or use Railway’s variable reference UI so it injects the **internal** URL (works because app and DB are in the same project)

Do **not** use `postgres.railway.internal` from outside Railway (Wasmer). Inside Railway it is correct.

### After first deploy

1. Open `https://YOUR-SERVICE.up.railway.app/setup/migrate/` — should show `ok=True`
2. Open `/setup/bootstrap/` — create your **one** teacher account
3. Sign out and sign back in — it should work every time
4. `/setup/seed-curriculum/` as teacher — install premade lessons

### Optional domain

Railway → Settings → generate domain, then update:

```env
DJANGO_ALLOWED_HOSTS=.up.railway.app,your.custom.domain
CSRF_TRUSTED_ORIGINS=https://YOUR-SERVICE.up.railway.app,https://your.custom.domain
```

### Security

- Rotate any Postgres password that was pasted into chat or Wasmer logs
- Never commit real `DATABASE_URL` to GitHub
- Later set `DJANGO_DEBUG=False` for real students

### Wasmer

You can keep Wasmer as a UI preview. **Real accounts live on Railway.**
