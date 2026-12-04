"""Helpers for student progress display."""
from .models import Assignment, Submission, Enrollment


def enrollment_progress(enrollment):
    """Return 0-100 percent of published assignments submitted."""
    section = enrollment.section
    total = Assignment.objects.filter(section=section, is_published=True).count()
    if total == 0:
        return 10  # show a small bar so the UI isn't empty
    done = Submission.objects.filter(
        student=enrollment.student,
        assignment__section=section,
        assignment__is_published=True,
    ).count()
    return min(100, int(round(100 * done / total)))


def annotate_enrollments(enrollments):
    """Attach .progress_pct to each enrollment in a list/queryset."""
    items = list(enrollments)
    for e in items:
        e.progress_pct = enrollment_progress(e)
    return items
