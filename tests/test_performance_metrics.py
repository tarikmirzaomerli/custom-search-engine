import pytest
from search_engine.search.profiler import SearchPipelineProfiler


def test_profiler_stage_timing():
    profiler = SearchPipelineProfiler()
    profiler.start_stage("test_stage")
    profiler.stop_stage("test_stage")
    summary = profiler.get_summary()

    assert "test_stage" in summary
    assert "total_ms" in summary
    assert summary["total_ms"] >= 0.0
