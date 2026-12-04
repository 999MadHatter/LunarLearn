from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Profile, Section, Enrollment, Assignment, Submission


@login_required
def section_gradebook(request, section_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")

    if profile.role == "admin":
        section = get_object_or_404(Section, id=section_id)
    else:
        section = get_object_or_404(Section, id=section_id, teacher=request.user)

    assignments = list(
        Assignment.objects.filter(section=section, is_published=True).order_by("due_date")
    )
    students = [
        e.student
        for e in Enrollment.objects.filter(section=section, is_active=True).select_related("student")
    ]

    subs = Submission.objects.filter(assignment__section=section).select_related("assignment")
    by_key = {(s.student_id, s.assignment_id): s for s in subs}

    rows = []
    for st in students:
        cells = []
        official = []
        for a in assignments:
            s = by_key.get((st.id, a.id))
            grade = s.grade if s else None
            draft = getattr(s, "draft_grade", None) if s else None
            if grade is not None:
                official.append(float(grade))
            cells.append({"grade": grade, "draft": draft})
        avg = round(sum(official) / len(official), 1) if official else None
        rows.append({
            "name": st.get_full_name() or st.username,
            "cells": cells,
            "avg": avg,
        })

    return render(request, "school/teacher_gradebook.html", {
        "section": section,
        "assignments": assignments,
        "rows": rows,
        "nav": "classroom",
        "role": profile.role,
    })
