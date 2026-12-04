"""Student dashboard with progress annotation."""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import (
    Profile, Semester, Enrollment, Assignment, Announcement,
    ElectiveSwapRequest, Message,
)
from .views_progress import annotate_enrollments


@login_required
def student_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role != "student":
        return redirect("dashboard")
    current_sem = Semester.objects.filter(is_current=True).first()
    enrollments = Enrollment.objects.filter(
        student=request.user, is_active=True
    ).select_related("section__course", "section__teacher", "section__semester")
    if current_sem:
        enrollments = enrollments.filter(section__semester=current_sem)
    enrollments = annotate_enrollments(enrollments)

    section_ids = [e.section_id for e in enrollments]
    assignments = Assignment.objects.filter(
        section_id__in=section_ids, is_published=True
    ).select_related("section__course").order_by("due_date")[:10]

    announcements = Announcement.objects.filter(
        Q(section_id__in=section_ids) | Q(section__isnull=True)
    ).order_by("-is_pinned", "-created_at")[:8]

    pending_swaps = ElectiveSwapRequest.objects.filter(
        student=request.user, status="pending"
    ).select_related("from_section__course", "to_section__course")

    unread = Message.objects.filter(recipient=request.user, is_read=False).count()

    return render(request, "school/student_dashboard.html", {
        "enrollments": enrollments,
        "assignments": assignments,
        "announcements": announcements,
        "pending_swaps": pending_swaps,
        "current_sem": current_sem,
        "unread_count": unread,
        "role": "student",
        "nav": "home",
    })
