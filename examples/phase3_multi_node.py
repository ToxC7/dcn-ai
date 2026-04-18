"""
PHASE 3 — Multi-Node Collaboration + Response Merging
Demonstrates: 4 nodes, targeted routing, top-K merge, source attribution.
"""
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcn.core.node import DCNNode
from dcn.network.router import QueryRouter
from dcn.network.merger import ResponseMerger

# ── Setup ────────────────────────────────────────────────────────────────────
router  = QueryRouter()
merger  = ResponseMerger()

NODE_CONFIGS = [
    ("node-alpha", ["math", "general"]),
    ("node-beta",  ["networking", "general"]),
    ("node-gamma", ["android", "programming"]),
    ("node-delta", ["programming", "math"]),
]

nodes: dict[str, DCNNode] = {}
for nid, domains in NODE_CONFIGS:
    n = DCNNode(nid, domains)
    nodes[nid] = n
    router.register(nid, n.capabilities.to_dict())

ORIGIN = "node-alpha"


# ── Query processor ───────────────────────────────────────────────────────────
def dcn_query(query: str):
    print(f"\n{'─' * 65}")
    print(f"  QUERY : {query}")

    origin = nodes[ORIGIN]
    local  = origin.handle_query(query)

    if not local["needs_routing"]:
        print(f"  → [LOCAL · {local['source'].upper()}]  {local['answer']}")
        print(f"     confidence={local['confidence']}  domain={local['domain']}")
        return

    domain   = local["domain"]
    task_id  = local["task_id"]

    target_ids = router.route(domain, exclude_node=ORIGIN, top_k=3)
    if not target_ids:
        target_ids = router.all_nodes(exclude=ORIGIN)

    print(f"  ↳ routing to {target_ids}  (domain={domain}  task={task_id})")

    responses = []
    for nid in target_ids:
        r = nodes[nid].contribute(query, task_id, domain)
        if r["contribution"]:
            preview = r["contribution"][:55]
            print(f"     [{nid}] conf={r['confidence']:.2f} → {preview}")
        responses.append(r)

    merged = merger.merge(responses, top_k=3)
    print(f"\n  → [MERGED · sources={merged['sources']}]")
    print(f"     {merged['answer']}")
    print(f"     confidence={merged['confidence']}  merged={merged['merged']}")


# ── Teach extra knowledge to specific nodes ───────────────────────────────────
nodes["node-beta"].teach(
    r"three.?way handshake|3.?way handshake",
    "TCP three-way handshake: SYN → SYN-ACK → ACK. Establishes a reliable connection.",
    "networking",
    weight=1.5,
)
nodes["node-gamma"].teach(
    r"activity lifecycle",
    "Android Activity lifecycle: onCreate→onStart→onResume→onPause→onStop→onDestroy.",
    "android",
    weight=1.5,
)
nodes["node-delta"].teach(
    r"recursion",
    "Recursion: a function that calls itself with a smaller subproblem until a base case is reached.",
    "programming",
    weight=1.5,
)


# ── Demo queries ─────────────────────────────────────────────────────────────
print("=" * 65)
print("  PHASE 3 — Multi-Node Collaboration Demo")
print("=" * 65)

QUERIES = [
    "Hello!",
    "Calculate 144 / 12",
    "How does the TCP three-way handshake work?",
    "What is the Android Activity lifecycle?",
    "Explain recursion in Python",
    "What is DNS?",
    "Write a function to reverse a list",
    "What is 99 * 11?",
]

for q in QUERIES:
    dcn_query(q)

# ── Run maintenance on all nodes ──────────────────────────────────────────────
print(f"\n\n{'=' * 65}")
print("  RUNNING MAINTENANCE ON ALL NODES")
print("=" * 65)
for nid, node in nodes.items():
    node.maintenance()
    st = node.status()
    print(f"  [{nid}]  rules={st['rule_count']}  "
          f"memory={st['memory_stats']}  logs={st['log_count']}")

# ── Network registry ──────────────────────────────────────────────────────────
print(f"\n\n{'=' * 65}")
print("  NETWORK CAPABILITY REGISTRY")
print("=" * 65)
print(json.dumps(router.registry_summary(), indent=2))

print("\n✅ Phase 3 complete.\n")
