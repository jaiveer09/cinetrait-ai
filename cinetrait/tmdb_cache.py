"""Local cache of TMDB display records. The file is not a trait source."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from cinetrait.tmdb import DisplayRecord, is_fresh

CACHE_NAME = "tmdb-display.json"


def default_cache_path() -> Path:
    return Path.cwd() / ".cache" / CACHE_NAME


def load_cache(path: Path) -> dict[str, DisplayRecord]:
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}
    films = payload.get("films") if isinstance(payload, dict) else None
    if not isinstance(films, dict):
        return {}
    records: dict[str, DisplayRecord] = {}
    for film_id, raw in films.items():
        if not isinstance(film_id, str) or not isinstance(raw, dict):
            continue
        record = DisplayRecord.from_json(raw)
        if record is not None and "overview" not in raw:
            records[film_id] = record
        elif record is not None:
            records[film_id] = record
    return records


def save_cache(path: Path, records: dict[str, DisplayRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "films": {film_id: record.to_json() for film_id, record in sorted(records.items())}
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def fresh_record(record: DisplayRecord | None, now: datetime) -> DisplayRecord | None:
    if record is None or not is_fresh(record.fetched_at, now):
        return None
    return record
