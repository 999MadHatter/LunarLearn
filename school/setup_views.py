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
    if not settings.DEBUG:
        return HttpResponseForbidden('Disabled')
    ok, msg = run_migrate()
    return HttpResponse(f'ok={ok}\n\n{msg}\n', content_type='text/plain')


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
    if not settings.DEBUG:
        return HttpResponseForbidden('Disabled.')

    ok, migrate_msg = ensure_db()
    if not ok or needs_migrate():
        return HttpResponse(
            '<!DOCTYPE html><html><body style="font-family:system-ui;background:#0b0618;color:#fff;padding:2rem">'
            '<h1>Database setup failed</h1>'
            f'<pre style="white-space:pre-wrap;background:#151022;padding:1rem">{migrate_msg}</pre>'
            '<p><a style="color:#a78bfa" href="/setup/migrate/">Retry migrate</a></p>'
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
        user = form.save(commit=False)
        user.first_name = form.cleaned_data.get('first_name', '')
        user.last_name = form.cleaned_data.get('last_name', '')
        user.email = form.cleaned_data.get('email', '')
        user.save()
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = 'teacher'
        if form.cleaned_data.get('grade_level'):
            profile.grade_level = form.cleaned_data['grade_level']
        profile.save()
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
