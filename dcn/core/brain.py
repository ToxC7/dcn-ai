"""
Local Brain — rule-based reasoning engine.
No ML. No parameters. No training.
Rules are (pattern, response, domain, weight) tuples.
Weights evolve: reinforced on success, weakened on failure.
Weak rules are pruned automatically.

FIX: reason() only fires rules whose domain is in self.domains.
     This ensures domain-scoped nodes don't bleed into unrelated domains.
FIX: _math_eval regex anchored to require digit on both sides of operator.
"""
import re
from dataclasses import dataclass


@dataclass
class Rule:
    pattern: str
    response: object   # str or callable(query)->str
    domain: str
    weight: float = 1.0
    hits: int = 0
    misses: int = 0

    def matches(self, query: str) -> bool:
        return bool(re.search(self.pattern, query, re.IGNORECASE))

    def get_response(self, query: str) -> str:
        if callable(self.response):
            return self.response(query)
        return self.response

    def reinforce(self):
        self.weight = min(self.weight + 0.1, 2.0)
        self.hits += 1

    def weaken(self):
        self.weight = max(self.weight - 0.15, 0.0)
        self.misses += 1

    @property
    def score(self) -> float:
        total = self.hits + self.misses
        if total == 0:
            return self.weight
        return self.weight * (self.hits / total)


def _math_eval(query: str) -> str:
    """
    Extract and evaluate a numeric arithmetic expression from the query.
    Requires at least one digit on each side of an operator to avoid
    matching stray whitespace or punctuation.
    """
    try:
        # Must have: digit(s), optional space/ops, an operator, digit(s) on right
        expr_match = re.search(
            r'\d[\d\s\+\-\*\/\.\(\)]*[\+\-\*\/][\d\s\+\-\*\/\.\(\)]*\d',
            query
        )
        if expr_match:
            raw = expr_match.group().strip()
            result = eval(raw, {"__builtins__": {}}, {})  # noqa: S307
            return f"Result: {result}"
    except Exception:
        pass
    return "Could not evaluate expression safely."


class LocalBrain:
    PRUNE_THRESHOLD = 0.05

    def __init__(self, domains: list):
        self.domains = domains
        self.rules: list[Rule] = []
        self._load_defaults()

    def _load_defaults(self):
        defaults = [
            Rule(r"\bhi\b|\bhello\b|\bhey\b",
                 "Hello! I am a DCN node. How can I help?", "general"),
            Rule(r"what (are|is) you|who are you",
                 "I am a DCN node — a partial intelligence unit in a decentralized cognitive network.",
                 "general"),
            Rule(r"\bping\b", "pong", "general"),
            Rule(r"help|what can you do",
                 "I can answer queries locally, route to peer nodes, and improve via memory.",
                 "general"),
            Rule(r"ip.?address|subnet|dns|routing|tcp|udp|http|network|packet|firewall",
                 "Networking query detected. I handle network-layer concepts including IP, DNS, TCP/UDP, routing.",
                 "networking"),
            Rule(r"android|apk|activity|fragment|intent|gradle|manifest|viewmodel|jetpack",
                 "Android development query detected. I cover Activity lifecycle, Intents, Fragments, Gradle.",
                 "android"),
            Rule(r'\d[\d\s\+\-\*\/\.]*[\+\-\*\/][\d\s\+\-\*\/\.]*\d',
                 _math_eval, "math"),
            Rule(r"python|javascript|typescript|java\b|c\+\+|golang|rust|code|function|class|algorithm|recursion",
                 "Programming query detected. I cover multiple languages and CS concepts.",
                 "programming"),
            Rule(r"machine.?learning|neural|deep.?learning|llm|gpt|transformer",
                 "ML/AI query detected. I cover concepts, architectures, and use-cases.",
                 "ml"),
        ]
        # Only load rules relevant to this node's declared domains (always include "general")
        allowed = set(self.domains) | {"general"}
        self.rules.extend([r for r in defaults if r.domain in allowed])

    def reason(self, query: str) -> dict:
        """
        Apply rules by weight-score order.
        Only considers rules within this node's declared domains + general.
        """
        allowed = set(self.domains) | {"general"}
        candidates = []
        for rule in sorted(self.rules, key=lambda r: r.score, reverse=True):
            if rule.domain not in allowed:
                continue
            if rule.matches(query):
                candidates.append({
                    "answer": rule.get_response(query),
                    "confidence": round(min(rule.score, 1.0), 3),
                    "domain": rule.domain,
                    "rule_pattern": rule.pattern,
                })
                if len(candidates) >= 3:
                    break

        if candidates:
            return {"found": True, "result": candidates[0], "alternatives": candidates[1:]}
        return {"found": False, "result": None, "alternatives": []}

    def add_rule(self, pattern: str, response, domain: str, weight: float = 1.0):
        self.rules.append(Rule(pattern, response, domain, weight))
        # Also extend allowed set so added rules can fire
        if domain not in self.domains:
            self.domains.append(domain)

    def feedback(self, pattern: str, success: bool):
        for rule in self.rules:
            if rule.pattern == pattern:
                rule.reinforce() if success else rule.weaken()
                break

    def prune_rules(self):
        before = len(self.rules)
        self.rules = [r for r in self.rules if r.score > self.PRUNE_THRESHOLD]
        return before - len(self.rules)

    def rule_summary(self) -> list:
        return [
            {"pattern": r.pattern, "domain": r.domain,
             "score": round(r.score, 3), "hits": r.hits, "misses": r.misses}
            for r in sorted(self.rules, key=lambda r: r.score, reverse=True)
        ]
