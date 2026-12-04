from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import date, timedelta
from .models import (
    Profile, Section, Enrollment, ElectiveSwapRequest, Submission,
    Course, Semester, TeacherSettings,
)


def _require_teacher(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return None
    return profile


@login_required
def teacher_dashboard(request):
    profile = _require_teacher(request)
    if not profile:
        return redirect("dashboard")

    sections = list(
        Section.objects.filter(teacher=request.user).select_related("course", "semester")
    )
    section_ids = [s.id for s in sections]

    pending_swaps = ElectiveSwapRequest.objects.filter(
        status="pending", from_section__teacher=request.user,
    ).select_related("student", "from_section__course", "to_section__course")

    ungraded = list(
        Submission.objects.filter(
            assignment__section__teacher=request.user, grade__isnull=True
        ).select_related("student", "assignment").order_by("-submitted_at")[:15]
    )

    enrollments = Enrollment.objects.filter(
        section_id__in=section_ids, is_active=True
    ).select_related("student", "section__course")

    by_user = {}
    for e in enrollments:
        u = e.student
        if u.id not in by_user:
            by_user[u.id] = {
                "name": u.get_full_name() or u.username,
                "username": u.username,
                "classes": [],
                "graded": 0,
            }
        by_user[u.id]["classes"].append(e.section.course.code)

    for uid, row in by_user.items():
        row["graded"] = Submission.objects.filter(
            student_id=uid, grade__isnull=False, assignment__section_id__in=section_ids
        ).count()
        row["classes"] = ", ".join(row["classes"])

    student_rows = sorted(by_user.values(), key=lambda r: r["name"].lower())

    return render(request, "school/teacher_dashboard.html", {
        "sections": sections,
        "pending_swaps": pending_swaps,
        "ungraded": ungraded,
        "student_rows": student_rows,
        "student_count": len(student_rows),
        "role": profile.role,
        "nav": "home",
    })


@login_required
def teacher_create_class(request):
    profile = _require_teacher(request)
    if not profile:
        return redirect("dashboard")

    if request.method == "POST":
        code = (request.POST.get("code") or "").strip().upper()
        title = (request.POST.get("title") or "").strip()
        section_name = (request.POST.get("section_name") or "Section A").strip()
        description = (request.POST.get("description") or "").strip()
        meet_url = (request.POST.get("meet_url") or "").strip()
        is_elective = request.POST.get("is_elective") == "on"

        if not code or not title:
            messages.error(request, "Code and title are required.")
            return render(request, "school/teacher_create_class.html", {"role": profile.role, "nav": "classroom"})

        course, created = Course.objects.get_or_create(
            code=code,
            defaults={"title": title, "description": description, "is_elective": is_elective},
        )
        if not created:
            course.title = title
            course.description = description or course.description
            course.is_elective = is_elective
            course.save()

        sem = Semester.objects.filter(is_current=True).first()
        if not sem:
            today = date.today()
            sem = Semester.objects.create(
                name=f"{today.year} Term",
                start_date=today,
                end_date=today + timedelta(days=180),
                is_current=True,
            )

        section, _ = Section.objects.get_or_create(
            course=course,
            semester=sem,
            name=section_name,
            defaults={"teacher": request.user, "meet_url": meet_url},
        )
        if section.teacher_id != request.user.id:
            section.teacher = request.user
        if meet_url:
            section.meet_url = meet_url
        section.save()

        messages.success(request, f"Class ready: {course.code} · {section_name}")
        return redirect("section_roster", section_id=section.id)

    return render(request, "school/teacher_create_class.html", {
        "role": profile.role,
        "nav": "classroom",
    })


@login_required
def teacher_settings(request):
    profile = _require_teacher(request)
    if not profile:
        return redirect("dashboard")

    ts, _ = TeacherSettings.objects.get_or_create(teacher=request.user)
    if request.method == "POST":
        ts.chat_enabled = request.POST.get("chat_enabled") == "on"
        ts.chat_block_links = request.POST.get("chat_block_links") == "on"
        try:
            ts.chat_max_per_10min = max(1, min(100, int(request.POST.get("chat_max_per_10min") or 20)))
        except ValueError:
            ts.chat_max_per_10min = 20
        ts.tools_enabled = request.POST.get("tools_enabled") == "on"
        ts.elective_swaps_enabled = request.POST.get("elective_swaps_enabled") == "on"
        ts.games_unlocked = request.POST.get("games_unlocked") == "on"
        ts.save()
        messages.success(request, "Settings saved.")
        return redirect("teacher_settings")

    return render(request, "school/teacher_settings.html", {
        "ts": ts,
        "role": profile.role,
        "nav": "settings",
    })
