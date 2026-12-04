# Subject – Anderson Preparatory Academy Learning Platform

Web-based learning platform for grades 9–12 (Django).

Originally called LunarLearn. Product name: **Subject**.

## Local development

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set a long random DJANGO_SECRET_KEY

python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/

### Sample accounts (after you load sample data or create them)

| Username | Password         | Role    |
|----------|------------------|---------|
| admin    | adminpass123     | Admin   |
| msmith   | teacherpass123   | Teacher |
| jdoe     | studentpass123   | Student |

**Change these passwords before real use.**

## Deploying (Wasmer / Anybuild)

1. Push **all** project files to the GitHub repo (see commands below).
2. Set these environment variables in the deployment dashboard:
   - `DJANGO_SECRET_KEY` = a long random string
   - `DJANGO_DEBUG` = `False`
   - `DJANGO_ALLOWED_HOSTS` = your domain (or `*` temporarily)
3. Redeploy. Anybuild should now detect the Python / Django provider because of `requirements.txt` + `pyproject.toml` + `Anybuild` file.

### Important files for detection

- `requirements.txt` – tells Anybuild this is a Python project
- `pyproject.toml` – extra signal
- `Anybuild` – explicit Django + gunicorn configuration
- `manage.py` + `config/wsgi.py` – standard Django layout

## Project layout

```
├── config/          # Django project (settings, urls, wsgi)
├── school/          # Main app (models, views, forms, admin)
├── templates/       # HTML templates
├── static/          # Optional static assets
├── media/           # Uploaded files (avatars, submissions)
├── manage.py
├── requirements.txt
├── pyproject.toml
├── Anybuild
├── .env.example
└── .gitignore
```

## Phase status

- [x] Phase 2 – Core school features
- [ ] Phase 3 – Projects with tiers, quizzes, progress, skips
- [ ] Phase 4 – Chatrooms, points/badges, games, avatars
- [ ] Phase 5 – Live Google Meet sessions, lab kits
- [ ] Phase 6 – Privacy review, tests, deployment hardening
