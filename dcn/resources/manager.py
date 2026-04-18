"""
Resource Manager — priority-based throttling.

Priority order (enforced):
  1. system       — OS / system services
  2. foreground   — active apps (gaming, UI)
  3. local_ai     — DCN node reasoning
  4. network_tasks — inter-node communication

Network usage hard-capped at 25%.
Tasks are small, interruptible, and resumable.
"""
import time


class ResourceManager:
    NETWORK_CAP = 0.25
    PRIORITIES = {
        "system": 0,
        "foreground": 1,
        "local_ai": 2,
        "network_tasks": 3,
    }

    def __init__(self):
        self._system_load: float = 0.0   # 0.0 – 1.0
        self._is_charging: bool = False
        self._tasks: list = []

    # --------------------------------------------------------- state update
    def update_system_state(self, load: float, charging: bool):
        self._system_load = max(0.0, min(1.0, load))
        self._is_charging = charging

    # ----------------------------------------------------------- budgets
    @property
    def ai_budget(self) -> float:
        """Fraction of compute available to local AI."""
        base = 0.35 if self._is_charging else 0.15
        return round(max(0.0, base * (1.0 - self._system_load)), 3)

    @property
    def network_budget(self) -> float:
        """Network usage fraction allowed right now."""
        if self._system_load > 0.85:
            return 0.03
        return round(self.NETWORK_CAP * (1.0 - self._system_load * 0.5), 3)

    # ----------------------------------------------------------- can run?
    def can_run_task(self, priority: str) -> bool:
        p = self.PRIORITIES.get(priority, 99)
        if p >= 2 and self._system_load > 0.92:
            return False
        return True

    # --------------------------------------------------------- task queue
    def enqueue(self, task_id: str, fn, priority: str = "local_ai"):
        self._tasks.append({
            "task_id": task_id,
            "fn": fn,
            "priority": priority,
            "state": "pending",
            "queued_at": time.time(),
        })
        self._tasks.sort(key=lambda t: self.PRIORITIES.get(t["priority"], 99))

    def run_next(self) -> dict:
        for task in self._tasks:
            if task["state"] != "pending":
                continue
            if self.can_run_task(task["priority"]):
                task["state"] = "running"
                try:
                    task["fn"]()
                    task["state"] = "done"
                except Exception as exc:
                    task["state"] = "error"
                    task["error"] = str(exc)
                return task
        return {}

    def interrupt_low_priority(self):
        """Mark network_tasks as interrupted when load is high."""
        if self._system_load > 0.8:
            for task in self._tasks:
                if task["priority"] == "network_tasks" and task["state"] == "pending":
                    task["state"] = "interrupted"

    def resume_interrupted(self):
        if self._system_load < 0.5:
            for task in self._tasks:
                if task["state"] == "interrupted":
                    task["state"] = "pending"

    # ---------------------------------------------------------------- info
    def status(self) -> dict:
        states = {}
        for t in self._tasks:
            states[t["state"]] = states.get(t["state"], 0) + 1
        return {
            "system_load": round(self._system_load, 3),
            "charging": self._is_charging,
            "ai_budget": self.ai_budget,
            "network_budget": self.network_budget,
            "task_counts": states,
        }
