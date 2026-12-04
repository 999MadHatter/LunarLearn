from django.shortcuts import redirect
from django.contrib import messages


def signup_disabled(request):
    messages.info(
        request,
        "Student accounts are created by teachers only. Please sign in or contact your teacher.",
    )
    return redirect("login")
