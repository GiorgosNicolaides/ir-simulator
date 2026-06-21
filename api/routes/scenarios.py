"""Scenario browsing endpoints."""

from fastapi import APIRouter, HTTPException

from api.schemas import ScenarioSummary
from engine import loader

router = APIRouter(prefix="/scenarios", tags=["scenarios"])


@router.get("", response_model=list[ScenarioSummary])
def get_scenarios():
    """List all available scenarios with summary metadata."""
    return loader.list_scenarios()


@router.get("/{scenario_id}")
def get_scenario(scenario_id: str):
    """Return the full scenario including scores and feedback (study mode)."""
    try:
        return loader.load_scenario(scenario_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Scenario not found")
