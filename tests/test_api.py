"""End-to-end API tests using httpx AsyncClient against the ASGI app."""

import httpx
import pytest

from engine import session as session_engine
from main import app

PHISHING_BEST = [
    "isolate_endpoint",
    "reset_all",
    "segment_network",
    "block_and_preserve",
    "full_forensics",
]


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def _clean_store():
    session_engine.reset_store()
    yield
    session_engine.reset_store()


async def _client():
    transport = httpx.ASGITransport(app=app)
    return httpx.AsyncClient(transport=transport, base_url="http://test")


async def test_list_scenarios():
    async with await _client() as client:
        resp = await client.get("/scenarios")
    assert resp.status_code == 200
    assert len(resp.json()) >= 2


async def test_create_session_returns_id():
    async with await _client() as client:
        resp = await client.post("/sessions", json={"scenario_id": "phishing"})
    assert resp.status_code == 200
    assert resp.json()["session_id"]


async def test_decide_returns_feedback():
    async with await _client() as client:
        created = await client.post("/sessions", json={"scenario_id": "phishing"})
        session_id = created.json()["session_id"]
        resp = await client.post(
            f"/sessions/{session_id}/decide",
            json={"decision_id": "isolate_endpoint"},
        )
    assert resp.status_code == 200
    assert resp.json()["feedback"]


async def test_report_on_incomplete_session_returns_400():
    async with await _client() as client:
        created = await client.post("/sessions", json={"scenario_id": "phishing"})
        session_id = created.json()["session_id"]
        resp = await client.get(f"/sessions/{session_id}/report")
    assert resp.status_code == 400


async def test_full_scenario_report_returns_grade():
    async with await _client() as client:
        created = await client.post("/sessions", json={"scenario_id": "phishing"})
        session_id = created.json()["session_id"]
        for decision_id in PHISHING_BEST:
            await client.post(
                f"/sessions/{session_id}/decide",
                json={"decision_id": decision_id},
            )
        resp = await client.get(f"/sessions/{session_id}/report")
    assert resp.status_code == 200
    assert resp.json()["grade"] == "A"
