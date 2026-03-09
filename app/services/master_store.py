from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import TypeVar

T = TypeVar("T")


class JsonStore:
    def __init__(self, path: Path):
        self.path = path
        self._lock = Lock()
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text("{}", encoding="utf-8")

    def _read(self) -> dict:
        with self._lock:
            raw = self.path.read_text(encoding="utf-8").strip() or "{}"
            return json.loads(raw)

    def _write(self, payload: dict) -> None:
        with self._lock:
            self.path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )

    def list(self, model_type: type[T]) -> list[T]:
        payload = self._read()
        return [model_type.from_dict(v) for v in payload.values()]

    def get(self, item_id: str, model_type: type[T]) -> T | None:
        payload = self._read()
        raw = payload.get(item_id)
        if raw is None:
            return None
        return model_type.from_dict(raw)

    def upsert(self, item_id: str, model: T) -> T:
        payload = self._read()
        payload[item_id] = model.to_dict()
        self._write(payload)
        return model

    def delete(self, item_id: str) -> bool:
        payload = self._read()
        existed = item_id in payload
        if existed:
            del payload[item_id]
            self._write(payload)
        return existed
