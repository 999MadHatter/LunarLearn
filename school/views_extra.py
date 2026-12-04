from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Profile, Semester, Enrollment, Submission, Section, Course
from .forms import StudentSignUpForm
from .decorators import teacher_required


@login_required
def classroom(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    current_sem = Semester.objects.filter(is_current=True).first()
    if profile.role in ("teacher", "admin"):
        sections = Section.objects.filter(teacher=request.user).select_related("course", "semester")
        return render(request, "school/classroom.html", {
            "enrollments": [],
            "teacher_sections": sections,
            "current_sem": current_sem,
            "nav": "classroom",
            "is_teacher": True,
        })
    enrollments = Enrollment.objects.filter(
        student=request.user, is_active=True
    ).select_related("section__course", "section__teacher", "section__semester")
    if current_sem:
        enrollments = enrollments.filter(section__semester=current_sem)
    return render(request, "school/classroom.html", {
        "enrollments": enrollments,
        "current_sem": current_sem,
        "nav": "classroom",
        "is_teacher": False,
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


def catalog(request):
    courses = Course.objects.all().prefetch_related("sections")
    return render(request, "school/catalog.html", {"courses": courses})


@login_required
def teacher_create_student(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Only teachers can create student accounts.")
        return redirect("dashboard")
    form = StudentSignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Student account created: {form.cleaned_data['username']}")
        return redirect("dashboard")
    return render(request, "school/teacher_create_student.html", {
        "form": form,
        "nav": "settings",
    })


@login_required
def claim_sections(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")
    if request.method == "POST":
        sid = request.POST.get("section_id")
        section = Section.objects.filter(id=sid).first()
        if section:
            section.teacher = request.user
            section.save(update_fields=["teacher"])
            messages.success(request, f"You now teach {section}.")
            return redirect("dashboard")
    open_sections = Section.objects.filter(
        teacher__isnull=True
    ).select_related("course", "semester") | Section.objects.filter(
        teacher=request.user
    ).select_related("course", "semester")
    # Show unassigned primarily
    open_sections = Section.objects.filter(teacher__isnull=True).select_related("course", "semester")
    return render(request, "school/claim_sections.html", {
        "open_sections": open_sections,
        "nav": "classroom",
    })
