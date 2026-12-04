from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .forms import LoginForm, StudentSignUpForm
from .models import Profile


def health(request):
    """Simple health check – no database required."""
    return HttpResponse("Subject is running. <a href='/login/'>Login</a> | <a href='/signup/'>Sign up</a>")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.first_name or user.username}!")
        return redirect("dashboard")
    return render(request, "school/login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = StudentSignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created! You are now logged in.")
        return redirect("dashboard")
    return render(request, "school/signup.html", {"form": form})


@login_required
def dashboard(request):
    profile = getattr(request.user, "profile", None)
    if profile is None:
        Profile.objects.get_or_create(user=request.user)
        profile = request.user.profile
    role = profile.role
    return render(request, "school/dashboard_simple.html", {
        "role": role,
        "user": request.user,
    })
