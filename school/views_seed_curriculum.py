from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect
from django.conf import settings
from django.http import HttpResponseForbidden
from django.core.management import call_command
from io import StringIO
from .models import Profile


@login_required
def seed_curriculum_view(request):
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled when DEBUG is False.")
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")
    out = StringIO()
    try:
        # Full catalog curricula; videos optional (can be slow)
        call_command("seed_curriculum", stdout=out)
        messages.success(
            request,
            "Premade semester curricula installed for catalog courses. "
            "Students see lesson paths after you enroll them in a section."
        )
    except Exception as e:
        messages.error(request, f"Curriculum seed error: {e}")
    return redirect("courses")
