"""Tests for LocalBrain."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dcn.core.brain import LocalBrain, Rule


def test_hello_match():
    brain = LocalBrain(["general"])
    result = brain.reason("hello there")
    assert result["found"], "Should match hello rule"
    assert result["result"]["domain"] == "general"
    print(f"  ✅ test_hello_match  →  {result['result']['answer']}")


def test_math_eval():
    brain = LocalBrain(["math"])
    result = brain.reason("what is 12 + 7")
    assert result["found"], f"Should match math rule, got: {result}"
    assert "19" in result["result"]["answer"], \
        f"Should evaluate 12+7=19, got: {result['result']['answer']}"
    print(f"  ✅ test_math_eval  →  {result['result']['answer']}")


def test_math_eval_multiply():
    brain = LocalBrain(["math"])
    result = brain.reason("calculate 144 / 12")
    assert result["found"]
    assert "12" in result["result"]["answer"]
    print(f"  ✅ test_math_eval_multiply  →  {result['result']['answer']}")


def test_networking_match():
    brain = LocalBrain(["networking"])
    result = brain.reason("explain TCP and UDP protocols")
    assert result["found"]
    print(f"  ✅ test_networking_match  →  {result['result']['answer'][:50]}")


def test_no_match():
    brain = LocalBrain(["general"])
    result = brain.reason("xyzzy gibberish foobar")
    assert not result["found"], "Random noise should not match"
    print("  ✅ test_no_match passed")


def test_domain_scoping():
    """A general-only node must NOT fire networking or math rules."""
    brain = LocalBrain(["general"])
    result = brain.reason("explain TCP and UDP protocols")
    if result["found"]:
        assert result["result"]["domain"] == "general", \
            f"general-only node fired rule from domain: {result['result']['domain']}"
    print("  ✅ test_domain_scoping passed")


def test_reinforce():
    brain = LocalBrain(["general"])
    rule = brain.rules[0]
    w_before = rule.weight
    h_before = rule.hits
    brain.feedback(rule.pattern, success=True)
    assert rule.weight >= w_before
    assert rule.hits == h_before + 1
    print(f"  ✅ test_reinforce  weight {w_before:.2f} → {rule.weight:.2f}")


def test_weaken():
    brain = LocalBrain(["general"])
    rule = brain.rules[0]
    w_before = rule.weight
    brain.feedback(rule.pattern, success=False)
    assert rule.weight <= w_before
    print(f"  ✅ test_weaken  weight {w_before:.2f} → {rule.weight:.2f}")


def test_add_custom_rule():
    brain = LocalBrain(["general"])
    brain.add_rule(r"dcn rocks", "Yes it does!", "general", weight=1.5)
    result = brain.reason("dcn rocks hard")
    assert result["found"]
    assert "Yes it does" in result["result"]["answer"]
    print("  ✅ test_add_custom_rule passed")


def test_prune_removes_weak_rules():
    brain = LocalBrain(["general"])
    brain.add_rule(r"temporary", "temp response", "general", weight=0.0)
    count_before = len(brain.rules)
    pruned = brain.prune_rules()
    count_after = len(brain.rules)
    assert count_after < count_before, "Pruning should remove zero-weight rules"
    print(f"  ✅ test_prune_removes_weak_rules  pruned={pruned}  "
          f"({count_before} → {count_after})")


def test_rule_score_formula():
    rule = Rule(r"test", "response", "general", weight=1.0)
    assert rule.score == 1.0, "Fresh rule score should equal weight"
    rule.reinforce()
    rule.weaken()
    s = rule.score
    assert 0.0 <= s <= 2.0, f"Score out of bounds: {s}"
    print(f"  ✅ test_rule_score_formula  score={s:.3f}")


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  LOCAL BRAIN TESTS")
    print("=" * 55)
    test_hello_match()
    test_math_eval()
    test_math_eval_multiply()
    test_networking_match()
    test_no_match()
    test_domain_scoping()
    test_reinforce()
    test_weaken()
    test_add_custom_rule()
    test_prune_removes_weak_rules()
    test_rule_score_formula()
    print("\n  ✅ All brain tests passed.\n")
