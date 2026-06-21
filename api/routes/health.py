"""Health and readiness endpoint."""

from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/health")
def health(request: Request):
    scenarios = getattr(request.app.state, "scenarios", {})
    return {
        "status": "ok",
        "version": "1.0.0",
        "scenarios_loaded": len(scenarios),
    }
