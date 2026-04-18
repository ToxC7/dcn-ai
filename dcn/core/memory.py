"""
Memory System — Hot/Cold storage with per-domain segmentation,
frequency+recency+success scoring, and automatic pruning.
No full scans ever — always segment-first.
"""
import time
import uuid
from collections import defaultdict
from ..utils.scoring import compute_score, prune_entries, top_k_dicts


class MemoryEntry:
    def __init__(self, query: str, answer: str, domain: str, success: bool = True):
        self.id = str(uuid.uuid4())[:8]
        self.query = query
        self.answer = answer
        self.domain = domain
        self.frequency = 1
        self.last_accessed = time.time()
        self.created_at = time.time()
        self.success_rate = 1.0 if success else 0.0
        self.score = 0.0
        self._update_score()

    def _update_score(self):
        self.score = compute_score(self.frequency, self.last_accessed, self.success_rate)

    def access(self, success: bool = True):
        self.frequency += 1
        self.last_accessed = time.time()
        self.success_rate = 0.8 * self.success_rate + 0.2 * (1.0 if success else 0.0)
        self._update_score()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "query": self.query,
            "answer": self.answer,
            "domain": self.domain,
            "frequency": self.frequency,
            "last_accessed": self.last_accessed,
            "success_rate": round(self.success_rate, 3),
            "score": round(self.score, 4),
        }


class MemorySystem:
    """
    hot  — fast dict, recent/high-score entries (capped at HOT_CAPACITY)
    cold — archived lower-score entries       (capped at COLD_CAPACITY)
    Both keyed by domain segment — no cross-domain full scans.
    """

    HOT_CAPACITY = 100
    COLD_CAPACITY = 500
    PRUNE_THRESHOLD = 0.08

    def __init__(self):
        self.hot: dict[str, list[MemoryEntry]] = defaultdict(list)
        self.cold: dict[str, list[MemoryEntry]] = defaultdict(list)

    # ------------------------------------------------------------------ store
    def store(self, query: str, answer: str, domain: str, success: bool = True):
        entry = MemoryEntry(query, answer, domain, success)
        self.hot[domain].append(entry)
        self._maybe_evict(domain)

    # ---------------------------------------------------------------- retrieve
    def retrieve(self, query: str, domain: str, k: int = 3) -> list[dict]:
        """Top-K retrieval — hot first, then cold if needed. No cross-domain scan."""
        candidates: list[MemoryEntry] = list(self.hot.get(domain, []))
        if len(candidates) < k:
            candidates += list(self.cold.get(domain, []))

        query_words = set(query.lower().split())
        scored: list[tuple[float, MemoryEntry]] = []
        for entry in candidates:
            entry_words = set(entry.query.lower().split())
            overlap = len(query_words & entry_words) / max(len(query_words), 1)
            combined = entry.score * 0.6 + overlap * 0.4
            scored.append((combined, entry))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, entry in scored[:k]:
            entry.access()
            d = entry.to_dict()
            d["retrieval_score"] = round(score, 4)
            results.append(d)
        return results

    # ------------------------------------------------------------------ prune
    def prune(self):
        for domain in list(self.hot.keys()):
            surviving = prune_entries(self.hot[domain], self.PRUNE_THRESHOLD)
            evicted = [e for e in self.hot[domain] if e not in surviving]
            self.hot[domain] = surviving
            self.cold[domain].extend(evicted)
            if len(self.cold[domain]) > self.COLD_CAPACITY:
                self.cold[domain].sort(key=lambda e: e.score, reverse=True)
                self.cold[domain] = self.cold[domain][:self.COLD_CAPACITY]

    # --------------------------------------------------------------- eviction
    def _maybe_evict(self, domain: str):
        if len(self.hot[domain]) > self.HOT_CAPACITY:
            self.hot[domain].sort(key=lambda e: e.score)
            evict_count = len(self.hot[domain]) - self.HOT_CAPACITY
            to_evict = self.hot[domain][:evict_count]
            self.hot[domain] = self.hot[domain][evict_count:]
            self.cold[domain].extend(to_evict)

    # ------------------------------------------------------------------ stats
    def stats(self) -> dict:
        return {
            "hot": {d: len(v) for d, v in self.hot.items()},
            "cold": {d: len(v) for d, v in self.cold.items()},
        }
