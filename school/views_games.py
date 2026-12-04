from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Profile, TeacherSettings, Section


@login_required
def games(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    unlocked = False
    # Any teacher of this student's sections can unlock; or global any TeacherSettings.games_unlocked
    if profile.role in ("teacher", "admin"):
        unlocked = True
    else:
        teacher_ids = Section.objects.filter(
            enrollments__student=request.user,
            enrollments__is_active=True,
            teacher__isnull=False,
        ).values_list("teacher_id", flat=True)
        unlocked = TeacherSettings.objects.filter(
            teacher_id__in=teacher_ids, games_unlocked=True
        ).exists()
        if not unlocked:
            unlocked = TeacherSettings.objects.filter(games_unlocked=True).exists()
    return render(request, "school/games.html", {
        "unlocked": unlocked,
        "nav": "tools",
        "role": profile.role,
    })
