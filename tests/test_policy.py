import pytest
from skydive.policy import PolicyError, validate_action, validate_plan

def test_valid_click():
    assert validate_action({"kind": "click", "x": 12, "y": 34}) == {"kind": "click", "x": 12, "y": 34}

def test_rejects_unknown_action():
    with pytest.raises(PolicyError):
        validate_action({"kind": "delete", "path": "C:/important.txt"})

def test_rejects_out_of_range_coordinates():
    with pytest.raises(PolicyError):
        validate_action({"kind": "click", "x": 999999, "y": 2})

def test_rejects_unapproved_hotkey():
    with pytest.raises(PolicyError):
        validate_action({"kind": "hotkey", "keys": ["win", "r"]})

def test_plan_has_bounded_action_count():
    with pytest.raises(PolicyError):
        validate_plan({"summary": "too many", "actions": [{"kind": "click", "x": 1, "y": 1} for _ in range(6)]})

def test_valid_plan_normalizes_actions():
    result = validate_plan({"summary": "Open tab", "actions": [{"kind": "hotkey", "keys": ["CTRL", "L"]}]})
    assert result["actions"][0]["keys"] == ["ctrl", "l"]
