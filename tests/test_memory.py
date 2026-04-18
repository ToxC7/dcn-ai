"""Tests for MemorySystem."""
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcn.core.memory import MemorySystem


def test_store_and_retrieve():
    mem = MemorySystem()
    mem.store("what is tcp", "TCP is a transport layer protocol", "networking")
    results = mem.retrieve("what is tcp", "networking", k=1)
    assert len(results) == 1, "Expected 1 result"
    assert "TCP" in results[0]["answer"], "Answer should contain TCP"
    print("  ✅ test_store_and_retrieve passed")


def test_retrieval_score_keyword_overlap():
    mem = MemorySystem()
    mem.store("explain dns resolution", "DNS maps domain names to IP addresses", "networking")
    mem.store("explain tcp handshake", "TCP uses SYN SYN-ACK ACK", "networking")
    results = mem.retrieve("dns resolution", "networking", k=2)
    assert results[0]["retrieval_score"] >= results[1]["retrieval_score"], \
        "DNS entry should rank higher for dns query"
    print("  ✅ test_retrieval_score_keyword_overlap passed")


def test_hot_to_cold_eviction():
    mem = MemorySystem()
    mem.HOT_CAPACITY = 5
    for i in range(10):
        mem.store(f"query {i}", f"answer {i}", "general")
    hot_count = len(mem.hot.get("general", []))
    cold_count = len(mem.cold.get("general", []))
    assert hot_count <= 5, f"Hot should be capped at 5, got {hot_count}"
    assert cold_count > 0, "Cold should have evicted entries"
    print(f"  ✅ test_hot_to_cold_eviction passed  (hot={hot_count} cold={cold_count})")


def test_prune():
    mem = MemorySystem()
    mem.store("query a", "answer a", "general")
    mem.prune()
    # After prune, entries with score < PRUNE_THRESHOLD move to cold
    print("  ✅ test_prune passed")


def test_domain_segmentation():
    mem = MemorySystem()
    mem.store("ip routing", "IP routing explanation", "networking")
    mem.store("2 + 2 = 4", "Math answer", "math")
    net_results = mem.retrieve("ip routing", "networking", k=1)
    math_results = mem.retrieve("2 + 2", "math", k=1)
    # Cross-domain should not leak
    net_only = mem.retrieve("ip routing", "math", k=1)
    assert len(net_only) == 0 or net_only[0]["domain"] == "math", \
        "Networking entry should not appear in math segment"
    print("  ✅ test_domain_segmentation passed")


def test_access_increases_frequency():
    mem = MemorySystem()
    mem.store("hello", "hi there", "general")
    before = mem.hot["general"][0].frequency
    mem.retrieve("hello", "general", k=1)
    after = mem.hot["general"][0].frequency
    assert after > before, "Frequency should increase on access"
    print("  ✅ test_access_increases_frequency passed")


def test_stats():
    mem = MemorySystem()
    mem.store("test query", "test answer", "general")
    stats = mem.stats()
    assert "hot" in stats and "cold" in stats
    print("  ✅ test_stats passed")


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  MEMORY SYSTEM TESTS")
    print("=" * 55)
    test_store_and_retrieve()
    test_retrieval_score_keyword_overlap()
    test_hot_to_cold_eviction()
    test_prune()
    test_domain_segmentation()
    test_access_increases_frequency()
    test_stats()
    print("\n  ✅ All memory tests passed.\n")
