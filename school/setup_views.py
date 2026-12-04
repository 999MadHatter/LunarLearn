"""
One-time / setup helpers. Safe to leave while DEBUG=True; blocked when DEBUG=False.
"""
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponseForbidden
from .models import Profile, Section, Enrollment, Course, Semester
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta


@login_required
def make_me_teacher(request):
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled when DEBUG is False.")
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.role = "teacher"
    profile.save(update_fields=["role"])
    messages.success(request, "You are now a teacher. Open the dashboard to manage classes and create students.")
    return redirect("dashboard")


@login_required
def make_me_admin(request):
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled when DEBUG is False.")
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.role = "admin"
    profile.save(update_fields=["role"])
    request.user.is_staff = True
    request.user.is_superuser = True
    request.user.save()
    messages.success(request, "You are now an admin (staff + superuser). /admin/ is available.")
    return redirect("dashboard")


@login_required
def enroll_student(request, section_id):
    """Teacher enrolls a student into their section by username."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")
    section = Section.objects.filter(id=section_id, teacher=request.user).first()
    if not section and profile.role != "admin":
        messages.error(request, "Section not found or not yours.")
        return redirect("dashboard")
    if not section:
        section = Section.objects.filter(id=section_id).first()
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        student = User.objects.filter(username=username).first()
        if not student:
            messages.error(request, f"No user named {username}.")
        else:
            Enrollment.objects.update_or_create(
                student=student, section=section, defaults={"is_active": True}
            )
            messages.success(request, f"Enrolled {username} in {section.course.code}.")
        return redirect("section_roster", section_id=section.id)
    return redirect("section_roster", section_id=section_id)
