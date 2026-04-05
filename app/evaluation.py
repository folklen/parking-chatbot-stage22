from time import perf_counter
from typing import Iterable, Sequence


class EvaluationService:
    def recall_at_k(self, relevant_items: Sequence[str], retrieved_items: Sequence[str], k: int) -> float:
        relevant_set = set(relevant_items)
        retrieved_set = set(retrieved_items[:k])
        if not relevant_set:
            return 0.0
        return len(relevant_set.intersection(retrieved_set)) / len(relevant_set)

    def precision_at_k(self, relevant_items: Sequence[str], retrieved_items: Sequence[str], k: int) -> float:
        top_k = retrieved_items[:k]
        if not top_k:
            return 0.0
        return len(set(relevant_items).intersection(top_k)) / len(top_k)

    def measure_latency(self, func, *args, **kwargs) -> tuple[float, object]:
        start = perf_counter()
        result = func(*args, **kwargs)
        return perf_counter() - start, result
