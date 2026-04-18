"""
Capability System — domain declarations with evolving strength scores.
Scores rise on success, fall on failure. No model weights — just stats.
"""
from dataclasses import dataclass


@dataclass
class DomainCapability:
    domain: str
    strength: float = 0.5
    total_queries: int = 0
    successful_queries: int = 0

    def record(self, success: bool):
        self.total_queries += 1
        if success:
            self.successful_queries += 1
            self.strength = min(self.strength + 0.05, 1.0)
        else:
            self.strength = max(self.strength - 0.08, 0.0)

    @property
    def success_rate(self) -> float:
        if self.total_queries == 0:
            return 0.0
        return round(self.successful_queries / self.total_queries, 3)


class CapabilitySystem:
    def __init__(self, domains: list):
        self.capabilities: dict[str, DomainCapability] = {
            d: DomainCapability(domain=d) for d in domains
        }

    def declare(self, domain: str, initial_strength: float = 0.5):
        if domain not in self.capabilities:
            self.capabilities[domain] = DomainCapability(domain, initial_strength)

    def strength(self, domain: str) -> float:
        cap = self.capabilities.get(domain)
        return cap.strength if cap else 0.0

    def record_outcome(self, domain: str, success: bool):
        if domain in self.capabilities:
            self.capabilities[domain].record(success)
        else:
            self.declare(domain)
            self.capabilities[domain].record(success)

    def best_domains(self, k: int = 3) -> list:
        ranked = sorted(self.capabilities.values(), key=lambda c: c.strength, reverse=True)
        return [c.domain for c in ranked[:k]]

    def to_dict(self) -> dict:
        return {
            d: {
                "strength": round(c.strength, 3),
                "queries": c.total_queries,
                "success_rate": c.success_rate,
            }
            for d, c in self.capabilities.items()
        }
