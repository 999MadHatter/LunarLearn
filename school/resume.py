"""Subject / Edgenuity style: send student to the next incomplete lesson step."""
from .models import Lesson, LessonProgress, Enrollment


def next_lesson_for_student(student, course):
    lessons = list(
        Lesson.objects.filter(course=course, is_published=True).order_by('order', 'id')
    )
    if not lessons:
        return None
    progress = {
        p.lesson_id: p
        for p in LessonProgress.objects.filter(student=student, lesson__course=course)
    }
    for lesson in lessons:
        p = progress.get(lesson.id)
        if not p or not (p.read_done and p.video_done and p.prequiz_done):
            return lesson
    return lessons[-1]  # all done → last lesson


def section_open_url_name_and_id(student, section):
    """Return ('lesson_player', lesson_id) or ('student_section_detail', section_id)."""
    lesson = next_lesson_for_student(student, section.course)
    if lesson:
        return 'lesson_player', lesson.id
    return 'student_section_detail', section.id
