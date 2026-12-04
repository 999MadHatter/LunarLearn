"""Setup helpers. Promote routes require login + DEBUG. Bootstrap works when no users exist."""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponseForbidden
from .models import Profile, Section, Enrollment
from .forms import StudentSignUpForm


@login_required
def make_me_teacher(request):
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled when DEBUG is False.")
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.role = "teacher"
    profile.save(update_fields=["role"])
    messages.success(request, "You are now a teacher. Use the dashboard to manage classes and students.")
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
    messages.success(request, "You are now an admin. /admin/ is available.")
    return redirect("dashboard")


def bootstrap_admin(request):
    """Create the very first teacher when the database has no users (DEBUG only)."""
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled.")
    if User.objects.exists():
        messages.info(request, "Accounts already exist. Sign in instead.")
        return redirect("login")

    form = StudentSignUpForm(request.POST or None)
    # Re-label for teacher bootstrap
    if request.method == "POST" and form.is_valid():
        user = form.save()
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = "teacher"
        profile.save(update_fields=["role"])
        user.is_staff = True
        user.save(update_fields=["is_staff"])
        login(request, user)
        messages.success(request, "Teacher account created. You are signed in.")
        return redirect("dashboard")
    return render(request, "school/bootstrap_admin.html", {"form": form})


@login_required
def enroll_student(request, section_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")
    section = Section.objects.filter(id=section_id, teacher=request.user).first()
    if not section and profile.role == "admin":
        section = Section.objects.filter(id=section_id).first()
    if not section:
        messages.error(request, "Section not found or not yours.")
        return redirect("dashboard")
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
