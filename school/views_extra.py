from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from .models import (
    Profile, Course, Section, Enrollment, Semester,
    Assignment, Submission, Lesson,
)
from .forms import StudentSignUpForm
from .resume import next_lesson_for_student


@login_required
def catalog(request):
    from .views_courses import course_library
    return course_library(request)


@login_required
def classroom(request):
    """Student/teacher hub: all classes for this user."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    rows = []

    if profile.role == 'student':
        enrollments = (
            Enrollment.objects.filter(student=request.user, is_active=True)
            .select_related('section', 'section__course', 'section__teacher', 'section__semester')
            .order_by('section__course__code')
        )
        for e in enrollments:
            s = e.section
            lesson = next_lesson_for_student(request.user, s.course)
            rows.append({
                'section': s,
                'title': s.display_name or s.course.title,
                'code': s.course.code,
                'teacher': s.teacher.get_full_name() if s.teacher else 'TBA',
                'resume_lesson': lesson,
                'progress_label': _progress_label(request.user, s.course),
            })
    else:
        # Teachers see classes they own or co-teach
        owned = Section.objects.filter(teacher=request.user).select_related('course', 'semester')
        co = Section.objects.filter(co_teachers=request.user).select_related('course', 'semester')
        seen = set()
        for s in list(owned) + list(co):
            if s.id in seen:
                continue
            seen.add(s.id)
            rows.append({
                'section': s,
                'title': s.display_name or s.course.title,
                'code': s.course.code,
                'teacher': s.teacher.get_full_name() if s.teacher else 'TBA',
                'resume_lesson': None,
                'progress_label': f'{s.enrolled_count} students',
                'is_teacher': True,
            })

    return render(request, 'school/classroom_hub.html', {
        'rows': rows,
        'nav': 'classroom',
        'role': profile.role,
    })


def _progress_label(student, course):
    lessons = list(Lesson.objects.filter(course=course, is_published=True).order_by('order'))
    if not lessons:
        return 'No lessons yet'
    from .models import LessonProgress
    done = 0
    for lesson in lessons:
        p = LessonProgress.objects.filter(student=student, lesson=lesson).first()
        if p and p.read_done and p.video_done and p.prequiz_done:
            done += 1
    return f'{done}/{len(lessons)} lessons'


@login_required
def tools(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'school/tools.html', {'nav': 'tools', 'role': profile.role})


@login_required
def my_scores(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    subs = (
        Submission.objects.filter(student=request.user)
        .select_related('assignment', 'assignment__section', 'assignment__section__course')
        .order_by('-submitted_at')[:50]
    )
    return render(request, 'school/my_scores.html', {
        'subs': subs, 'nav': 'scores', 'role': profile.role,
    })


@login_required
def settings_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'school/settings_page.html', {
        'profile': profile, 'nav': 'settings', 'role': profile.role,
    })


@login_required
def teacher_create_student(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ('teacher', 'admin'):
        messages.error(request, 'Teachers only.')
        return redirect('dashboard')
    form = StudentSignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        p, _ = Profile.objects.get_or_create(user=user)
        p.role = 'student'
        p.grade_level = form.cleaned_data.get('grade_level')
        p.save()
        messages.success(request, f'Student {user.username} created.')
        return redirect('dashboard')
    return render(request, 'school/teacher_create_student.html', {
        'form': form, 'nav': 'classroom', 'role': profile.role,
    })


@login_required
def claim_sections(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ('teacher', 'admin'):
        messages.error(request, 'Teachers only.')
        return redirect('dashboard')
    open_sections = Section.objects.filter(teacher__isnull=True).select_related('course', 'semester')
    if request.method == 'POST':
        sid = request.POST.get('section_id')
        section = Section.objects.filter(id=sid, teacher__isnull=True).first()
        if section:
            section.teacher = request.user
            section.save(update_fields=['teacher'])
            messages.success(request, f'You now teach {section.display_name or section.course.code}.')
        return redirect('dashboard')
    return render(request, 'school/claim_sections.html', {
        'open_sections': open_sections, 'nav': 'classroom', 'role': profile.role,
    })
