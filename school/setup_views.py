"""Setup helpers. Bootstrap works when no users exist. Always migrate first on Wasmer."""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponse, HttpResponseForbidden
from django.db import OperationalError
from django.db.utils import ProgrammingError
from .models import Profile, Section, Enrollment
from .forms import StudentSignUpForm
from .db_boot import ensure_db, needs_migrate, run_migrate


def migrate_status(request):
    """GET /setup/migrate/ — force migrate and show result (DEBUG)."""
    if not settings.DEBUG:
        return HttpResponseForbidden('Disabled')
    ok, msg = run_migrate()
    body = f"ok={ok}\n\n{msg}\n"
    return HttpResponse(body, content_type='text/plain')


@login_required
def make_me_teacher(request):
    if not settings.DEBUG:
        return HttpResponseForbidden('Disabled when DEBUG is False.')
    ensure_db()
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.role = 'teacher'
    profile.save(update_fields=['role'])
    messages.success(request, 'You are now a teacher.')
    return redirect('dashboard')


@login_required
def make_me_admin(request):
    if not settings.DEBUG:
        return HttpResponseForbidden('Disabled when DEBUG is False.')
    ensure_db()
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.role = 'admin'
    profile.save(update_fields=['role'])
    request.user.is_staff = True
    request.user.is_superuser = True
    request.user.save()
    messages.success(request, 'You are now an admin.')
    return redirect('dashboard')


def bootstrap_admin(request):
    """Create the very first teacher when the database has no users (DEBUG only)."""
    if not settings.DEBUG:
        return HttpResponseForbidden('Disabled.')

    ok, migrate_msg = ensure_db()
    if not ok or needs_migrate():
        return HttpResponse(
            '<!DOCTYPE html><html><body style="font-family:system-ui;background:#0b0618;color:#fff;padding:2rem">'
            '<h1>Database setup failed</h1>'
            '<p>Could not create tables on this host.</p>'
            f'<pre style="white-space:pre-wrap;background:#151022;padding:1rem;border-radius:12px">{migrate_msg}</pre>'
            '<p><a style="color:#a78bfa" href="/setup/migrate/">Retry migrate</a> · '
            '<a style="color:#a78bfa" href="/">Home</a></p>'
            '<p style="color:#a5b0c4">Wasmer SQLite is fragile. For lasting data, deploy the app on Railway next to Postgres.</p>'
            '</body></html>',
            content_type='text/html',
            status=500,
        )

    try:
        has_users = User.objects.exists()
    except (OperationalError, ProgrammingError):
        ok, migrate_msg = run_migrate()
        try:
            has_users = User.objects.exists()
        except Exception as e:
            return HttpResponse(f'DB still broken: {e}\n{migrate_msg}', status=500, content_type='text/plain')

    if has_users:
        messages.info(request, 'Accounts already exist. Sign in instead.')
        return redirect('login')

    form = StudentSignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = 'teacher'
        profile.save(update_fields=['role'])
        user.is_staff = True
        user.save(update_fields=['is_staff'])
        login(request, user)
        messages.success(request, 'Teacher account created. You are signed in.')
        return redirect('dashboard')
    return render(request, 'school/bootstrap_admin.html', {'form': form})


@login_required
def enroll_student(request, section_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ('teacher', 'admin'):
        messages.error(request, 'Teachers only.')
        return redirect('dashboard')
    section = Section.objects.filter(id=section_id, teacher=request.user).first()
    if not section and profile.role == 'admin':
        section = Section.objects.filter(id=section_id).first()
    if not section:
        messages.error(request, 'Section not found or not yours.')
        return redirect('dashboard')
    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        student = User.objects.filter(username=username).first()
        if not student:
            messages.error(request, f'No user named {username}.')
        else:
            Enrollment.objects.update_or_create(
                student=student, section=section, defaults={'is_active': True}
            )
            messages.success(request, f'Enrolled {username} in {section.course.code}.')
        return redirect('section_roster', section_id=section.id)
    return redirect('section_roster', section_id=section_id)
