from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from .models import Profile
from .views_student_dash import student_dashboard
from . import views as base_views


@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role in ("teacher", "admin"):
        return base_views.teacher_dashboard(request)
    return student_dashboard(request)
