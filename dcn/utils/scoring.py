import time

def compute_score(frequency: int, recency: float, success_rate: float,
                  w_freq=0.3, w_rec=0.4, w_suc=0.3) -> float:
    age = time.time() - recency
    recency_score = 1.0 / (1.0 + age / 3600)
    return (w_freq * min(frequency / 10, 1.0)
            + w_rec * recency_score
            + w_suc * success_rate)


def prune_entries(entries: list, threshold=0.1) -> list:
    return [e for e in entries if e.score >= threshold]


def top_k_dicts(entries: list, k: int) -> list:
    return sorted(entries, key=lambda x: x.get("score", 0), reverse=True)[:k]
