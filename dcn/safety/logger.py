"""
Action Logger — transparent, append-only audit trail.
Capped at max_entries to stay lightweight.
"""
import time
import json


class ActionLogger:
    def __init__(self, node_id: str, max_entries: int = 1000):
        self.node_id = node_id
        self.max_entries = max_entries
        self._log: list = []

    def log(self, event: str, data: dict = None):
        entry = {
            "node": self.node_id,
            "event": event,
            "data": data or {},
            "ts": round(time.time(), 4),
        }
        self._log.append(entry)
        if len(self._log) > self.max_entries:
            self._log = self._log[-self.max_entries:]

    def recent(self, n: int = 20) -> list:
        return self._log[-n:]

    def dump(self) -> str:
        return json.dumps(self._log, indent=2)

    def clear(self):
        self._log = []

    def count(self, event: str = None) -> int:
        if event is None:
            return len(self._log)
        return sum(1 for e in self._log if e["event"] == event)
