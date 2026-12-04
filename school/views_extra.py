from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Profile, Semester, Enrollment, Submission


@login_required
def classroom(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    current_sem = Semester.objects.filter(is_current=True).first()
    enrollments = Enrollment.objects.filter(
        student=request.user, is_active=True
    ).select_related("section__course", "section__teacher", "section__semester")
    if current_sem:
        enrollments = enrollments.filter(section__semester=current_sem)
    return render(request, "school/classroom.html", {
        "enrollments": enrollments,
        "current_sem": current_sem,
        "nav": "classroom",
    })


@login_required
def tools(request):
    return render(request, "school/tools.html", {"nav": "tools"})


@login_required
def chatroom(request):
    return render(request, "school/chatroom.html", {"nav": "chat"})


@login_required
def my_scores(request):
    graded = Submission.objects.filter(
        student=request.user, grade__isnull=False
    ).select_related("assignment__section__course").order_by("-graded_at")[:50]
    return render(request, "school/my_scores.html", {
        "graded": graded,
        "nav": "scores",
    })


@login_required
def settings_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "school/settings.html", {
        "role": profile.role,
        "grade": profile.grade_level,
        "nav": "settings",
    })
