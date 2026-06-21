"""Tests for engine.loader."""

import pytest

from engine import loader


def test_load_scenario_has_required_fields():
    scenario = loader.load_scenario("phishing")
    assert scenario["id"] == "phishing"
    assert len(scenario["stages"]) == 5


def test_load_missing_scenario_raises():
    with pytest.raises(FileNotFoundError):
        loader.load_scenario("does_not_exist")


def test_list_scenarios_returns_summaries():
    summaries = loader.list_scenarios()
    ids = {s["id"] for s in summaries}
    assert {"phishing", "ransomware"}.issubset(ids)
    for summary in summaries:
        assert set(summary) == {
            "id",
            "title",
            "description",
            "stage_count",
            "mitre_techniques",
        }
