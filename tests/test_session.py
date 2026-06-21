"""Tests for engine.session."""

import pytest

from engine import session as session_engine


def setup_function():
    session_engine.reset_store()


def test_create_session():
    sess = session_engine.create_session("phishing")
    assert sess["scenario_id"] == "phishing"
    assert sess["current_stage_index"] == 0
    assert sess["completed"] is False
    # Best option at every phishing stage is +10 across 5 stages.
    assert sess["max_possible_score"] == 50


def test_valid_decision_applies_score():
    sess = session_engine.create_session("phishing")
    result = session_engine.make_decision(sess["session_id"], "isolate_endpoint")
    assert result["score_delta"] == 10
    assert result["total_score"] == 10
    assert result["next_stage_id"] == "credential_check"


def test_invalid_decision_raises_value_error():
    sess = session_engine.create_session("phishing")
    with pytest.raises(ValueError):
        session_engine.make_decision(sess["session_id"], "not_a_real_option")


def test_session_completes_after_all_stages():
    sess = session_engine.create_session("phishing")
    session_id = sess["session_id"]
    decisions = [
        "isolate_endpoint",
        "reset_all",
        "segment_network",
        "block_and_preserve",
        "full_forensics",
    ]
    result = None
    for decision_id in decisions:
        result = session_engine.make_decision(session_id, decision_id)
    assert result["completed"] is True
    assert result["next_stage_id"] is None
    assert session_engine.get_session(session_id)["total_score"] == 50
