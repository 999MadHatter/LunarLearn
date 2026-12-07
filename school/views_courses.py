from django.shortcuts import render
from .course_catalog_data import CATEGORIES, courses_by_category, COURSES


def course_library(request):
    q = (request.GET.get("q") or "").strip().lower()
    category = (request.GET.get("category") or "").strip()

    grouped = []
    for key, label, items in courses_by_category():
        if category and key != category:
            continue
        filtered = items
        if q:
            filtered = [
                c for c in items
                if q in c["title"].lower() or q in c["code"].lower() or q in c["description"].lower()
            ]
        if filtered:
            grouped.append((key, label, filtered))

    return render(request, "school/courses.html", {
        "grouped": grouped,
        "q": request.GET.get("q") or "",
        "category": category,
        "category_choices": CATEGORIES,
        "total": sum(len(g[2]) for g in grouped),
    })
