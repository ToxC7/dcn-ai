"""
Query Router — selects relevant nodes by domain capability score.
Targeted routing only — no flooding/broadcasting.
"""


class QueryRouter:
    def __init__(self):
        self._registry: dict = {}   # node_id -> capability_dict

    def register(self, node_id: str, capabilities: dict):
        self._registry[node_id] = capabilities

    def unregister(self, node_id: str):
        self._registry.pop(node_id, None)

    def route(self, domain: str, exclude_node: str = None, top_k: int = 3) -> list:
        """
        Return top-K node IDs best suited for this domain.
        Nodes with zero strength for the domain are skipped.
        """
        candidates = []
        for node_id, caps in self._registry.items():
            if node_id == exclude_node:
                continue
            domain_info = caps.get(domain, {})
            strength = domain_info.get("strength", 0.0) if isinstance(domain_info, dict) else 0.0
            if strength > 0:
                candidates.append((node_id, strength))

        # Fall back to general domain if no domain-specific match
        if not candidates:
            for node_id, caps in self._registry.items():
                if node_id == exclude_node:
                    continue
                general = caps.get("general", {})
                strength = general.get("strength", 0.0) if isinstance(general, dict) else 0.0
                candidates.append((node_id, strength))

        candidates.sort(key=lambda x: x[1], reverse=True)
        return [nid for nid, _ in candidates[:top_k]]

    def all_nodes(self, exclude: str = None) -> list:
        return [nid for nid in self._registry if nid != exclude]

    def registry_summary(self) -> dict:
        return {
            nid: {d: round(info.get("strength", 0), 3) if isinstance(info, dict) else 0
                  for d, info in caps.items()}
            for nid, caps in self._registry.items()
        }
