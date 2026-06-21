"""In-memory simulation session store and decision engine."""

import uuid
from datetime import datetime, timezone

from engine.loader import load_scenario

# Session store keyed by session_id (UUID string).
_SESSIONS: dict[str, dict] = {}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _best_score(stage: dict) -> int:
    return max(option["score"] for option in stage["options"])


def _max_possible_score(scenario: dict) -> int:
    """Sum of the best available option score at each stage."""
    return sum(_best_score(stage) for stage in scenario["stages"])


def create_session(scenario_id: str) -> dict:
    """Create a new session for the given scenario after validating it exists."""
    scenario = load_scenario(scenario_id)  # raises FileNotFoundError if missing

    session_id = str(uuid.uuid4())
    session = {
        "session_id": session_id,
        "scenario_id": scenario_id,
        "current_stage_index": 0,
        "decisions": [],
        "total_score": 0,
        "max_possible_score": _max_possible_score(scenario),
        "started_at": _now(),
        "completed": False,
    }
    _SESSIONS[session_id] = session
    return session


def get_session(session_id: str) -> dict:
    """Return the session for session_id or raise KeyError."""
    return _SESSIONS[session_id]


def make_decision(session_id: str, decision_id: str) -> dict:
    """Apply a decision to the current stage and advance the session."""
    session = get_session(session_id)

    if session["completed"]:
        raise ValueError("Session is already completed")

    scenario = load_scenario(session["scenario_id"])
    stages = scenario["stages"]
    stage = stages[session["current_stage_index"]]

    option = next(
        (opt for opt in stage["options"] if opt["id"] == decision_id), None
    )
    if option is None:
        raise ValueError(
            f"Invalid decision '{decision_id}' for stage '{stage['id']}'"
        )

    score_delta = option["score"]
    best_practice = score_delta == _best_score(stage)
    session["total_score"] += score_delta

    session["decisions"].append(
        {
            "stage_id": stage["id"],
            "stage_title": stage["title"],
            "option_id": option["id"],
            "option_text": option["text"],
            "score_delta": score_delta,
            "feedback": option["feedback"],
            "best_practice": best_practice,
        }
    )

    session["current_stage_index"] += 1
    if session["current_stage_index"] >= len(stages):
        session["completed"] = True
        next_stage_id = None
    else:
        next_stage_id = stages[session["current_stage_index"]]["id"]

    return {
        "feedback": option["feedback"],
        "score_delta": score_delta,
        "total_score": session["total_score"],
        "next_stage_id": next_stage_id,
        "completed": session["completed"],
    }


def reset_store() -> None:
    """Clear all sessions (primarily for tests)."""
    _SESSIONS.clear()
