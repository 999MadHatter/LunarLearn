"""
Draft scoring helpers. Official grades always require a teacher.
"""
import json
from decimal import Decimal


def suggest_draft_from_rubric(submission):
    """
    Very simple rule-based suggestion for development:
    - If no content and no file → 0
    - Else score by relative length vs a soft target, capped by rubric/assignment max
    Real AI rubric scoring comes later and still only writes drafts.
    """
    assignment = submission.assignment
    max_points = assignment.max_points or 100
    if assignment.rubric_id and assignment.rubric:
        max_points = assignment.rubric.max_points or max_points

    text = (submission.content or "").strip()
    has_file = bool(submission.file)

    if not text and not has_file:
        return Decimal("0"), "No work submitted.", "rule_based"

    # Completeness heuristic (placeholder until AI rubric)
    length = len(text)
    if has_file and length < 20:
        score = max_points * Decimal("0.85")
        feedback = "File attached. Teacher should review against the rubric."
    elif length >= 400:
        score = max_points * Decimal("0.9")
        feedback = "Substantial written response. Review rubric criteria before publishing."
    elif length >= 150:
        score = max_points * Decimal("0.75")
        feedback = "Moderate response. Check rubric for missing criteria."
    elif length >= 40:
        score = max_points * Decimal("0.55")
        feedback = "Short response. May miss rubric criteria."
    else:
        score = max_points * Decimal("0.35")
        feedback = "Very short response. Teacher review required."

    score = score.quantize(Decimal("0.01"))
    if assignment.rubric_id and assignment.rubric and assignment.rubric.instructions:
        feedback += " Rubric notes: " + assignment.rubric.instructions[:240]

    return score, feedback, "rule_based"


def parse_criteria(rubric):
    try:
        data = json.loads(rubric.criteria_json or "[]")
        return data if isinstance(data, list) else []
    except Exception:
        return []
