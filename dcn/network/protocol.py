"""
Node Communication Protocol.

Message envelope for all inter-node communication.
Rules:
  - No global model sharing
  - Only summaries + structured responses travel between nodes
  - task_id enforces strict task isolation (no context bleed)
"""
import uuid
import time
from dataclasses import dataclass, asdict, field


@dataclass
class NodeMessage:
    msg_type: str        # "query" | "response" | "heartbeat" | "capability_ad"
    sender_id: str
    receiver_id: str     # "*" = broadcast
    task_id: str
    payload: dict
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def make_query(cls, sender: str, receiver: str,
                   query: str, domain: str) -> "NodeMessage":
        return cls(
            msg_type="query",
            sender_id=sender,
            receiver_id=receiver,
            task_id=str(uuid.uuid4())[:8],
            payload={"query": query, "domain": domain},
        )

    @classmethod
    def make_response(cls, sender: str, receiver: str, task_id: str,
                      contribution: str, confidence: float,
                      domain: str) -> "NodeMessage":
        return cls(
            msg_type="response",
            sender_id=sender,
            receiver_id=receiver,
            task_id=task_id,
            payload={
                "contribution": contribution,
                "confidence": confidence,
                "domain": domain,
            },
        )

    @classmethod
    def make_capability_ad(cls, sender: str,
                           capabilities: dict) -> "NodeMessage":
        return cls(
            msg_type="capability_ad",
            sender_id=sender,
            receiver_id="*",
            task_id="N/A",
            payload={"capabilities": capabilities},
        )

    @classmethod
    def make_heartbeat(cls, sender: str, status: dict) -> "NodeMessage":
        return cls(
            msg_type="heartbeat",
            sender_id=sender,
            receiver_id="*",
            task_id="N/A",
            payload={"status": status},
        )
