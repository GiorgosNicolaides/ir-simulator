"""Tests for engine.scorer."""

from engine import scorer
from engine import session as session_engine


def _completed_phishing_session(decisions):
    session_engine.reset_store()
    sess = session_engine.create_session("phishing")
    for decision_id in decisions:
        session_engine.make_decision(sess["session_id"], decision_id)
    return sess


def test_perfect_run_grades_a():
    sess = _completed_phishing_session(
        [
            "isolate_endpoint",
            "reset_all",
            "segment_network",
            "block_and_preserve",
            "full_forensics",
        ]
    )
    report = scorer.generate_report(sess)
    assert report["grade"] == "A"


def test_percentage_calculated_correctly():
    # 10 + 7 + 3 + (-2) + 2 = 20 out of 50 -> 40.0%
    sess = _completed_phishing_session(
        [
            "isolate_endpoint",
            "check_logs_then_reset",
            "block_ips",
            "block_only",
            "patch_and_resume",
        ]
    )
    report = scorer.generate_report(sess)
    assert report["total_score"] == 20
    assert report["percentage"] == 40.0
    assert report["grade"] == "F"


def test_strengths_contains_best_practice_stage():
    sess = _completed_phishing_session(
        [
            "isolate_endpoint",  # best practice at initial_alert
            "check_logs_then_reset",
            "block_ips",
            "block_only",
            "patch_and_resume",
        ]
    )
    report = scorer.generate_report(sess)
    assert "Initial Alert" in report["strengths"]
    assert "Credential Check" in report["improvements"]
