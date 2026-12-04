from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def role_required(*roles):
    """
    Decorator that checks the logged-in user's Profile.role.
    Usage:
        @role_required('teacher', 'admin')
        def my_view(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            profile = getattr(request.user, 'profile', None)
            if profile is None or profile.role not in roles:
                messages.error(request, "You do not have permission to access that page.")
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


def student_required(view_func):
    return role_required('student')(view_func)


def teacher_required(view_func):
    return role_required('teacher', 'admin')(view_func)


def admin_required(view_func):
    return role_required('admin')(view_func)
