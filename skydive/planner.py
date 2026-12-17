from .policy import validate_plan
from .vision import create_plan

async def plan_from_screenshot(image_bytes: bytes, mime_type: str, goal: str) -> dict:
    raw = await create_plan(image_bytes, mime_type, goal)
    return validate_plan(raw)
