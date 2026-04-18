"""
Retrieval Engine — top-K segment-based retrieval.
Never performs full memory scans.
"""
from .memory import MemorySystem


class RetrievalEngine:
    def __init__(self, memory: MemorySystem):
        self.memory = memory

    def search(self, query: str, domain: str, k: int = 3) -> list:
        """Retrieve top-K from a single domain segment."""
        return self.memory.retrieve(query, domain, k)

    def multi_domain_search(self, query: str, domains: list, k: int = 3) -> list:
        """Search across multiple domain segments, merge and re-rank."""
        if not domains:
            return []
        per_k = max(1, k // len(domains))
        results = []
        for domain in domains:
            results.extend(self.memory.retrieve(query, domain, per_k))
        results.sort(key=lambda x: x.get("retrieval_score", 0), reverse=True)
        return results[:k]
