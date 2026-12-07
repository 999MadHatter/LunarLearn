import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import (
    Profile, Enrollment, Lesson, Assignment, Submission,
    PreQuiz, PreQuizQuestion, PreQuizAttempt, LessonProgress,
)
from .video_suggest import apply_suggestion_to_lesson, youtube_search_url


def _enrolled_or_teacher(request, course):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role in ("teacher", "admin"):
        return True
    return Enrollment.objects.filter(
        student=request.user, is_active=True, section__course=course
    ).exists()


@login_required
def lesson_player(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id, is_published=True)
    if not _enrolled_or_teacher(request, lesson.course):
        messages.error(request, "You are not enrolled in this course.")
        return redirect("dashboard")

    progress, _ = LessonProgress.objects.get_or_create(
        student=request.user, lesson=lesson
    )

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "mark_read":
            progress.read_done = True
            progress.save(update_fields=["read_done", "updated_at"])
            messages.success(request, "Lesson reading marked complete.")
            return redirect("lesson_player", lesson_id=lesson.id)
        if action == "mark_video":
            progress.video_done = True
            progress.save(update_fields=["video_done", "updated_at"])
            messages.success(request, "Video marked complete.")
            return redirect("lesson_player", lesson_id=lesson.id)
        if action == "prequiz":
            prequiz = getattr(lesson, "prequiz", None)
            if not prequiz:
                messages.error(request, "No pre-quiz for this lesson.")
                return redirect("lesson_player", lesson_id=lesson.id)
            answers = {}
            score = 0
            qs = list(prequiz.questions.all())
            for q in qs:
                ans = (request.POST.get(f"q_{q.id}") or "").upper()
                answers[str(q.id)] = ans
                if ans == (q.correct or "A").upper():
                    score += 1
            PreQuizAttempt.objects.create(
                prequiz=prequiz,
                student=request.user,
                score=score,
                max_score=len(qs),
                answers_json=json.dumps(answers),
            )
            progress.prequiz_done = True
            progress.save(update_fields=["prequiz_done", "updated_at"])
            messages.success(request, f"Pre-quiz score: {score}/{len(qs)}")
            return redirect("lesson_player", lesson_id=lesson.id)

    prequiz = None
    questions = []
    try:
        prequiz = lesson.prequiz
        questions = list(prequiz.questions.all()[:3])
    except Exception:
        pass

    related_assignments = Assignment.objects.filter(
        lesson=lesson, is_published=True
    ).order_by("due_date")

    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "school/lesson_player.html", {
        "lesson": lesson,
        "progress": progress,
        "prequiz": prequiz,
        "questions": questions,
        "assignments": related_assignments,
        "nav": "classroom",
        "role": profile.role,
        "search_url": youtube_search_url(lesson.video_search_query or lesson.title),
    })


@login_required
def teacher_auto_video(request, lesson_id):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role not in ("teacher", "admin"):
        messages.error(request, "Teachers only.")
        return redirect("dashboard")
    lesson = get_object_or_404(Lesson, id=lesson_id)
    msg = apply_suggestion_to_lesson(lesson)
    messages.info(request, msg)
    return redirect("lesson_player", lesson_id=lesson.id)
