from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Profile, Section, Enrollment, Announcement


@login_required
def section_roster(request, section_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")

    if profile.role == "admin":
        section = get_object_or_404(Section, id=section_id)
    else:
        section = get_object_or_404(Section, id=section_id, teacher=request.user)

    if request.method == "POST" and request.POST.get("action") == "announce":
        title = (request.POST.get("title") or "").strip()
        body = (request.POST.get("body") or "").strip()
        is_pinned = request.POST.get("is_pinned") == "on"
        if title and body:
            Announcement.objects.create(
                author=request.user,
                section=section,
                title=title,
                body=body,
                is_pinned=is_pinned,
            )
            messages.success(request, "Posted to class stream.")
        else:
            messages.error(request, "Title and body required.")
        return redirect("section_roster", section_id=section.id)

    enrollments = Enrollment.objects.filter(
        section=section, is_active=True
    ).select_related("student")
    announcements = Announcement.objects.filter(section=section).order_by(
        "-is_pinned", "-created_at"
    )[:30]

    return render(request, "school/teacher_section_hub.html", {
        "section": section,
        "enrollments": enrollments,
        "announcements": announcements,
        "nav": "classroom",
    })
