# DCN API Reference

## DCNNode

```python
from dcn.core.node import DCNNode

node = DCNNode(node_id: str, domains: list[str])
```

### Methods

#### `handle_query(query, task_id=None, context_scope="general") -> dict`
Primary entry point. Returns:
```python
{
  "task_id":       str,
  "answer":        str | None,
  "confidence":    float,       # 0.0 – 1.0
  "source":        str,         # "memory" | "brain" | "needs_routing" | "blocked"
  "domain":        str,
  "needs_routing": bool,
  "timestamp":     float,
}
```

#### `contribute(query, task_id, domain) -> dict`
Called by router on peer nodes. Returns best local answer for network merge.

#### `teach(pattern, response, domain, weight=1.0)`
Inject a new rule + memory entry directly into the node.

#### `maintenance()`
Prune weak brain rules + evict low-score memory to cold storage.

#### `status() -> dict`
Returns node health: capabilities, memory stats, rule count, log count.

---

## MemorySystem

```python
from dcn.core.memory import MemorySystem
mem = MemorySystem()
```

| Method | Description |
|--------|-------------|
| `store(query, answer, domain, success=True)` | Add entry to hot memory |
| `retrieve(query, domain, k=3) -> list[dict]` | Top-K segment retrieval |
| `prune()` | Move low-score entries to cold; discard below threshold |
| `stats() -> dict` | Hot/cold counts per domain |

---

## LocalBrain

```python
from dcn.core.brain import LocalBrain
brain = LocalBrain(domains)
```

| Method | Description |
|--------|-------------|
| `reason(query) -> dict` | Apply rules, return best match + confidence |
| `add_rule(pattern, response, domain, weight)` | Add custom rule |
| `feedback(pattern, success)` | Reinforce or weaken a rule |
| `prune_rules() -> int` | Remove rules below score threshold; returns count |
| `rule_summary() -> list` | Sorted rule stats |

---

## QueryRouter

```python
from dcn.network.router import QueryRouter
router = QueryRouter()
```

| Method | Description |
|--------|-------------|
| `register(node_id, capabilities)` | Add node to registry |
| `unregister(node_id)` | Remove node |
| `route(domain, exclude_node, top_k) -> list[str]` | Get best node IDs |
| `all_nodes(exclude) -> list[str]` | All registered node IDs |
| `registry_summary() -> dict` | Human-readable registry state |

---

## ResponseMerger

```python
from dcn.network.merger import ResponseMerger
merger = ResponseMerger()
```

| Method | Description |
|--------|-------------|
| `merge(responses, top_k=3) -> dict` | Filter, deduplicate, merge answers |

**merge() returns:**
```python
{
  "answer":     str,
  "confidence": float,
  "sources":    list[str],   # contributing node IDs
  "merged":     bool,
  "task_id":    str,
}
```

---

## SafetyGuard

```python
from dcn.safety.guard import SafetyGuard
guard = SafetyGuard()
guard.is_safe(query: str) -> bool
guard.check_action(action: str, params: dict) -> tuple[bool, str]
```

---

## ResourceManager

```python
from dcn.resources.manager import ResourceManager
rm = ResourceManager()
rm.update_system_state(load=0.4, charging=True)
rm.ai_budget        # float: compute budget for AI
rm.network_budget   # float: network bandwidth budget
rm.can_run_task(priority: str) -> bool
rm.enqueue(task_id, fn, priority)
rm.run_next() -> dict
rm.status() -> dict
```

---

## NodeMessage (Protocol)

```python
from dcn.network.protocol import NodeMessage

msg = NodeMessage.make_query(sender, receiver, query, domain)
msg = NodeMessage.make_response(sender, receiver, task_id, contribution, confidence, domain)
msg = NodeMessage.make_capability_ad(sender, capabilities)
msg = NodeMessage.make_heartbeat(sender, status)
msg.to_dict()   # serialize to plain dict
```
