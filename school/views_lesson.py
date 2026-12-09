import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import (
    Profile, Enrollment, Lesson, Assignment, Submission,
    PreQuiz, PreQuizQuestion, PreQuizAttempt, LessonProgress, Section,
)
from .video_suggest import apply_suggestion_to_lesson, youtube_search_url
from .resume import next_lesson_for_student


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
            messages.success(request, "Warm-up / reading complete.")
            return redirect("lesson_player", lesson_id=lesson.id)
        if action == "mark_video":
            if not progress.read_done:
                messages.warning(request, "Finish the reading step first.")
                return redirect("lesson_player", lesson_id=lesson.id)
            progress.video_done = True
            progress.save(update_fields=["video_done", "updated_at"])
            messages.success(request, "Video marked complete.")
            return redirect("lesson_player", lesson_id=lesson.id)
        if action == "prequiz":
            if not progress.video_done:
                messages.warning(request, "Watch the video first.")
                return redirect("lesson_player", lesson_id=lesson.id)
            prequiz = getattr(lesson, "prequiz", None)
            if not prequiz:
                messages.error(request, "No check-for-understanding on this lesson yet.")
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
            messages.success(request, f"Check complete: {score}/{len(qs)}")
            return redirect("lesson_player", lesson_id=lesson.id)

    prequiz = None
    questions = []
    try:
        prequiz = lesson.prequiz
        questions = list(prequiz.questions.all()[:5])
    except Exception:
        pass

    related_assignments = Assignment.objects.filter(
        lesson=lesson, is_published=True
    ).order_by("due_date")

    # Subject-style step index for UI highlight
    if not progress.read_done:
        current_step = 1
    elif not progress.video_done:
        current_step = 2
    elif not progress.prequiz_done:
        current_step = 3
    else:
        current_step = 4

    nxt = next_lesson_for_student(request.user, lesson.course)
    # If this lesson is fully done and next is different, show next CTA
    show_next = (
        progress.read_done and progress.video_done and progress.prequiz_done
        and nxt and nxt.id != lesson.id
    )

    # Section for course map link (first enrollment match)
    section = (
        Section.objects.filter(
            course=lesson.course,
            enrollments__student=request.user,
            enrollments__is_active=True,
        ).first()
        or Section.objects.filter(course=lesson.course, teacher=request.user).first()
    )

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
        "current_step": current_step,
        "show_next": show_next,
        "next_lesson": nxt,
        "section": section,
        "lesson_complete": progress.read_done and progress.video_done and progress.prequiz_done,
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
