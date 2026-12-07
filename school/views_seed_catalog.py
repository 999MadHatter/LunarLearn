from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect
from django.conf import settings
from django.http import HttpResponseForbidden
from django.core.management import call_command
from io import StringIO


@login_required
def seed_catalog_view(request):
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled when DEBUG is False.")
    out = StringIO()
    try:
        call_command("seed_catalog", stdout=out)
        messages.success(request, "Course catalog loaded into the database.")
    except Exception as e:
        messages.error(request, f"Catalog seed error: {e}")
    return redirect("courses")
