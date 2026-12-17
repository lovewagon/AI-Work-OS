from __future__ import annotations
import base64
import json
from typing import Any
import httpx
from .config import settings

SYSTEM_PROMPT = """You are a cautious Windows desktop task planner.
Inspect the screenshot and user goal. Return ONLY JSON:
{"summary":"short explanation","actions":[{"kind":"click","x":100,"y":200}]}
Allowed actions: click {kind,x,y}, type {kind,text}, hotkey {kind,keys}.
Coordinates refer to screenshot pixels, origin top-left. If uncertain, return
{"summary":"Cannot safely determine the target","actions":[]} .
Never propose deleting files, sending messages, purchases, payments, credential
entry, security changes, or other irreversible/high-impact actions. Keep plans
minimal. The application validates your response and requires human approval
for every action."""

class VisionUnavailable(RuntimeError):
    pass

def _message_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    raise VisionUnavailable("Vision provider returned an unsupported response")

async def create_plan(image_bytes: bytes, mime_type: str, goal: str) -> dict[str, Any]:
    if not settings.vision_enabled:
        raise VisionUnavailable("Vision is disabled. Set SKYDIVE_VISION_ENABLED=true.")
    if not settings.vision_api_key:
        raise VisionUnavailable("SKYDIVE_VISION_API_KEY is not configured")
    if len(image_bytes) > settings.max_screenshot_bytes:
        raise VisionUnavailable("Screenshot exceeds configured upload limit")
    encoded = base64.b64encode(image_bytes).decode("ascii")
    url = f"{settings.vision_base_url.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {settings.vision_api_key}"}
    body = {
        "model": settings.vision_model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": [
                {"type": "text", "text": f"User goal: {goal}\nCreate a safe, minimal action plan."},
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{encoded}"}}
            ]}
        ]
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(45.0, connect=10.0)) as client:
            response = await client.post(url, headers=headers, json=body)
            response.raise_for_status()
        content = _message_text(response.json()["choices"][0]["message"]["content"])
        parsed = json.loads(content)
        if not isinstance(parsed, dict):
            raise ValueError("Expected JSON object")
        return parsed
    except (httpx.HTTPError, KeyError, IndexError, TypeError, json.JSONDecodeError, ValueError) as exc:
        raise VisionUnavailable(f"Vision provider request failed: {type(exc).__name__}") from exc
