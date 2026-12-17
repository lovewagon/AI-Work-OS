from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .computer import Computer
from .approvals import request, consume
from .audit import record
from .config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")
pc = Computer()

class Action(BaseModel):
    kind: str
    x: int | None = Field(default=None, ge=0, le=20000)
    y: int | None = Field(default=None, ge=0, le=20000)
    text: str | None = Field(default=None, max_length=2000)
    keys: list[str] | None = None

@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}

@app.post("/screen")
def screen():
    try:
        path = pc.screenshot(settings.screenshot_dir)
        record("screenshot", {"path": path}, settings.audit_log)
        return {"path": path}
    except Exception as exc:
        raise HTTPException(500, str(exc))

@app.post("/actions/request")
def request_action(action: Action):
    payload = action.model_dump(exclude_none=True)
    if payload["kind"] not in {"click", "type", "hotkey"}:
        raise HTTPException(400, "Unsupported action")
    if payload["kind"] == "click" and (payload.get("x") is None or payload.get("y") is None):
        raise HTTPException(400, "click requires x and y")
    if payload["kind"] == "type" and payload.get("text") is None:
        raise HTTPException(400, "type requires text")
    if payload["kind"] == "hotkey" and payload.get("keys") is None:
        raise HTTPException(400, "hotkey requires keys")
    token = request(payload)
    record("approval_requested", {"kind": payload["kind"]}, settings.audit_log)
    return {"approval_token": token, "expires_in_seconds": 120, "action": payload}

@app.post("/actions/approve/{token}")
def approve_action(token: str):
    try:
        action = consume(token)
        kind = action["kind"]
        if kind == "click": pc.click(action["x"], action["y"])
        elif kind == "type": pc.type_text(action["text"])
        elif kind == "hotkey": pc.hotkey(action["keys"])
        record("action_executed", {"kind": kind}, settings.audit_log)
        return {"status": "executed", "kind": kind}
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        record("action_failed", {"error": str(exc)}, settings.audit_log)
        raise HTTPException(500, "Action failed; see local audit log")
