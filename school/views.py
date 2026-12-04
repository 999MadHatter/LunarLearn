from django.shortcuts import render, redirect, get_object_or_404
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


def home(request):
    """Landing. Prefer real template; never block on auth session errors."""
    try:
        # Avoid touching session/user if DB still empty
        from django.db import connection
        tables = connection.introspection.table_names()
        if 'auth_user' in tables and getattr(request, 'user', None) is not None:
            try:
                if request.user.is_authenticated:
                    return redirect('dashboard')
            except Exception:
                pass
        return render(request, 'school/home.html')
    except Exception as e:
        return HttpResponse(
            "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Subject</title>"
            "<style>body{font-family:system-ui;background:#0b0618;color:#fff;"
            "display:flex;align-items:center;justify-content:center;min-height:100vh;"
            "margin:0;text-align:center}a{color:#a78bfa;margin:0 .5rem}</style></head><body>"
            "<div><h1>Subject.</h1><p>Anderson Preparatory Academy</p>"
            "<p><a href='/login/'>Login</a><a href='/health/'>Health</a></p>"
            f"<!-- {type(e).__name__}: {e} --></div></body></html>",
            content_type='text/html',
        )


def health(request):
    return HttpResponse('ok')


@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role in ('teacher', 'admin'):
        return teacher_dashboard(request)
    from .views_student_dash import student_dashboard
    return student_dashboard(request)


@login_required
def teacher_dashboard(request):
    from .views_teacher import teacher_dashboard as td
    return td(request)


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
    announcements = Announcement.objects.filter(section=section).order_by('-is_pinned', '-created_at')
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'school/student_section_detail.html', {
        'section': section,
        'lessons': lessons,
        'assignments': assignments,
        'submissions': submissions,
        'announcements': announcements,
        'nav': 'classroom',
        'role': profile.role,
    })


@login_required
def request_swap(request):
    current_sem = Semester.objects.filter(is_current=True).first()
    if not current_sem:
        messages.warning(request, 'No current semester is set.')
        return redirect('dashboard')
    existing = ElectiveSwapRequest.objects.filter(
        student=request.user, semester=current_sem, status='pending'
    ).first()
    if existing:
        messages.info(request, 'You already have a pending swap request.')
        return redirect('dashboard')
    form = ElectiveSwapRequestForm(
        request.POST or None, student=request.user, semester=current_sem
    )
    if request.method == 'POST' and form.is_valid():
        swap = form.save(commit=False)
        swap.student = request.user
        swap.semester = current_sem
        swap.status = 'pending'
        try:
            swap.full_clean()
            swap.save()
            messages.success(request, 'Swap request submitted.')
            return redirect('dashboard')
        except Exception as e:
            messages.error(request, str(e))
    return render(request, 'school/request_swap.html', {'form': form, 'semester': current_sem})


@login_required
def review_swap(request, swap_id):
    swap = get_object_or_404(
        ElectiveSwapRequest, id=swap_id, status='pending', from_section__teacher=request.user,
    )
    if request.method == 'POST':
        action = request.POST.get('action')
        notes = request.POST.get('teacher_notes', '')
        swap.reviewed_by = request.user
        swap.reviewed_at = timezone.now()
        swap.teacher_notes = notes
        if action == 'approve':
            Enrollment.objects.filter(
                student=swap.student, section=swap.from_section, is_active=True
            ).update(is_active=False)
            Enrollment.objects.update_or_create(
                student=swap.student, section=swap.to_section, defaults={'is_active': True},
            )
            swap.status = 'approved'
            messages.success(request, 'Swap approved.')
        else:
            swap.status = 'denied'
            messages.info(request, 'Swap denied.')
        swap.save()
        return redirect('dashboard')
    return render(request, 'school/review_swap.html', {'swap': swap})


@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id, is_published=True)
    if not Enrollment.objects.filter(
        student=request.user, section=assignment.section, is_active=True
    ).exists():
        return HttpResponseForbidden('Not enrolled.')
    submission, _ = Submission.objects.get_or_create(
        assignment=assignment, student=request.user
    )
    form = SubmissionForm(request.POST or None, request.FILES or None, instance=submission)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Assignment submitted.')
        return redirect('student_section_detail', section_id=assignment.section_id)
    return render(request, 'school/submit_assignment.html', {
        'form': form, 'assignment': assignment, 'submission': submission,
    })


@login_required
def grade_submission(request, submission_id):
    submission = get_object_or_404(
        Submission, id=submission_id, assignment__section__teacher=request.user
    )
    form = GradeSubmissionForm(request.POST or None, instance=submission)
    if request.method == 'POST' and form.is_valid():
        sub = form.save(commit=False)
        sub.graded_by = request.user
        sub.graded_at = timezone.now()
        sub.save()
        messages.success(request, 'Grade saved.')
        return redirect('section_roster', section_id=submission.assignment.section_id)
    return render(request, 'school/grade_submission.html', {
        'form': form, 'submission': submission,
    })


@login_required
def create_assignment(request):
    form = AssignmentForm(request.POST or None, teacher=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Assignment created.')
        return redirect('dashboard')
    return render(request, 'school/assignment_form.html', {'form': form})


@login_required
def create_lesson(request):
    form = LessonForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Lesson created.')
        return redirect('dashboard')
    return render(request, 'school/lesson_form.html', {'form': form})


@login_required
def create_announcement(request):
    form = AnnouncementForm(request.POST or None, teacher=request.user)
    if request.method == 'POST' and form.is_valid():
        ann = form.save(commit=False)
        ann.author = request.user
        ann.save()
        messages.success(request, 'Announcement posted.')
        return redirect('dashboard')
    return render(request, 'school/announcement_form.html', {'form': form})


@login_required
def inbox(request):
    messages_list = Message.objects.filter(recipient=request.user).select_related(
        'sender'
    ).order_by('-sent_at')[:50]
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'school/inbox.html', {
        'messages_list': messages_list, 'nav': 'messages', 'role': profile.role,
    })


@login_required
def view_message(request, message_id):
    msg = get_object_or_404(Message, id=message_id, recipient=request.user)
    if not msg.is_read:
        msg.is_read = True
        msg.save(update_fields=['is_read'])
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'school/view_message.html', {'msg': msg, 'nav': 'messages', 'role': profile.role})


@login_required
def send_message(request):
    form = MessageForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        msg = form.save(commit=False)
        msg.sender = request.user
        msg.save()
        messages.success(request, 'Message sent.')
        return redirect('inbox')
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'school/send_message.html', {'form': form, 'nav': 'messages', 'role': profile.role})


@login_required
def seed_demo_view(request):
    from django.conf import settings
    from django.core.management import call_command
    from io import StringIO
    if not settings.DEBUG:
        return HttpResponseForbidden('Seed disabled when DEBUG is False.')
    out = StringIO()
    try:
        call_command('seed_demo', stdout=out)
    except Exception as e:
        messages.error(request, f'Seed error: {e}')
        return redirect('dashboard')
    Profile.objects.get_or_create(user=request.user, defaults={'role': 'student'})
    for section in Section.objects.filter(semester__is_current=True):
        Enrollment.objects.update_or_create(
            student=request.user, section=section, defaults={'is_active': True}
        )
    messages.success(request, 'Demo courses loaded into your account!')
    return redirect('dashboard')
