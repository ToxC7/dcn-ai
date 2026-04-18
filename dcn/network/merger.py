"""
Response Merger — combines top-K node contributions.
Filters by minimum confidence, deduplicates near-identical answers,
then returns a single merged result with source attribution.
"""


class ResponseMerger:
    MIN_CONFIDENCE = 0.20

    def merge(self, responses: list, top_k: int = 3) -> dict:
        """
        Args:
            responses: list of dicts with keys:
                       node_id, task_id, contribution, confidence, domain
            top_k: max unique responses to include in merged answer

        Returns:
            dict: answer, confidence, sources, merged (bool), task_id
        """
        valid = [
            r for r in responses
            if r.get("contribution") and r.get("confidence", 0) >= self.MIN_CONFIDENCE
        ]

        if not valid:
            return {
                "answer": "No confident response available from the network.",
                "confidence": 0.0,
                "sources": [],
                "merged": False,
                "task_id": None,
            }

        valid.sort(key=lambda x: x["confidence"], reverse=True)
        top = valid[:top_k]

        # Deduplicate — skip near-identical leading text
        seen, unique = set(), []
        for r in top:
            key = r["contribution"].strip().lower()[:60]
            if key not in seen:
                seen.add(key)
                unique.append(r)

        primary = unique[0]

        if len(unique) == 1:
            merged_answer = primary["contribution"]
        else:
            parts = [
                f"[{r['node_id']} | conf={round(r['confidence'], 2)}]: {r['contribution']}"
                for r in unique
            ]
            merged_answer = "\n".join(parts)

        return {
            "answer": merged_answer,
            "confidence": round(primary["confidence"], 3),
            "sources": [r["node_id"] for r in unique],
            "merged": len(unique) > 1,
            "task_id": primary.get("task_id"),
        }
