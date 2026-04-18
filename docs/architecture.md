# DCN Architecture

## Overview

The Decentralized Cognitive Network (DCN) is a distributed intelligence system
where no single node holds full knowledge. Intelligence emerges from collaboration.

## Core Principle

```
Intelligence = local_memory + lightweight_reasoning + network_collaboration
```

---

## Node Internals

```
┌──────────────────────────────────────────────┐
│                  DCN Node                    │
│                                              │
│  ┌──────────┐   ┌────────────────────────┐  │
│  │  Brain   │   │    Memory System       │  │
│  │          │   │  ┌──────┐  ┌────────┐  │  │
│  │ Rule 1   │   │  │ Hot  │  │  Cold  │  │  │
│  │ Rule 2   │   │  │ dict │  │archive │  │  │
│  │ Rule N   │   │  └──────┘  └────────┘  │  │
│  └────┬─────┘   └───────────────┬────────┘  │
│       │                         │            │
│       └──────────┬──────────────┘            │
│                  │                           │
│          ┌───────▼────────┐                  │
│          │ Retrieval Eng. │                  │
│          │ (segment+top-K)│                  │
│          └───────┬────────┘                  │
│                  │                           │
│          ┌───────▼────────┐                  │
│          │  Capabilities  │                  │
│          │ domain:strength│                  │
│          └───────┬────────┘                  │
│                  │                           │
│          ┌───────▼────────┐                  │
│          │  Safety Guard  │                  │
│          │  Action Logger │                  │
│          └────────────────┘                  │
└──────────────────────────────────────────────┘
```

---

## Query Flow

```
Query
  │
  ├─► Safety Check ──── BLOCK if forbidden
  │
  ├─► Domain Inference (keyword scoring)
  │
  ├─► Hot Memory Search
  │     └─► score >= 0.55 ──► RETURN answer
  │
  ├─► Local Brain (rule matching)
  │     └─► confidence >= 0.30 ──► store in memory ──► RETURN answer
  │
  └─► needs_routing = True
        │
        ▼
      Router (capability registry lookup)
        │
        ▼
      Target Nodes.contribute()
        │
        ▼
      Response Merger (top-K, deduplicate, rank)
        │
        ▼
      Final Answer
```

---

## Memory Scoring Formula

```
score = 0.3 * min(frequency/10, 1.0)
      + 0.4 * (1 / (1 + age_hours))
      + 0.3 * success_rate
```

Entries with score < 0.08 are pruned to cold storage or discarded.

---

## Capability Evolution

```
on success:  strength = min(strength + 0.05, 1.0)
on failure:  strength = max(strength - 0.08, 0.0)
```

Strength drives routing decisions — higher strength = more likely to receive queries.

---

## Resource Priority Stack

```
Priority 1  ── System services   (always runs)
Priority 2  ── Foreground apps   (always runs)
Priority 3  ── Local AI          (blocked if load > 0.92)
Priority 4  ── Network tasks     (interrupted if load > 0.80)
```

Network budget hard cap: 25% of available bandwidth.

---

## Safety Constraints

Forbidden: passwords, credit cards, bank accounts, SSH keys, auth tokens,
           destructive shell commands (rm -rf, format, del /q).

All sensitive actions (file_write, network_send, exec) require explicit
`permitted=True` flag — default deny.

Full action log kept per node, capped at 1000 entries.
