from django.core.management.base import BaseCommand
from school.models import Course
from school.course_catalog_data import COURSES, CATEGORIES


class Command(BaseCommand):
    help = "Load the APA course library into Course rows (idempotent by code)."

    def handle(self, *args, **options):
        labels = dict(CATEGORIES)
        created = updated = 0
        for code, title, cat, elective, desc in COURSES:
            grade = "9,10,11,12"
            obj, was_created = Course.objects.update_or_create(
                code=code,
                defaults={
                    "title": title,
                    "description": desc,
                    "is_elective": elective,
                    "grade_levels": grade,
                },
            )
            if was_created:
                created += 1
            else:
                updated += 1
        self.stdout.write(self.style.SUCCESS(
            f"Catalog ready: {created} created, {updated} updated. Categories: {', '.join(labels.values())}"
        ))
