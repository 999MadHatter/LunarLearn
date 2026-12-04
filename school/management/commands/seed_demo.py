from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from school.models import (
    Profile, Semester, Course, Section, Enrollment, Lesson, Assignment,
)


class Command(BaseCommand):
    help = "Create demo semester, courses, teacher, student, and sample section data"

    def handle(self, *args, **options):
        teacher, created = User.objects.get_or_create(
            username="teacher1",
            defaults={
                "first_name": "Alex",
                "last_name": "Rivera",
                "email": "teacher1@andersonprep.local",
            },
        )
        if created:
            teacher.set_password("TeacherDemo1!")
            teacher.save()
        Profile.objects.update_or_create(user=teacher, defaults={"role": "teacher"})
        self.stdout.write(self.style.SUCCESS("Teacher: teacher1 / TeacherDemo1!"))

        student, created = User.objects.get_or_create(
            username="student1",
            defaults={
                "first_name": "Jordan",
                "last_name": "Lee",
                "email": "student1@andersonprep.local",
            },
        )
        if created:
            student.set_password("StudentDemo1!")
            student.save()
        Profile.objects.update_or_create(
            user=student, defaults={"role": "student", "grade_level": 10}
        )
        self.stdout.write(self.style.SUCCESS("Student: student1 / StudentDemo1!"))

        today = date.today()
        sem, _ = Semester.objects.get_or_create(
            name="Spring 2026",
            defaults={
                "start_date": today - timedelta(days=30),
                "end_date": today + timedelta(days=120),
                "is_current": True,
            },
        )
        Semester.objects.exclude(pk=sem.pk).update(is_current=False)
        sem.is_current = True
        sem.save()

        courses = [
            ("ENG10", "English 10", False),
            ("ALG1", "Algebra I", False),
            ("ART1", "Digital Art", True),
            ("MUS1", "Music Appreciation", True),
        ]
        course_objs = {}
        for code, title, elective in courses:
            c, _ = Course.objects.get_or_create(
                code=code,
                defaults={
                    "title": title,
                    "is_elective": elective,
                    "grade_levels": "9,10,11,12",
                    "description": f"{title} for APA high school students.",
                },
            )
            course_objs[code] = c

        for code, course in course_objs.items():
            section, _ = Section.objects.get_or_create(
                course=course,
                semester=sem,
                name="Section A",
                defaults={
                    "teacher": teacher,
                    "max_students": 30,
                    "meet_url": "https://meet.google.com/lookup/demo-apa",
                },
            )
            if not section.meet_url:
                section.meet_url = "https://meet.google.com/lookup/demo-apa"
                section.teacher = teacher
                section.save()
            if code in ("ENG10", "ALG1", "ART1"):
                Enrollment.objects.get_or_create(
                    student=student, section=section, defaults={"is_active": True}
                )
            if code == "ENG10":
                Lesson.objects.get_or_create(
                    course=course,
                    title="Welcome & syllabus",
                    defaults={
                        "content": "Course overview, expectations, and how live Meet sessions work.",
                        "order": 1,
                        "is_published": True,
                    },
                )
                Assignment.objects.get_or_create(
                    section=section,
                    title="Introduction post",
                    defaults={
                        "description": "Write a short introduction about yourself and your learning goals.",
                        "due_date": timezone.now() + timedelta(days=7),
                        "max_points": 20,
                        "is_published": True,
                    },
                )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
