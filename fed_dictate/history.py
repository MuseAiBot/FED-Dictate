from __future__ import annotations

import json
from datetime import datetime, timezone

from .config import app_data_dir


def save_transcript(text: str, seconds: float, model: str) -> None:
    if not text:
        return
    entry = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "seconds": round(seconds, 2),
        "model": model,
        "text": text,
    }
    path = app_data_dir() / "history.jsonl"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
