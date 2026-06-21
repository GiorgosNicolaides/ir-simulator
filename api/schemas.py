"""Pydantic request/response models for the API layer."""

from typing import Optional

from pydantic import BaseModel


class ScenarioSummary(BaseModel):
    id: str
    title: str
    description: str
    stage_count: int
    mitre_techniques: list[str]


class StageOption(BaseModel):
    """An option as presented to the player — scores/feedback are hidden."""

    id: str
    text: str


class CurrentStage(BaseModel):
    id: str
    title: str
    description: str
    context: Optional[str] = None
    options: list[StageOption]


class SessionState(BaseModel):
    session_id: str
    scenario_id: str
    current_stage: Optional[CurrentStage]
    total_score: int
    decisions_made: int
    completed: bool


class DecisionRequest(BaseModel):
    decision_id: str


class DecisionResult(BaseModel):
    feedback: str
    score_delta: int
    total_score: int
    next_stage_id: Optional[str]
    completed: bool
    percentage: float


class ReportDecision(BaseModel):
    stage_id: str
    stage_title: str
    option_chosen: str
    score_delta: int
    feedback: str
    best_practice: bool


class IRReport(BaseModel):
    session_id: str
    scenario_id: str
    scenario_title: str
    completed_at: str
    total_score: int
    max_possible_score: int
    percentage: float
    grade: str
    decisions: list[ReportDecision]
    strengths: list[str]
    improvements: list[str]
    mitre_techniques_encountered: list[str]
    recommendation: str
