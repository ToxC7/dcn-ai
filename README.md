# Decentralized Cognitive Network (DCN)

> **Original concept and implementation by [YOUR NAME]**
> If you use or build on this project, attribution is required. See [LICENSE](LICENSE).

---

## 🧠 What is DCN?

DCN is a distributed AI architecture where **intelligence is not centralized** — it emerges from a network of lightweight, collaborating nodes. Each node holds partial knowledge, and collectively they answer queries, improve via memory, and route tasks intelligently — all without model training.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                   DCN Network                           │
│                                                         │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐         │
│   │  Node A  │◄──►│  Node B  │◄──►│  Node C  │   ...   │
│   │ (math)   │    │ (network)│    │ (android)│         │
│   └────┬─────┘    └────┬─────┘    └────┬─────┘         │
│        │               │               │                │
│   [Brain]         [Brain]         [Brain]               │
│   [Memory]        [Memory]        [Memory]              │
│   [Caps]          [Caps]          [Caps]                │
└─────────────────────────────────────────────────────────┘
          ▲
     Query Input
          │
     [Router] ──► picks best nodes by capability
          │
     [Merger] ──► combines top-K responses
          │
     Final Answer
```

---

## 📁 Project Structure

```
dcn/
├── dcn/
│   ├── core/
│   │   ├── node.py          # DCN Node — main orchestrator
│   │   ├── brain.py         # Local Brain — rule-based reasoning
│   │   ├── memory.py        # Memory System — hot/cold + scoring
│   │   ├── capability.py    # Capability System — domain strengths
│   │   └── retrieval.py     # Retrieval Engine — top-K memory search
│   ├── network/
│   │   ├── router.py        # Query Router — picks relevant nodes
│   │   ├── protocol.py      # Node Communication Protocol
│   │   └── merger.py        # Response Merger — combines answers
│   ├── safety/
│   │   ├── guard.py         # Safety Guard — permission checks
│   │   └── logger.py        # Action Logger — transparency logs
│   ├── resources/
│   │   └── manager.py       # Resource Manager — CPU/net throttling
│   └── utils/
│       └── scoring.py       # Scoring Utilities
├── examples/
│   ├── phase1_single_node.py
│   ├── phase2_two_nodes.py
│   └── phase3_multi_node.py
├── tests/
│   ├── test_memory.py
│   ├── test_brain.py
│   └── test_network.py
├── docs/
│   ├── architecture.md
│   ├── phases.md
│   └── api.md
├── requirements.txt
├── setup.py
└── README.md
```

---

## 🚀 Quick Start

### Install
```bash
git clone https://github.com/YOUR_USERNAME/dcn.git
cd dcn
pip install -r requirements.txt
pip install -e .
```

### Phase 1 — Single Node
```bash
python examples/phase1_single_node.py
```

### Phase 2 — Two Node Communication
```bash
python examples/phase2_two_nodes.py
```

### Phase 3 — Multi-Node Collaboration
```bash
python examples/phase3_multi_node.py
```

---

## 🧩 Core Concepts

### Node
Each node is a self-contained intelligence unit with:
- **Local Brain** — rule-based reasoning, no heavy ML
- **Memory** — hot (fast) + cold (archived) with scoring
- **Capabilities** — domain declarations with evolving strength scores

### Query Flow
1. Query arrives → generate `task_id` + `context_scope`
2. Check local memory (hot → cold)
3. If insufficient → route to capable nodes
4. Each node returns `{contribution, confidence, task_id}`
5. Merger filters by confidence → top-K merge → final answer

### Learning (No Training)
- Memory accumulates + scores evolve
- Strong rules reinforced, weak rules pruned
- Frequency + recency + success scoring

### Safety
- No access to passwords, banking, private files
- All actions pass permission checks
- Full action logging

---

## 📊 Resource Policy

| Priority | Component        |
|----------|------------------|
| 1st      | System services  |
| 2nd      | Foreground apps  |
| 3rd      | Local AI         |
| 4th      | Network tasks    |

- Network usage capped at 25%
- Dynamic throttling: reduces during high load, expands during idle/charging
- All tasks are small, interruptible, and resumable

---

## 🔐 License & Attribution

This project is licensed under **CC BY 4.0**.

**If you use this code, concept, or architecture**, you must:
1. Credit the original author in your README/docs
2. Link back to this repository
3. Indicate any changes made

See [LICENSE](LICENSE) for full terms.

---

## 🤝 Contributing

PRs welcome. Please maintain:
- Lightweight footprint (no heavy ML dependencies)
- Task isolation (no context bleed between tasks)
- Attribution in any derived work
