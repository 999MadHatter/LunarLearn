"""
Course map (Edgenuity-style): units/lessons with checkmarks, You Are Here, Next Activity.
Subject-style: resume where left off, clear progress.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Profile, Enrollment, Section, Lesson, LessonProgress
from .resume import next_lesson_for_student


@login_required
def course_map(request, section_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    section = get_object_or_404(Section, id=section_id)

    is_staff = profile.role in ('teacher', 'admin')
    is_owner = section.teacher_id == request.user.id
    is_co = section.co_teachers.filter(id=request.user.id).exists() if hasattr(section, 'co_teachers') else False
    enrolled = Enrollment.objects.filter(
        student=request.user, section=section, is_active=True
    ).exists()

    if not (enrolled or is_staff and (is_owner or is_co or profile.role == 'admin')):
        messages.error(request, 'You are not in this class.')
        return redirect('classroom')

    lessons = list(
        Lesson.objects.filter(course=section.course, is_published=True).order_by('order', 'id')
    )
    progress_map = {
        p.lesson_id: p
        for p in LessonProgress.objects.filter(
            student=request.user, lesson__course=section.course
        )
    }

    rows = []
    completed = 0
    current_id = None
    for lesson in lessons:
        p = progress_map.get(lesson.id)
        read = bool(p and p.read_done)
        video = bool(p and p.video_done)
        quiz = bool(p and p.prequiz_done)
        done = read and video and quiz
        if done:
            completed += 1
        status = 'done' if done else ('active' if current_id is None else 'locked')
        if status == 'active':
            current_id = lesson.id
        # Soft lock: still openable, but marked
        rows.append({
            'lesson': lesson,
            'read': read,
            'video': video,
            'quiz': quiz,
            'done': done,
            'status': status,
        })

    total = len(lessons) or 1
    pct = int(round(100 * completed / total)) if lessons else 0
    next_lesson = next_lesson_for_student(request.user, section.course)

    return render(request, 'school/course_map.html', {
        'section': section,
        'rows': rows,
        'completed': completed,
        'total': len(lessons),
        'pct': pct,
        'next_lesson': next_lesson,
        'nav': 'classroom',
        'role': profile.role,
        'title_label': section.display_name or section.course.title,
    })
