import json
from datetime import datetime, timezone
from pathlib import Path

def record(event: str, details: dict, path: str = "data/audit.jsonl") -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    row = {"time": datetime.now(timezone.utc).isoformat(), "event": event, "details": details}
    with target.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
