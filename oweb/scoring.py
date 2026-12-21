

from __future__ import annotations
from .deps import List
from .ui_helpers import nfo, row, score_badge, section_line

# ════════════════════════════════════════════════════════════════
#   SCORE ENGINE
# ════════════════════════════════════════════════════════════════

SCORED_MODULES = (("headers", 60), ("ssl", 40), ("cookies", 20))

def grade_letter(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"

def posture_card(report_data: dict) -> dict:
    """Score headers, TLS, and cookies. Technology matches are not points."""
    scores = report_data.get("_scores") or {}
    earned = possible = 0
    ran: List[str] = []
    missing: List[str] = []
    for key, maximum in SCORED_MODULES:
        if key not in scores:
            missing.append(key)
            continue
        try:
            points = int(scores[key])
        except (TypeError, ValueError):
            points = 0
        points = max(0, min(points, maximum))
        earned += points
        possible += maximum
        ran.append(key)
    measured = round(100 * earned / possible) if possible else 0
    completeness = round(100 * len(ran) / len(SCORED_MODULES))
    letter = grade_letter(measured)
    notes: List[str] = []
    if not ran:
        notes.append("No scored modules")
    elif missing:
        notes.append("Not measured: " + ", ".join(missing))
        if letter == "A":
            letter = "B"
            notes.append("Grade capped because the scan is incomplete")
    return {
        "score": measured,
        "grade": letter,
        "completeness": completeness,
        "earned": earned,
        "possible": possible,
        "ran": ran,
        "missing": missing,
        "notes": notes,
    }

def print_posture(report_data: dict) -> None:
    card = report_data.get("posture") or posture_card(report_data)
    section_line("Posture Card")
    row("Score", score_badge(card["score"]))
    row("Grade", card["grade"])
    row("Completeness", f"{card['completeness']}%")
    row("Points", f"{card['earned']}/{card['possible']}")
    for note in card["notes"]:
        nfo(note)

def compute_final_score(report_data: dict) -> int:
    card = posture_card(report_data)
    report_data["security_score"] = card["score"]
    report_data["posture"] = card
    return card["score"]
