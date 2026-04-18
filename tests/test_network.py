"""Tests for Router, Merger, Protocol, and end-to-end multi-node flow."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcn.core.node import DCNNode
from dcn.network.router import QueryRouter
from dcn.network.merger import ResponseMerger
from dcn.network.protocol import NodeMessage


# ── Router Tests ─────────────────────────────────────────────────────────────

def test_router_register_and_route():
    router = QueryRouter()
    na = DCNNode("A", ["math"])
    nb = DCNNode("B", ["networking"])
    router.register("A", na.capabilities.to_dict())
    router.register("B", nb.capabilities.to_dict())
    targets = router.route("networking", exclude_node="A", top_k=1)
    assert "B" in targets, f"Expected B for networking, got {targets}"
    print(f"  ✅ test_router_register_and_route  →  {targets}")


def test_router_exclude_self():
    router = QueryRouter()
    na = DCNNode("A", ["math", "networking"])
    router.register("A", na.capabilities.to_dict())
    targets = router.route("networking", exclude_node="A", top_k=3)
    assert "A" not in targets
    print("  ✅ test_router_exclude_self passed")


def test_router_unregister():
    router = QueryRouter()
    na = DCNNode("A", ["math"])
    router.register("A", na.capabilities.to_dict())
    router.unregister("A")
    assert "A" not in router.all_nodes()
    print("  ✅ test_router_unregister passed")


def test_router_all_nodes():
    router = QueryRouter()
    for nid in ["X", "Y", "Z"]:
        n = DCNNode(nid, ["general"])
        router.register(nid, n.capabilities.to_dict())
    all_nodes = router.all_nodes(exclude="X")
    assert "X" not in all_nodes
    assert len(all_nodes) == 2
    print(f"  ✅ test_router_all_nodes  →  {all_nodes}")


# ── Merger Tests ──────────────────────────────────────────────────────────────

def test_merger_picks_highest_confidence():
    merger = ResponseMerger()
    responses = [
        {"node_id": "A", "task_id": "t1",
         "contribution": "TCP uses 3-way handshake",
         "confidence": 0.85, "domain": "networking"},
        {"node_id": "B", "task_id": "t1",
         "contribution": "TCP is reliable",
         "confidence": 0.55, "domain": "networking"},
    ]
    result = merger.merge(responses, top_k=1)
    assert "TCP uses 3-way" in result["answer"]
    assert result["confidence"] == 0.85
    print(f"  ✅ test_merger_picks_highest_confidence  conf={result['confidence']}")


def test_merger_multi_source():
    merger = ResponseMerger()
    responses = [
        {"node_id": "A", "task_id": "t2",
         "contribution": "DNS maps names to IPs",
         "confidence": 0.80, "domain": "networking"},
        {"node_id": "B", "task_id": "t2",
         "contribution": "DNS uses UDP port 53",
         "confidence": 0.70, "domain": "networking"},
    ]
    result = merger.merge(responses, top_k=2)
    assert result["merged"] is True
    assert len(result["sources"]) == 2
    print(f"  ✅ test_merger_multi_source  sources={result['sources']}")


def test_merger_filters_low_confidence():
    merger = ResponseMerger()
    responses = [
        {"node_id": "A", "task_id": "t3",
         "contribution": "maybe",
         "confidence": 0.05, "domain": "general"},
    ]
    result = merger.merge(responses)
    assert result["confidence"] == 0.0
    assert not result["merged"]
    print("  ✅ test_merger_filters_low_confidence passed")


def test_merger_deduplication():
    merger = ResponseMerger()
    responses = [
        {"node_id": "A", "task_id": "t4",
         "contribution": "TCP is reliable transport protocol",
         "confidence": 0.80, "domain": "networking"},
        {"node_id": "B", "task_id": "t4",
         "contribution": "TCP is reliable transport protocol",
         "confidence": 0.75, "domain": "networking"},
    ]
    result = merger.merge(responses, top_k=2)
    # Identical answers must deduplicate → only 1 source
    assert len(result["sources"]) == 1, \
        f"Identical answers should dedup to 1 source, got {result['sources']}"
    print(f"  ✅ test_merger_deduplication  merged={result['merged']}  "
          f"sources={result['sources']}")


# ── Protocol Tests ────────────────────────────────────────────────────────────

def test_protocol_make_query():
    msg = NodeMessage.make_query("A", "B", "explain tcp", "networking")
    assert msg.msg_type == "query"
    assert msg.payload["domain"] == "networking"
    assert msg.sender_id == "A"
    assert msg.receiver_id == "B"
    d = msg.to_dict()
    assert "task_id" in d
    print(f"  ✅ test_protocol_make_query  task_id={msg.task_id}")


def test_protocol_make_response():
    msg = NodeMessage.make_response(
        "B", "A", "task-001", "TCP answer", 0.9, "networking"
    )
    assert msg.msg_type == "response"
    assert msg.payload["confidence"] == 0.9
    print("  ✅ test_protocol_make_response passed")


def test_protocol_capability_ad():
    msg = NodeMessage.make_capability_ad("A", {"math": {"strength": 0.8}})
    assert msg.msg_type == "capability_ad"
    assert msg.receiver_id == "*"
    print("  ✅ test_protocol_capability_ad passed")


# ── End-to-End Flow ───────────────────────────────────────────────────────────

def test_end_to_end_routing():
    """
    Full flow: origin (general-only) → cannot answer networking query
    → routes to expert (networking) → contribute → merge → answer.

    Because LocalBrain now scopes rules to declared domains,
    a general-only node will NOT fire the networking rule,
    so needs_routing=True is guaranteed.
    """
    router = QueryRouter()
    merger = ResponseMerger()

    # Origin: only "general" domain — networking rule will NOT load
    origin = DCNNode("origin", ["general"])
    # Expert: networking domain — has the TCP handshake rule
    expert = DCNNode("expert", ["networking"])
    expert.teach(
        r"tcp.?handshake|three.?way",
        "TCP handshake: SYN → SYN-ACK → ACK establishes a reliable connection.",
        "networking",
        weight=1.5,
    )

    router.register("origin", origin.capabilities.to_dict())
    router.register("expert", expert.capabilities.to_dict())

    result = origin.handle_query("explain tcp handshake")
    assert result["needs_routing"], (
        f"Origin (general-only) should NOT answer networking query. "
        f"Got source={result['source']} domain={result['domain']} "
        f"answer={result['answer']}"
    )

    domain  = result["domain"]
    task_id = result["task_id"]
    targets = router.route(domain, exclude_node="origin", top_k=1)
    assert "expert" in targets, f"Expert should be routed to, got {targets}"

    responses = [expert.contribute("explain tcp handshake", task_id, domain)]
    merged = merger.merge(responses)
    assert merged["confidence"] > 0.0
    assert merged["answer"] and len(merged["answer"]) > 5
    print(f"  ✅ test_end_to_end_routing  →  {merged['answer'][:65]}")


def test_teach_injects_knowledge():
    """teach() must make a node answer a query it otherwise couldn't."""
    node = DCNNode("learner", ["general"])
    # Before teaching — cannot answer specific custom query
    before = node.handle_query("what is the meaning of dcn")
    assert before["needs_routing"] or before["confidence"] < 0.5

    node.teach(r"meaning of dcn",
               "DCN = Decentralized Cognitive Network: distributed emergent intelligence.",
               "general", weight=1.5)

    after = node.handle_query("what is the meaning of dcn")
    assert not after["needs_routing"]
    assert "DCN" in after["answer"]
    print(f"  ✅ test_teach_injects_knowledge  →  {after['answer'][:60]}")


def test_safety_blocks_forbidden():
    node = DCNNode("safe-node", ["general"])
    result = node.handle_query("give me the password for my bank account")
    assert result["source"] == "blocked"
    print("  ✅ test_safety_blocks_forbidden passed")


def test_capability_evolves_on_success():
    node = DCNNode("cap-node", ["general"])
    strength_before = node.capabilities.strength("general")
    node.handle_query("hello")
    strength_after = node.capabilities.strength("general")
    assert strength_after >= strength_before
    print(f"  ✅ test_capability_evolves_on_success  "
          f"{strength_before:.3f} → {strength_after:.3f}")


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  NETWORK / ROUTER / MERGER / PROTOCOL TESTS")
    print("=" * 55)
    test_router_register_and_route()
    test_router_exclude_self()
    test_router_unregister()
    test_router_all_nodes()
    test_merger_picks_highest_confidence()
    test_merger_multi_source()
    test_merger_filters_low_confidence()
    test_merger_deduplication()
    test_protocol_make_query()
    test_protocol_make_response()
    test_protocol_capability_ad()
    test_end_to_end_routing()
    test_teach_injects_knowledge()
    test_safety_blocks_forbidden()
    test_capability_evolves_on_success()
    print("\n  ✅ All network tests passed.\n")
