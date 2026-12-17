from __future__ import annotations
from typing import Any

ALLOWED_HOTKEYS = {"ctrl", "alt", "shift", "tab", "enter", "esc", "a", "c", "v", "x", "z", "s", "l"}
MAX_ACTIONS_PER_PLAN = 5
MAX_TEXT_LENGTH = 1000

class PolicyError(ValueError):
    pass

def validate_action(action: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(action, dict):
        raise PolicyError("Each action must be an object")
    kind = action.get("kind")
    if kind == "click":
        x, y = action.get("x"), action.get("y")
        if not isinstance(x, int) or isinstance(x, bool) or not isinstance(y, int) or isinstance(y, bool):
            raise PolicyError("click requires integer x and y")
        if not (0 <= x <= 20000 and 0 <= y <= 20000):
            raise PolicyError("click coordinates are outside the permitted range")
        return {"kind": "click", "x": x, "y": y}
    if kind == "type":
        value = action.get("text")
        if not isinstance(value, str) or not value or len(value) > MAX_TEXT_LENGTH:
            raise PolicyError("type requires non-empty text of at most 1000 characters")
        return {"kind": "type", "text": value}
    if kind == "hotkey":
        keys = action.get("keys")
        if not isinstance(keys, list) or not 1 <= len(keys) <= 4:
            raise PolicyError("hotkey requires 1 to 4 keys")
        normalized = [str(key).lower() for key in keys]
        if any(key not in ALLOWED_HOTKEYS for key in normalized):
            raise PolicyError("Hotkey contains a key outside the permitted set")
        return {"kind": "hotkey", "keys": normalized}
    raise PolicyError("Unsupported action kind")

def validate_plan(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise PolicyError("Planner response must be an object")
    actions = payload.get("actions")
    if not isinstance(actions, list) or not 1 <= len(actions) <= MAX_ACTIONS_PER_PLAN:
        raise PolicyError(f"Plan must contain 1 to {MAX_ACTIONS_PER_PLAN} actions")
    summary = payload.get("summary", "")
    if not isinstance(summary, str) or len(summary) > 500:
        raise PolicyError("Plan summary must be text of at most 500 characters")
    return {"summary": summary, "actions": [validate_action(item) for item in actions]}
