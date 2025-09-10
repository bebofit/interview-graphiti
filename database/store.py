import json
from pathlib import Path
from typing import Dict, Optional


DATABASE_PATH = Path("database.json")
EPISODES_DIR = Path("episodes")


def ensure_dirs() -> None:
    EPISODES_DIR.mkdir(parents=True, exist_ok=True)


def load_db() -> Dict[str, Dict[str, object]]:
    if DATABASE_PATH.exists():
        with DATABASE_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_db(db: Dict[str, Dict[str, object]]) -> None:
    with DATABASE_PATH.open("w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)


def is_child_ingested(db: Dict[str, Dict[str, object]], child_page_id: str) -> bool:
    entry = db.get(child_page_id)
    return bool(entry and entry.get("ingested"))


def mark_child_ingested(db: Dict[str, Dict[str, object]], child_page_id: str, title: str) -> None:
    db[child_page_id] = {"title": title, "ingested": True}
    save_db(db)
