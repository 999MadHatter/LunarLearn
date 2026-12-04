from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from django.utils import timezone
from django.db.models import Q

from .forms import (
    LoginForm, StudentSignUpForm, ElectiveSwapRequestForm,
    AssignmentForm, SubmissionForm, GradeSubmissionForm,
    MessageForm, AnnouncementForm, LessonForm,
)
from .models import (
    Profile, Semester, Section, Enrollment, ElectiveSwapRequest,
    Lesson, Assignment, Submission, Message, Announcement,
)
from .decorators import student_required, teacher_required


def home(request):
    try:
        if request.user.is_authenticated:
            return redirect("dashboard")
        return render(request, "school/home.html")
    except Exception as e:
        return HttpResponse(
            "<h1>Subject</h1><p>Anderson Preparatory Academy</p>"
            "<p><a href='/login/'>Login</a> | <a href='/signup/'>Sign up</a></p>"
            f"<!-- {type(e).__name__}: {e} -->",
            content_type="text/html",
        )


def health(request):
    return HttpResponse("ok")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        Profile.objects.get_or_create(user=user)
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
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role in ("teacher", "admin"):
        return teacher_dashboard(request)
    return student_dashboard(request)


@login_required
def student_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role != "student":
        return redirect("dashboard")
    current_sem = Semester.objects.filter(is_current=True).first()
    enrollments = Enrollment.objects.filter(
        student=request.user, is_active=True
    ).select_related("section__course", "section__teacher", "section__semester")
    if current_sem:
        enrollments = enrollments.filter(section__semester=current_sem)

    section_ids = list(enrollments.values_list("section_id", flat=True))
    assignments = Assignment.objects.filter(
        section_id__in=section_ids, is_published=True
    ).select_related("section__course").order_by("due_date")[:10]

    announcements = Announcement.objects.filter(
        Q(section_id__in=section_ids) | Q(section__isnull=True)
    ).order_by("-is_pinned", "-created_at")[:8]

    pending_swaps = ElectiveSwapRequest.objects.filter(
        student=request.user, status="pending"
    ).select_related("from_section__course", "to_section__course")

    unread = Message.objects.filter(recipient=request.user, is_read=False).count()

    return render(request, "school/student_dashboard.html", {
        "enrollments": enrollments,
        "assignments": assignments,
        "announcements": announcements,
        "pending_swaps": pending_swaps,
        "current_sem": current_sem,
        "unread_count": unread,
        "role": "student",
        "nav": "home",
    })


@login_required
def teacher_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        return redirect("dashboard")
    sections = Section.objects.filter(teacher=request.user).select_related(
        "course", "semester"
    )
    pending_swaps = ElectiveSwapRequest.objects.filter(
        status="pending",
        from_section__teacher=request.user,
    ).select_related("student", "from_section__course", "to_section__course")

    recent_subs = Submission.objects.filter(
        assignment__section__teacher=request.user, grade__isnull=True
    ).select_related("student", "assignment").order_by("-submitted_at")[:10]

    unread = Message.objects.filter(recipient=request.user, is_read=False).count()

    return render(request, "school/teacher_dashboard.html", {
        "sections": sections,
        "pending_swaps": pending_swaps,
        "ungraded": recent_subs,
        "unread_count": unread,
        "role": "teacher",
    })


@login_required
def student_section_detail(request, section_id):
    enrollment = get_object_or_404(
        Enrollment, student=request.user, section_id=section_id, is_active=True
    )
    section = enrollment.section
    lessons = Lesson.objects.filter(course=section.course, is_published=True)
    assignments = Assignment.objects.filter(section=section, is_published=True)
    submissions = {
        s.assignment_id: s
        for s in Submission.objects.filter(student=request.user, assignment__section=section)
    }
    announcements = Announcement.objects.filter(section=section).order_by("-is_pinned", "-created_at")
    return render(request, "school/student_section_detail.html", {
        "section": section,
        "lessons": lessons,
        "assignments": assignments,
        "submissions": submissions,
        "announcements": announcements,
        "nav": "classroom",
    })


@login_required
def section_roster(request, section_id):
    section = get_object_or_404(Section, id=section_id, teacher=request.user)
    enrollments = Enrollment.objects.filter(section=section, is_active=True).select_related("student")
    return render(request, "school/section_roster.html", {
        "section": section,
        "enrollments": enrollments,
    })


@login_required
def request_swap(request):
    current_sem = Semester.objects.filter(is_current=True).first()
    if not current_sem:
        messages.warning(request, "No current semester is set. Ask an admin.")
        return redirect("dashboard")

    existing = ElectiveSwapRequest.objects.filter(
        student=request.user, semester=current_sem, status="pending"
    ).first()
    if existing:
        messages.info(request, "You already have a pending swap request for this semester.")
        return redirect("dashboard")

    form = ElectiveSwapRequestForm(
        request.POST or None, student=request.user, semester=current_sem
    )
    if request.method == "POST" and form.is_valid():
        swap = form.save(commit=False)
        swap.student = request.user
        swap.semester = current_sem
        swap.status = "pending"
        try:
            swap.full_clean()
            swap.save()
            messages.success(request, "Swap request submitted. A teacher will review it.")
            return redirect("dashboard")
        except Exception as e:
            messages.error(request, str(e))
    return render(request, "school/request_swap.html", {"form": form, "semester": current_sem})


@login_required
def review_swap(request, swap_id):
    swap = get_object_or_404(
        ElectiveSwapRequest,
        id=swap_id,
        status="pending",
        from_section__teacher=request.user,
    )
    if request.method == "POST":
        action = request.POST.get("action")
        notes = request.POST.get("teacher_notes", "")
        swap.reviewed_by = request.user
        swap.reviewed_at = timezone.now()
        swap.teacher_notes = notes
        if action == "approve":
            Enrollment.objects.filter(
                student=swap.student, section=swap.from_section, is_active=True
            ).update(is_active=False)
            Enrollment.objects.update_or_create(
                student=swap.student,
                section=swap.to_section,
                defaults={"is_active": True},
            )
            swap.status = "approved"
            messages.success(request, "Swap approved. Enrollment updated.")
        else:
            swap.status = "denied"
            messages.info(request, "Swap denied. Student may request again.")
        swap.save()
        return redirect("dashboard")
    return render(request, "school/review_swap.html", {"swap": swap})


@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id, is_published=True)
    if not Enrollment.objects.filter(
        student=request.user, section=assignment.section, is_active=True
    ).exists():
        return HttpResponseForbidden("Not enrolled in this section.")

    submission, _ = Submission.objects.get_or_create(
        assignment=assignment, student=request.user
    )
    form = SubmissionForm(request.POST or None, request.FILES or None, instance=submission)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Assignment submitted.")
        return redirect("student_section_detail", section_id=assignment.section_id)
    return render(request, "school/submit_assignment.html", {
        "form": form, "assignment": assignment, "submission": submission,
    })


@login_required
def grade_submission(request, submission_id):
    submission = get_object_or_404(
        Submission, id=submission_id, assignment__section__teacher=request.user
    )
    form = GradeSubmissionForm(request.POST or None, instance=submission)
    if request.method == "POST" and form.is_valid():
        sub = form.save(commit=False)
        sub.graded_by = request.user
        sub.graded_at = timezone.now()
        sub.save()
        messages.success(request, "Grade saved.")
        return redirect("section_roster", section_id=submission.assignment.section_id)
    return render(request, "school/grade_submission.html", {
        "form": form, "submission": submission,
    })


@login_required
def create_assignment(request):
    form = AssignmentForm(request.POST or None, teacher=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Assignment created.")
        return redirect("dashboard")
    return render(request, "school/assignment_form.html", {"form": form})


@login_required
def create_lesson(request):
    form = LessonForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Lesson created.")
        return redirect("dashboard")
    return render(request, "school/lesson_form.html", {"form": form})


@login_required
def create_announcement(request):
    form = AnnouncementForm(request.POST or None, teacher=request.user)
    if request.method == "POST" and form.is_valid():
        ann = form.save(commit=False)
        ann.author = request.user
        ann.save()
        messages.success(request, "Announcement posted.")
        return redirect("dashboard")
    return render(request, "school/announcement_form.html", {"form": form})


@login_required
def inbox(request):
    messages_list = Message.objects.filter(recipient=request.user).select_related(
        "sender"
    ).order_by("-sent_at")[:50]
    return render(request, "school/inbox.html", {"messages_list": messages_list, "nav": "messages"})


@login_required
def view_message(request, message_id):
    msg = get_object_or_404(Message, id=message_id, recipient=request.user)
    if not msg.is_read:
        msg.is_read = True
        msg.save(update_fields=["is_read"])
    return render(request, "school/view_message.html", {"msg": msg, "nav": "messages"})


@login_required
def send_message(request):
    form = MessageForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        msg = form.save(commit=False)
        msg.sender = request.user
        msg.save()
        messages.success(request, "Message sent.")
        return redirect("inbox")
    return render(request, "school/send_message.html", {"form": form, "nav": "messages"})


@login_required
def seed_demo_view(request):
    from django.conf import settings
    from django.core.management import call_command
    from io import StringIO
    if not settings.DEBUG:
        return HttpResponseForbidden("Seed disabled when DEBUG is False.")
    out = StringIO()
    call_command("seed_demo", stdout=out)
    # Also enroll the logged-in student in the demo sections
    Profile.objects.get_or_create(user=request.user, defaults={"role": "student"})
    for section in Section.objects.filter(semester__is_current=True):
        Enrollment.objects.get_or_create(
            student=request.user, section=section, defaults={"is_active": True}
        )
        Enrollment.objects.filter(student=request.user, section=section).update(is_active=True)
    messages.success(request, "Demo courses loaded into your account!")
    return redirect("dashboard")
