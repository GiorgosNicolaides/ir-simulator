"""Scenario loading and validation."""

import json
from pathlib import Path

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"

_REQUIRED_SCENARIO_FIELDS = ("id", "title", "stages")
_REQUIRED_STAGE_FIELDS = ("id", "title", "description", "options")
_REQUIRED_OPTION_FIELDS = ("id", "text", "score", "feedback", "next_stage")


class ScenarioValidationError(ValueError):
    """Raised when a scenario file is missing required fields."""


def _validate(scenario: dict, scenario_id: str) -> None:
    for field in _REQUIRED_SCENARIO_FIELDS:
        if field not in scenario:
            raise ScenarioValidationError(
                f"Scenario '{scenario_id}' missing required field '{field}'"
            )

    if not isinstance(scenario["stages"], list) or not scenario["stages"]:
        raise ScenarioValidationError(
            f"Scenario '{scenario_id}' must have a non-empty 'stages' list"
        )

    for stage in scenario["stages"]:
        for field in _REQUIRED_STAGE_FIELDS:
            if field not in stage:
                raise ScenarioValidationError(
                    f"Stage in '{scenario_id}' missing required field '{field}'"
                )
        if not isinstance(stage["options"], list) or not stage["options"]:
            raise ScenarioValidationError(
                f"Stage '{stage['id']}' in '{scenario_id}' must have a non-empty 'options' list"
            )
        for option in stage["options"]:
            for field in _REQUIRED_OPTION_FIELDS:
                if field not in option:
                    raise ScenarioValidationError(
                        f"Option in stage '{stage['id']}' of '{scenario_id}' "
                        f"missing required field '{field}'"
                    )


def load_scenario(scenario_id: str) -> dict:
    """Load and validate scenarios/{scenario_id}.json, returning the scenario dict."""
    path = SCENARIOS_DIR / f"{scenario_id}.json"
    if not path.is_file():
        raise FileNotFoundError(f"Scenario '{scenario_id}' not found at {path}")

    with path.open(encoding="utf-8") as fh:
        scenario = json.load(fh)

    _validate(scenario, scenario_id)
    return scenario


def list_scenarios() -> list[dict]:
    """Return summary metadata for every scenario JSON file in scenarios/."""
    summaries = []
    for path in sorted(SCENARIOS_DIR.glob("*.json")):
        try:
            scenario = load_scenario(path.stem)
        except (ScenarioValidationError, json.JSONDecodeError):
            continue
        summaries.append(
            {
                "id": scenario["id"],
                "title": scenario["title"],
                "description": scenario.get("description", ""),
                "stage_count": len(scenario["stages"]),
                "mitre_techniques": scenario.get("mitre_techniques", []),
            }
        )
    return summaries
