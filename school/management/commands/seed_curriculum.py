from django.core.management.base import BaseCommand
from school.models import Course, Lesson, PreQuiz, PreQuizQuestion, Unit
from school.course_catalog_data import COURSES
from school.curriculum_templates import outline_for_course
from school.video_suggest import apply_suggestion_to_lesson, build_search_query


class Command(BaseCommand):
    help = "Install premade semester lessons for catalog courses (platform content, not teacher-authored)."

    def add_arguments(self, parser):
        parser.add_argument("--videos", action="store_true", help="Auto-suggest YouTube videos for each lesson")
        parser.add_argument("--limit", type=int, default=0, help="Only first N courses (0 = all)")
        parser.add_argument("--code", type=str, default="", help="Only one course code")

    def handle(self, *args, **options):
        want_videos = options["videos"]
        limit = options["limit"]
        only = (options["code"] or "").strip().upper()

        rows = list(COURSES)
        if only:
            rows = [r for r in rows if r[0] == only]
        if limit:
            rows = rows[:limit]

        lessons_made = 0
        courses_touched = 0

        for code, title, cat, elective, desc in rows:
            course, _ = Course.objects.update_or_create(
                code=code,
                defaults={
                    "title": title,
                    "description": desc,
                    "is_elective": elective,
                    "grade_levels": "9,10,11,12",
                },
            )
            unit, _ = Unit.objects.get_or_create(
                course=course, title="Semester path", defaults={"order": 1}
            )
            outline = outline_for_course(code, title, cat)
            for order, (ltitle, content) in enumerate(outline, start=1):
                lesson, created = Lesson.objects.update_or_create(
                    course=course,
                    order=order,
                    defaults={
                        "title": ltitle,
                        "content": content,
                        "unit": unit,
                        "is_published": True,
                        "estimated_minutes": 30,
                        "video_search_query": build_search_query(title, ltitle),
                    },
                )
                if created:
                    lessons_made += 1
                # Sample pre-quiz on weeks 1, 4, 8, 12
                if order in (1, 4, 8, 12):
                    pq, _ = PreQuiz.objects.get_or_create(lesson=lesson, defaults={"title": "Pre-quiz"})
                    if not pq.questions.exists():
                        PreQuizQuestion.objects.create(
                            prequiz=pq,
                            order=1,
                            prompt=f"What is the best first step for: {ltitle}?",
                            choice_a="Read the lesson goals and skim the guide",
                            choice_b="Skip straight to the assignment",
                            choice_c="Ignore the video",
                            choice_d="Guess randomly",
                            correct="A",
                        )
                        PreQuizQuestion.objects.create(
                            prequiz=pq,
                            order=2,
                            prompt="After reading, you should:",
                            choice_a="Watch the video and try the checks",
                            choice_b="Close the laptop immediately",
                            choice_c="Only message friends",
                            correct="A",
                        )
                if want_videos and not lesson.video_url:
                    try:
                        apply_suggestion_to_lesson(lesson)
                    except Exception as e:
                        self.stdout.write(f"Video skip {code} #{order}: {e}")
            courses_touched += 1
            self.stdout.write(f"Curriculum ready: {code} ({len(outline)} lessons)")

        self.stdout.write(self.style.SUCCESS(
            f"Done. Courses: {courses_touched}, new lessons created: {lessons_made}"
        ))
