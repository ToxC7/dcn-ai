"""
DCN Node — main orchestrator per node.

Pipeline:
  1. Safety check
  2. Domain inference
  3. Hot memory lookup
  4. Local brain reasoning
  5. If insufficient → signal needs_routing=True

Network collaboration via contribute().
"""
import uuid
import time
import re

from .brain import LocalBrain
from .memory import MemorySystem
from .capability import CapabilitySystem
from .retrieval import RetrievalEngine
from ..safety.guard import SafetyGuard
from ..safety.logger import ActionLogger


DOMAIN_KEYWORDS: dict = {
    "math": ["calculate", "compute", "solve", "+", "-", "*", "/", "=",
             "integral", "derivative", "equation", "algebra"],
    "networking": ["ip", "dns", "tcp", "udp", "subnet", "routing",
                   "network", "packet", "firewall", "http", "https",
                   "bandwidth", "latency", "ping", "socket"],
    "android": ["android", "apk", "activity", "intent", "fragment",
                "gradle", "manifest", "viewmodel", "jetpack", "kotlin",
                "lifecycle", "recyclerview"],
    "programming": ["code", "function", "class", "python", "java",
                    "javascript", "typescript", "c++", "golang", "rust",
                    "bug", "error", "recursion", "algorithm", "loop"],
    "ml": ["machine learning", "neural", "deep learning", "llm",
           "gpt", "transformer", "model", "training", "dataset"],
}


def _infer_domain(query: str) -> str:
    q = query.lower()
    scores = {
        domain: sum(1 for kw in kws if kw in q)
        for domain, kws in DOMAIN_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


class DCNNode:
    CONFIDENCE_THRESHOLD = 0.30
    MEMORY_HIT_THRESHOLD = 0.55

    def __init__(self, node_id: str, domains: list):
        self.node_id = node_id
        self.domains = domains

        self.brain = LocalBrain(domains)
        self.memory = MemorySystem()
        self.capabilities = CapabilitySystem(domains)
        self.retrieval = RetrievalEngine(self.memory)
        self.guard = SafetyGuard()
        self.logger = ActionLogger(node_id)

    # ==================================================================
    #  PRIMARY QUERY HANDLER
    # ==================================================================
    def handle_query(self, query: str,
                     task_id: str = None,
                     context_scope: str = "general") -> dict:
        task_id = task_id or str(uuid.uuid4())[:8]
        self.logger.log("query_received", {"task_id": task_id, "query": query[:80]})

        # ── Safety ───────────────────────────────────────────────────
        if not self.guard.is_safe(query):
            self.logger.log("query_blocked", {"task_id": task_id})
            return self._build(task_id, "Query blocked by safety constraints.",
                               0.0, "blocked", "blocked")

        domain = _infer_domain(query)

        # ── Hot/Cold memory ──────────────────────────────────────────
        memories = self.retrieval.search(query, domain, k=3)
        if memories and memories[0].get("retrieval_score", 0) >= self.MEMORY_HIT_THRESHOLD:
            best = memories[0]
            self.capabilities.record_outcome(domain, True)
            self.logger.log("memory_hit", {
                "task_id": task_id, "score": best["retrieval_score"]
            })
            return self._build(task_id, best["answer"],
                               best["retrieval_score"], "memory", domain)

        # ── Local brain ───────────────────────────────────────────────
        result = self.brain.reason(query)
        if result["found"] and result["result"]["confidence"] >= self.CONFIDENCE_THRESHOLD:
            ans = result["result"]["answer"]
            conf = result["result"]["confidence"]
            pattern = result["result"]["rule_pattern"]
            self.memory.store(query, ans, domain, success=True)
            self.capabilities.record_outcome(domain, True)
            self.brain.feedback(pattern, success=True)
            self.logger.log("brain_hit", {"task_id": task_id, "confidence": conf})
            return self._build(task_id, ans, conf, "brain", domain)

        # ── Insufficient — route ──────────────────────────────────────
        self.logger.log("needs_routing", {"task_id": task_id, "domain": domain})
        return self._build(task_id, None, 0.0, "needs_routing", domain,
                           needs_routing=True)

    # ==================================================================
    #  NETWORK CONTRIBUTION (called by router on peer nodes)
    # ==================================================================
    def contribute(self, query: str, task_id: str, domain: str) -> dict:
        memories = self.retrieval.search(query, domain, k=2)
        brain_result = self.brain.reason(query)

        contributions = []
        if memories:
            contributions.append({
                "source": "memory",
                "answer": memories[0]["answer"],
                "confidence": memories[0].get("retrieval_score", 0.25),
            })
        if brain_result["found"]:
            contributions.append({
                "source": "brain",
                "answer": brain_result["result"]["answer"],
                "confidence": brain_result["result"]["confidence"],
            })

        if not contributions:
            return {
                "node_id": self.node_id,
                "task_id": task_id,
                "contribution": None,
                "confidence": 0.0,
                "domain": domain,
            }

        best = max(contributions, key=lambda x: x["confidence"])
        self.logger.log("contribution_sent", {
            "task_id": task_id, "confidence": best["confidence"]
        })
        return {
            "node_id": self.node_id,
            "task_id": task_id,
            "contribution": best["answer"],
            "confidence": best["confidence"],
            "domain": domain,
        }

    # ==================================================================
    #  TEACH: manually inject a rule or memory entry
    # ==================================================================
    def teach(self, pattern: str, response: str, domain: str, weight: float = 1.0):
        self.brain.add_rule(pattern, response, domain, weight)
        self.memory.store(pattern, response, domain, success=True)

    # ==================================================================
    #  MAINTENANCE
    # ==================================================================
    def maintenance(self):
        pruned_rules = self.brain.prune_rules()
        self.memory.prune()
        self.logger.log("maintenance", {"pruned_rules": pruned_rules})

    # ==================================================================
    #  STATUS
    # ==================================================================
    def status(self) -> dict:
        return {
            "node_id": self.node_id,
            "domains": self.domains,
            "capabilities": self.capabilities.to_dict(),
            "memory_stats": self.memory.stats(),
            "rule_count": len(self.brain.rules),
            "log_count": self.logger.count(),
        }

    # ==================================================================
    #  INTERNAL
    # ==================================================================
    @staticmethod
    def _build(task_id: str, answer, confidence: float,
               source: str, domain: str = "general",
               needs_routing: bool = False) -> dict:
        return {
            "task_id": task_id,
            "answer": answer,
            "confidence": round(confidence, 3),
            "source": source,
            "domain": domain,
            "needs_routing": needs_routing,
            "timestamp": round(time.time(), 4),
        }
