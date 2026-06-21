"""Incident Response Runbook Simulator — FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from api.limiter import limiter
from api.routes import health, scenarios, sessions
from engine import loader

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Preload every scenario so the engine validates them at startup.
    app.state.scenarios = {
        summary["id"]: loader.load_scenario(summary["id"])
        for summary in loader.list_scenarios()
    }
    print(f"Loaded {len(app.state.scenarios)} scenario(s): "
          f"{', '.join(app.state.scenarios)}")
    yield
    app.state.scenarios.clear()


app = FastAPI(
    title="Incident Response Runbook Simulator",
    version="1.0.0",
    description="A decision-based simulator for practicing IR runbooks, "
                "mapped to the MITRE ATT&CK framework.",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(scenarios.router)
app.include_router(sessions.router)
