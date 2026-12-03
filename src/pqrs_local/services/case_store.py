"""Almacén volátil para demostraciones sintéticas locales."""

from threading import RLock
from uuid import UUID


class VolatileCaseStore:
    def __init__(self) -> None:
        self._records: dict[UUID, dict] = {}
        self._lock = RLock()

    def add(self, record: dict) -> None:
        with self._lock:
            self._records[record["radicado_id"]] = record

    def get(self, radicado_id: UUID) -> dict | None:
        with self._lock:
            record = self._records.get(radicado_id)
            return dict(record) if record is not None else None

    def list(self) -> list[dict]:
        with self._lock:
            return [dict(record) for record in self._records.values()]


case_store = VolatileCaseStore()
