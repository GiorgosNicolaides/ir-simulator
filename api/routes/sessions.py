"""Simulation session lifecycle endpoints."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from api.limiter import limiter
from api.schemas import (
    CurrentStage,
    DecisionRequest,
    DecisionResult,
    IRReport,
    SessionState,
    StageOption,
)
from engine import loader, scorer
from engine import session as session_engine

router = APIRouter(prefix="/sessions", tags=["sessions"])


class CreateSessionRequest(BaseModel):
    scenario_id: str


def _build_state(sess: dict) -> SessionState:
    """Project an internal session dict into the public SessionState model."""
    current_stage = None
    if not sess["completed"]:
        scenario = loader.load_scenario(sess["scenario_id"])
        stage = scenario["stages"][sess["current_stage_index"]]
        current_stage = CurrentStage(
            id=stage["id"],
            title=stage["title"],
            description=stage["description"],
            context=stage.get("context"),
            options=[
                StageOption(id=opt["id"], text=opt["text"])
                for opt in stage["options"]
            ],
        )
    return SessionState(
        session_id=sess["session_id"],
        scenario_id=sess["scenario_id"],
        current_stage=current_stage,
        total_score=sess["total_score"],
        decisions_made=len(sess["decisions"]),
        completed=sess["completed"],
    )


@router.post("", response_model=SessionState)
@limiter.limit("20/minute")
def create_session(request: Request, body: CreateSessionRequest):
    try:
        sess = session_engine.create_session(body.scenario_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return _build_state(sess)


@router.get("/{session_id}", response_model=SessionState)
def get_session(session_id: str):
    try:
        sess = session_engine.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")
    return _build_state(sess)


@router.post("/{session_id}/decide", response_model=DecisionResult)
@limiter.limit("20/minute")
def decide(request: Request, session_id: str, body: DecisionRequest):
    try:
        sess = session_engine.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        result = session_engine.make_decision(session_id, body.decision_id)
    except ValueError as exc:
        # Invalid decision_id or an already-completed session.
        raise HTTPException(status_code=400, detail=str(exc))

    max_possible = sess["max_possible_score"]
    percentage = (
        round((result["total_score"] / max_possible) * 100, 1)
        if max_possible
        else 0.0
    )
    return DecisionResult(percentage=percentage, **result)


@router.get("/{session_id}/report", response_model=IRReport)
def get_report(session_id: str):
    try:
        sess = session_engine.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")

    if not sess["completed"]:
        raise HTTPException(
            status_code=400, detail="Session is not yet completed"
        )
    return scorer.generate_report(sess)
