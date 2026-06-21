"""Post-incident report generation."""

from datetime import datetime, timezone

from engine.loader import load_scenario


def _grade(percentage: float) -> str:
    if percentage >= 90:
        return "A"
    if percentage >= 80:
        return "B"
    if percentage >= 70:
        return "C"
    if percentage >= 60:
        return "D"
    return "F"


_RECOMMENDATIONS = {
    "A": "Excellent response. Your decisions aligned with incident response best practices.",
    "B": "Strong response with minor gaps. Review the flagged stages to reach best practice.",
    "C": "Adequate response. Several decisions deviated from best practice—revisit containment and recovery procedures.",
    "D": "Below-par response. Significant improvements are needed; consider tabletop training on this scenario.",
    "F": "Poor response. The incident was likely worsened by these decisions. Prioritize foundational IR training.",
}


def generate_report(session: dict) -> dict:
    """Build a post-incident report dict from a completed (or in-progress) session."""
    scenario = load_scenario(session["scenario_id"])

    total_score = session["total_score"]
    max_possible = session["max_possible_score"]
    percentage = round((total_score / max_possible) * 100, 1) if max_possible else 0.0
    grade = _grade(percentage)

    decisions = []
    strengths = []
    improvements = []
    for record in session["decisions"]:
        decisions.append(
            {
                "stage_id": record["stage_id"],
                "stage_title": record["stage_title"],
                "option_chosen": record["option_text"],
                "score_delta": record["score_delta"],
                "feedback": record["feedback"],
                "best_practice": record["best_practice"],
            }
        )
        if record["best_practice"]:
            strengths.append(record["stage_title"])
        else:
            improvements.append(record["stage_title"])

    return {
        "session_id": session["session_id"],
        "scenario_id": session["scenario_id"],
        "scenario_title": scenario["title"],
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "total_score": total_score,
        "max_possible_score": max_possible,
        "percentage": percentage,
        "grade": grade,
        "decisions": decisions,
        "strengths": strengths,
        "improvements": improvements,
        "mitre_techniques_encountered": scenario.get("mitre_techniques", []),
        "recommendation": _RECOMMENDATIONS[grade],
    }
