from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.conf import settings
from django.db import OperationalError
from django.db.utils import ProgrammingError
from .forms import LoginForm


def _ensure_tables():
    """Best-effort migrate if auth tables are missing (Wasmer /tmp wipe)."""
    try:
        User.objects.exists()
        return True
    except (OperationalError, ProgrammingError):
        try:
            from django.core.management import call_command
            call_command('migrate', interactive=False, verbosity=0)
            return True
        except Exception as e:
            print(f'[subject] login migrate failed: {e}')
            return False


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    _ensure_tables()

    next_url = request.GET.get('next') or request.POST.get('next') or ''
    allow_bootstrap = False
    try:
        allow_bootstrap = settings.DEBUG and not User.objects.exists()
    except (OperationalError, ProgrammingError):
        _ensure_tables()
        try:
            allow_bootstrap = settings.DEBUG and not User.objects.exists()
        except Exception:
            allow_bootstrap = settings.DEBUG

    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
        except (OperationalError, ProgrammingError):
            _ensure_tables()
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
        if user is not None:
            login(request, user)
            if next_url.startswith('/'):
                return redirect(next_url)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')

    return render(request, 'school/login.html', {
        'form': form,
        'next': next_url,
        'allow_bootstrap': allow_bootstrap,
    })


def logout_view(request):
    logout(request)
    return redirect('login')
