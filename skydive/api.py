from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .computer import Computer
from .approvals import request, consume
from .audit import record
from .config import settings
from .planner import plan_from_screenshot
from .policy import PolicyError, validate_action
from .vision import VisionUnavailable

app = FastAPI(title=settings.app_name, version="0.2.0")
pc = Computer()

class Action(BaseModel):
    kind: str
    x: int | None = Field(default=None, ge=0, le=20000)
    y: int | None = Field(default=None, ge=0, le=20000)
    text: str | None = Field(default=None, max_length=1000)
    keys: list[str] | None = None

class VisionPlanRequest(BaseModel):
    goal: str = Field(min_length=3, max_length=500)
    external_upload_consent: bool = False

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": settings.app_name,
        "vision_enabled": settings.vision_enabled,
        "approval_required": settings.approval_required
    }

@app.post("/screen")
def screen():
    try:
        path = pc.screenshot(settings.screenshot_dir)
        record("screenshot", {"path": path}, settings.audit_log)
        return {"path": path}
    except Exception:
        raise HTTPException(500, "Screenshot capture failed")

@app.post("/vision/plan")
async def vision_plan(body: VisionPlanRequest):
    if not settings.vision_enabled:
        raise HTTPException(503, "Vision is disabled in local configuration")
    if not body.external_upload_consent:
        raise HTTPException(403, "Explicit external screenshot upload consent is required")
    try:
        path = pc.screenshot(settings.screenshot_dir)
        image_bytes = Path(path).read_bytes()
        plan = await plan_from_screenshot(image_bytes, "image/png", body.goal)
        pending = []
        for action in plan["actions"]:
            token = request(action)
            pending.append({"approval_token": token, "expires_in_seconds": 120, "action": action})
            record("approval_requested", {"kind": action["kind"], "source": "vision_plan"}, settings.audit_log)
        record("vision_plan_created", {
            "action_count": len(pending),
            "screenshot_bytes": len(image_bytes)
        }, settings.audit_log)
        return {"summary": plan["summary"], "actions": pending, "note": "Review and approve each action separately."}
    except VisionUnavailable as exc:
        raise HTTPException(502, str(exc))
    except PolicyError as exc:
        record("vision_plan_rejected", {"reason": str(exc)}, settings.audit_log)
        raise HTTPException(422, "Vision output failed safety validation")
    except Exception:
        raise HTTPException(500, "Vision planning failed; see local audit log")

@app.post("/actions/request")
def request_action(action: Action):
    try:
        payload = validate_action(action.model_dump(exclude_none=True))
    except PolicyError as exc:
        raise HTTPException(400, str(exc))
    token = request(payload)
    record("approval_requested", {"kind": payload["kind"], "source": "manual"}, settings.audit_log)
    return {"approval_token": token, "expires_in_seconds": 120, "action": payload}

@app.post("/actions/approve/{token}")
def approve_action(token: str):
    try:
        action = consume(token)
        kind = action["kind"]
        if kind == "click":
            pc.click(action["x"], action["y"])
        elif kind == "type":
            pc.type_text(action["text"])
        elif kind == "hotkey":
            pc.hotkey(action["keys"])
        record("action_executed", {"kind": kind}, settings.audit_log)
        return {"status": "executed", "kind": kind}
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception:
        record("action_failed", {"kind": "unknown"}, settings.audit_log)
        raise HTTPException(500, "Action failed; see local audit log")
