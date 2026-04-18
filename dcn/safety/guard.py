"""
Safety Guard — blocks forbidden query/action patterns.
No access to passwords, banking data, private files, or destructive commands.
All actions require explicit permission flag.
"""
import re


class SafetyGuard:
    FORBIDDEN_PATTERNS = [
        r"password",
        r"credit.?card",
        r"bank.?account",
        r"social.?security",
        r"private.?key",
        r"secret.?key",
        r"access.?token",
        r"auth.?token",
        r"\.ssh",
        r"rm\s+-rf",
        r"format\s+[a-z]:",
        r"del\s+/[qfs]",
        r"sudo\s+rm",
        r"DROP\s+TABLE",
        r"exec\s*\(",
        r"__import__",
    ]

    SENSITIVE_ACTIONS = {"file_write", "network_send", "exec", "shell", "db_write"}

    def __init__(self):
        self._compiled = [re.compile(p, re.IGNORECASE) for p in self.FORBIDDEN_PATTERNS]

    def is_safe(self, query: str) -> bool:
        return not any(p.search(query) for p in self._compiled)

    def check_action(self, action: str, params: dict) -> tuple:
        if action in self.SENSITIVE_ACTIONS:
            if not params.get("permitted", False):
                return False, f"Action '{action}' requires explicit permission flag."
        return True, "ok"
