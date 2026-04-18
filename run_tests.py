"""
Run all DCN tests in sequence.
Usage: python run_tests.py
"""
import sys
import os
import traceback

sys.path.insert(0, os.path.dirname(__file__))

PASS = 0
FAIL = 0


def run_suite(name: str, module_path: str):
    global PASS, FAIL
    print(f"\n{'=' * 60}")
    print(f"  SUITE: {name}")
    print("=" * 60)
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(name, module_path)
        mod  = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        # Run all test_ functions
        test_fns = [v for k, v in vars(mod).items() if k.startswith("test_") and callable(v)]
        for fn in test_fns:
            try:
                fn()
                PASS += 1
            except Exception as exc:
                print(f"  ❌ {fn.__name__} FAILED: {exc}")
                traceback.print_exc()
                FAIL += 1
    except Exception as exc:
        print(f"  ❌ Suite import failed: {exc}")
        traceback.print_exc()
        FAIL += 1


BASE = os.path.dirname(__file__)

run_suite("Memory",  os.path.join(BASE, "tests", "test_memory.py"))
run_suite("Brain",   os.path.join(BASE, "tests", "test_brain.py"))
run_suite("Network", os.path.join(BASE, "tests", "test_network.py"))

print(f"\n{'=' * 60}")
print(f"  RESULTS:  ✅ {PASS} passed   ❌ {FAIL} failed")
print("=" * 60)
sys.exit(0 if FAIL == 0 else 1)
