"""Decision log: one JSON line per decision. The last line for a case wins."""
import json
from pathlib import Path


def append_decision(path, record):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
