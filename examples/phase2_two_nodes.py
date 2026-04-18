"""
PHASE 2 — Two Node Communication
Demonstrates: query routing between 2 nodes based on domain capability.
node-alpha handles math/general.
node-beta  handles networking/android.
"""
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcn.core.node import DCNNode
from dcn.network.router import QueryRouter
from dcn.network.merger import ResponseMerger

# ── Setup ────────────────────────────────────────────────────────────────────
router = QueryRouter()
merger = ResponseMerger()

node_a = DCNNode("node-alpha", ["math", "general"])
node_b = DCNNode("node-beta", ["networking", "android"])

router.register("node-alpha", node_a.capabilities.to_dict())
router.register("node-beta", node_b.capabilities.to_dict())

nodes = {
    "node-alpha": node_a,
    "node-beta": node_b,
}

ORIGIN = "node-alpha"


# ── Query processor ───────────────────────────────────────────────────────────
def process_query(query: str):
    print(f"\n  Q : {query}")

    local_result = nodes[ORIGIN].handle_query(query)

    if not local_result["needs_routing"]:
        print(f"  → [LOCAL · {local_result['source'].upper()}]  {local_result['answer']}")
        print(f"     confidence={local_result['confidence']}  domain={local_result['domain']}")
        return

    # Route to capable peer
    domain = local_result["domain"]
    task_id = local_result["task_id"]
    target_ids = router.route(domain, exclude_node=ORIGIN, top_k=2)
    if not target_ids:
        target_ids = router.all_nodes(exclude=ORIGIN)

    print(f"     ↳ routing to {target_ids}  (domain={domain})")

    responses = []
    for nid in target_ids:
        r = nodes[nid].contribute(query, task_id, domain)
        responses.append(r)

    merged = merger.merge(responses, top_k=2)
    print(f"  → [NETWORK · sources={merged['sources']}]  {merged['answer']}")
    print(f"     confidence={merged['confidence']}  merged={merged['merged']}")


# ── Demo ──────────────────────────────────────────────────────────────────────
print("=" * 65)
print("  PHASE 2 — Two Node Communication Demo")
print("=" * 65)

for q in [
    "Hello!",
    "What is 5 * 9?",
    "Explain DNS resolution",
    "How does an Android Intent work?",
    "What is 200 / 4?",
    "What is TCP?",
]:
    process_query(q)

# ── Registry ──────────────────────────────────────────────────────────────────
print("\n\n" + "=" * 65)
print("  NETWORK REGISTRY")
print("=" * 65)
print(json.dumps(router.registry_summary(), indent=2))

print("\n✅ Phase 2 complete.\n")
