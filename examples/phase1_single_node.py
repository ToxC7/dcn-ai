"""
PHASE 1 — Single Node
Demonstrates: local brain reasoning + memory storage + retrieval.
No network. No routing.
"""
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcn.core.node import DCNNode

# ── Setup ────────────────────────────────────────────────────────────────────
node = DCNNode("node-alpha", ["math", "networking", "general", "programming"])

# ── Queries ──────────────────────────────────────────────────────────────────
queries = [
    "Hello there!",
    "What is 12 + 7?",
    "Tell me about TCP and UDP",
    "What are you?",
    "Can you help me?",
    "12 + 7",            # repeat — should hit memory this time
    "hello",             # repeat — memory hit
    "What is 100 * 3?",
    "Explain DNS resolution",
]

print("=" * 65)
print("  PHASE 1 — Single Node Demo")
print("=" * 65)

for q in queries:
    result = node.handle_query(q)
    tag = result["source"].upper()
    ans = result["answer"] or "(no answer — would route)"
    print(f"\n  Q : {q}")
    print(f"  → [{tag}] {ans}")
    print(f"     confidence={result['confidence']}  domain={result['domain']}")

# ── Maintenance cycle ─────────────────────────────────────────────────────────
node.maintenance()

# ── Node status ───────────────────────────────────────────────────────────────
print("\n\n" + "=" * 65)
print("  NODE STATUS")
print("=" * 65)
print(json.dumps(node.status(), indent=2))

# ── Rule summary ─────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("  BRAIN RULES (sorted by score)")
print("=" * 65)
for rule in node.brain.rule_summary():
    print(f"  [{rule['domain']:12}] score={rule['score']:.3f}  hits={rule['hits']}  "
          f"  pattern={rule['pattern'][:45]}")

print("\n✅ Phase 1 complete.\n")
