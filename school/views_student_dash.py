from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Profile, Enrollment, Lesson, LessonProgress
from .resume import next_lesson_for_student


@login_required
def student_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    enrollments = (
        Enrollment.objects.filter(student=request.user, is_active=True)
        .select_related('section', 'section__course', 'section__teacher')
        .order_by('section__course__code')
    )
    course_cards = []
    for e in enrollments:
        s = e.section
        lessons = list(Lesson.objects.filter(course=s.course, is_published=True))
        total = len(lessons) or 1
        done = 0
        for lesson in lessons:
            p = LessonProgress.objects.filter(student=request.user, lesson=lesson).first()
            if p and p.read_done and p.video_done and p.prequiz_done:
                done += 1
        pct = int(round(100 * done / total)) if lessons else 0
        course_cards.append({
            'section': s,
            'code': s.course.code,
            'title': s.display_name or s.course.title,
            'teacher': (s.teacher.get_full_name() or s.teacher.username) if s.teacher else 'TBA',
            'pct': pct,
            'next_lesson': next_lesson_for_student(request.user, s.course),
        })

    return render(request, 'school/student_dashboard.html', {
        'course_cards': course_cards,
        'nav': 'home',
        'role': profile.role,
    })
