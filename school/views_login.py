from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.conf import settings
from django.db import OperationalError
from django.db.utils import ProgrammingError
from .forms import LoginForm
from .db_boot import ensure_db


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    ensure_db()

    next_url = request.GET.get('next') or request.POST.get('next') or ''
    allow_bootstrap = False
    try:
        allow_bootstrap = settings.DEBUG and not User.objects.exists()
    except (OperationalError, ProgrammingError):
        ensure_db()
        try:
            allow_bootstrap = settings.DEBUG and not User.objects.exists()
        except Exception:
            allow_bootstrap = settings.DEBUG

    # AuthenticationForm signature: (request=None, data=None, ...)
    # Passing POST as the first arg was treating the QueryDict as request → login never worked.
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if next_url.startswith('/'):
                return redirect(next_url)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm(request)

    return render(request, 'school/login.html', {
        'form': form,
        'next': next_url,
        'allow_bootstrap': allow_bootstrap,
    })


def logout_view(request):
    logout(request)
    return redirect('login')
