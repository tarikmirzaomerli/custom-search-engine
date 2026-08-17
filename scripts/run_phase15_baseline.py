import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.benchmark import run_benchmark
from search_engine.evaluation.evaluator import EvaluationRunner
from search_engine.evaluation.report import EvaluationReportFormatter

def run_phase15_baseline():
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_15"
    reports_dir.mkdir(parents=True, exist_ok=True)

    report = run_benchmark(reports_dir=reports_dir)

    # Save baseline_results.json
    baseline_json = reports_dir / "baseline_results.json"
    EvaluationRunner.export_to_json(report, baseline_json)

    # Save baseline_report.md
    baseline_md = reports_dir / "baseline_report.md"
    md_content = EvaluationReportFormatter.generate_markdown_report(report)
    with open(baseline_md, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"[Phase 15 Baseline] Saved {baseline_json}")
    print(f"[Phase 15 Baseline] Saved {baseline_md}")

if __name__ == "__main__":
    run_phase15_baseline()
