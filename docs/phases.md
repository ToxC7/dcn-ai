# DCN Build Phases

## Phase 1 — Single Node

**Goal:** Local intelligence without any network.

Components active:
- LocalBrain (rule matching + math eval)
- MemorySystem (hot/cold + scoring)
- RetrievalEngine (segment + top-K)
- CapabilitySystem (domain tracking)
- SafetyGuard + ActionLogger

**Run:**
```bash
python examples/phase1_single_node.py
```

**What to observe:**
- First query hits brain → stores in memory
- Second identical query hits memory (higher score path)
- Confidence values printed per query
- Node status shows memory growth

---

## Phase 2 — Two Node Communication

**Goal:** Route unresolved queries from origin node to a capable peer.

New components:
- QueryRouter (capability registry, targeted routing)
- ResponseMerger (confidence filter + dedup)
- NodeMessage protocol envelope

**Run:**
```bash
python examples/phase2_two_nodes.py
```

**What to observe:**
- Math queries resolved locally by node-alpha
- Networking/Android queries routed to node-beta
- Merger combines responses with source attribution
- No context bleed between tasks (task_id isolation)

---

## Phase 3 — Multi-Node Collaboration

**Goal:** 4+ nodes, best-match routing, top-K merge, knowledge injection via teach().

New additions:
- 4 nodes with overlapping domain coverage
- `teach()` method injects expert rules + memory entries
- Top-3 contributions merged with deduplication
- Maintenance cycle prunes weak rules + cold memory

**Run:**
```bash
python examples/phase3_multi_node.py
```

**What to observe:**
- Router picks best 3 nodes per domain
- Merger deduplicates near-identical answers
- Taught knowledge surfaces at high confidence
- Network registry shows evolving capability strengths

---

## Future Phases (Roadmap)

| Phase | Feature                          |
|-------|----------------------------------|
| 4     | Persistent memory (SQLite/JSON)  |
| 5     | Real TCP socket inter-node comms |
| 6     | Node discovery + heartbeats      |
| 7     | Embedding-based retrieval        |
| 8     | Android service wrapper          |
| 9     | REST API gateway                 |
| 10    | Web dashboard (node health/logs) |
