# Subject (LunarLearn)

Virtual learning platform for **Anderson Preparatory Academy** (grades 9–12).

Live (Wasmer): https://lunarlearn.wasmer.app/  
Repo: https://github.com/999MadHatter/LunarLearn

---

## What it does today

- Student shell: home, classroom stream, tools (calculator / timer / notepad), chatroom, messages, scores
- Teacher shell: dashboard, create class, claim class, create/enroll students, stream posts, Meet links, grading queue, settings (chat/tools/games toggles)
- Lessons with optional `video_url` for recorded content
- Elective swap requests (deny = student can try again)
- Public course catalog; **no public student signup** (teachers create accounts)
- Setup (DEBUG only): `/setup/make-me-teacher/`, `/setup/make-me-admin/`, `/setup/bootstrap/`, `/setup/seed-demo/`

---

## Environment variables

Add these in **Wasmer → Application → Environment Variables** (and in a local `.env` file). **Never commit real secrets.**

| Variable | Required | Example / how to get it |
|----------|----------|-------------------------|
| `DJANGO_SECRET_KEY` | Yes (production) | Long random string. Generate: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` |
| `DJANGO_DEBUG` | Recommended | `True` while building; set `False` before real students |
| `DJANGO_ALLOWED_HOSTS` | Yes on Wasmer | `lunarlearn.wasmer.app,.wasmer.app,localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Yes on Wasmer | `https://lunarlearn.wasmer.app` |
| `DATABASE_URL` | Optional | Supabase **URI** (see below). On Wasmer WASM, Postgres drivers may not work yet—use SQLite until you deploy to a normal Linux host |
| `USE_POSTGRES` | Optional | Set to `true` **only** when the host can import `psycopg` and `DATABASE_URL` is set |
| `DATABASE_PATH` | Optional | Default `/tmp/subject.sqlite3` on Wasmer |

### Local `.env` example

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-string
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000
# Leave USE_POSTGRES unset until Postgres works on your host
# DATABASE_URL=postgresql://postgres.[ref]:[PASSWORD]@aws-0-....pooler.supabase.com:6543/postgres
# USE_POSTGRES=true
```

---

## Supabase setup (step by step)

### 1. Create a project

1. Go to [https://supabase.com](https://supabase.com) and sign in.
2. **New project** → pick org, name (e.g. `subject-apa`), password, region.
3. Wait until the project is healthy.

### 2. Get `DATABASE_URL`

1. Supabase dashboard → **Project Settings** (gear) → **Database**.
2. Under **Connection string**, choose **URI**.
3. Prefer the **Transaction pooler** (port **6543**) for serverless/edge-style apps.
4. Replace `[YOUR-PASSWORD]` with the database password you set at project creation.

Example shape:

```text
postgresql://postgres.xxxxxxxx:YOUR_PASSWORD@aws-0-us-east-1.pooler.supabase.com:6543/postgres
```

Put that full string in `DATABASE_URL`. **Do not paste the password into GitHub or chat.**

### 3. SQL you need to run

**You usually do not paste table SQL by hand.** Django creates tables with:

```bash
python manage.py migrate
```

On a host where Postgres works, after setting `DATABASE_URL` and `USE_POSTGRES=true`:

```bash
pip install -r requirements.txt
# optionally: pip install "psycopg[binary]" dj-database-url
python manage.py migrate
```

That applies all files under `school/migrations/`:

| Migration | What it creates |
|-----------|-----------------|
| `0001_initial` | Profile, Semester, Course, Section, Enrollment, swaps, Lesson, Assignment, Submission, Message, Announcement |
| `0002_section_meet_url` | `Section.meet_url` |
| `0003_chatmessage` | ChatMessage |
| `0004_livesession` | LiveSession, AttendanceRecord |
| `0005_teacher_settings_video` | TeacherSettings, `Lesson.video_url` |

**Optional SQL in Supabase SQL Editor** (only if you want extensions; Django does not require these):

```sql
-- Optional: useful extensions (safe to run once)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
```

**Do not** manually create Django tables unless you know what you are doing. Prefer `migrate`.

If migrate ever fails mid-way, fix the error, then run `migrate` again. To inspect:

```bash
python manage.py showmigrations
```

### 4. Auth note

This app uses **Django’s own users** (`auth_user` + `school_profile`), not Supabase Auth. Supabase is used as a **Postgres database** only (when the host supports it).

### 5. Wasmer + Supabase reality check

Wasmer Edge often runs Python under **WASM**. Native packages like `psycopg` may not install or load. In that case:

- Keep **SQLite** on Wasmer for day-to-day UI testing (`/tmp/subject.sqlite3` can reset on redeploy).
- Use **Supabase Postgres** when you deploy to a normal Linux host (Railway, Render, Fly.io, a VPS, etc.) with `USE_POSTGRES=true` and `DATABASE_URL`.

---

## Local development

```bash
git clone https://github.com/999MadHatter/LunarLearn.git
cd LunarLearn
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then edit secrets
python manage.py migrate
python manage.py seed_demo   # optional sample data
python manage.py runserver
```

Open http://127.0.0.1:8000/

### First teacher on a fresh DB

1. `/setup/bootstrap/` if no users exist, **or**
2. Create any user, then `/setup/make-me-teacher/` while `DJANGO_DEBUG=True`

---

## Wasmer deploy checklist

1. Connect GitHub repo `999MadHatter/LunarLearn`, branch `main`.
2. Set env vars: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=True`, `DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`.
3. Deploy. Hit `/health/` → should return `ok`.
4. Sign in → make-me-teacher → **New class** or seed demo.

Start command (Anybuild): `uvicorn config.asgi:application --host 0.0.0.0 --port $PORT`

---

## Important URLs

| Path | Purpose |
|------|---------|
| `/` | Landing |
| `/login/` | Sign in |
| `/dashboard/` | Student or teacher home |
| `/catalog/` | Course list |
| `/classroom/` | Classes |
| `/tools/` | Calculator, timer, notepad |
| `/chatroom/` | Moderated school chat |
| `/teacher/class/new/` | Create a class |
| `/teacher/settings/` | Chat/tools/games toggles |
| `/teacher/students/new/` | Create student account |
| `/setup/seed-demo/` | Demo courses (DEBUG) |
| `/setup/make-me-teacher/` | Promote self (DEBUG) |
| `/admin/` | Django admin (staff) |

---

## Safety (minors)

- Teachers/admins create student accounts.
- Server-side role checks on teacher routes.
- Chat: hide messages, optional link block, rate limit.
- Turn off setup URLs by setting `DJANGO_DEBUG=False` before production students.

---

## Stack

- Python 3.11+ / Django 5–6
- Templates + Bootstrap Icons + custom dark theme
- SQLite (dev / Wasmer) or Postgres (Supabase) when supported
- WhiteNoise static files, Uvicorn ASGI

---

## Day-to-day build notes

This is still early development. Prefer real workflows (class → lessons/videos → assignments → grades) over tiny polish. Games area is gated by teacher settings for later.
