import time
from typing import Any, Dict, Optional


class SearchPipelineProfiler:
    """
    High-precision latency profiler for the SearchEngine query processing pipeline.
    Tracks execution time across query normalization, analysis, expansion, embedding,
    candidate retrieval, ranking, and explainability.
    """

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._stage_starts: Dict[str, float] = {}
        self._durations: Dict[str, float] = {}
        self._start_total: float = time.perf_counter()
        self._end_total: Optional[float] = None

    def start_stage(self, stage_name: str) -> None:
        self._stage_starts[stage_name] = time.perf_counter()

    def stop_stage(self, stage_name: str) -> float:
        start = self._stage_starts.get(stage_name)
        if start is not None:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            self._durations[stage_name] = round(elapsed_ms, 3)
            return elapsed_ms
        return 0.0

    def stop_total(self) -> float:
        self._end_total = time.perf_counter()
        total_ms = (self._end_total - self._start_total) * 1000.0
        self._durations["total_ms"] = round(total_ms, 3)
        return total_ms

    def get_summary(self) -> Dict[str, Any]:
        if "total_ms" not in self._durations:
            self.stop_total()
        
        # Ensure core stage keys are present even if 0.0
        core_stages = [
            "normalization_ms",
            "query_analysis_ms",
            "query_expansion_ms",
            "embedding_ms",
            "retrieval_ms",
            "ranking_ms",
            "explanation_ms",
            "total_ms",
        ]
        summary = {s: self._durations.get(s, 0.0) for s in core_stages}
        # Add any custom sub-stages tracked
        for k, v in self._durations.items():
            if k not in summary:
                summary[k] = v
        return summary
