# Subject — Anderson Preparatory Academy

Web learning platform for APA (grades 9–12). Subject-style UX, Django backend.

## Live

https://lunarlearn.wasmer.app/

## Features (current)

- Student shell: sidebar, home, classroom stream, tools (calculator), scores, settings
- Moderated school chatroom (hide messages, rate limit, no links)
- Teacher: claim sections, create students, enroll by username, stream posts, assignments, grading
- Elective swap requests (deny = refund chance)
- Course catalog (public)
- Google Meet links on sections
- Public signup disabled — teachers create accounts
- Setup links (DEBUG only): `/setup/make-me-teacher/`, `/setup/make-me-admin/`, `/setup/seed-demo/`

## Stack

- Python + Django (`config` project, `school` app)
- Templates + Bootstrap icons + custom Subject dark theme
- SQLite on Wasmer `/tmp` (dev) or **Supabase Postgres** via `DATABASE_URL`

## Supabase

Set on Wasmer Environment Variables:

```
DATABASE_URL=postgresql://postgres.[ref]:[password]@....pooler.supabase.com:6543/postgres
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=lunarlearn.wasmer.app,.wasmer.app
CSRF_TRUSTED_ORIGINS=https://lunarlearn.wasmer.app
DJANGO_SECRET_KEY=long-random-string
```

First request runs migrations automatically.

## Local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## Safety

Built for minors: role checks server-side, teacher-created accounts, chat moderation, no public self-signup.
