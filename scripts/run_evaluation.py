from pathlib import Path
import sys

# Ensure src/ is in sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.evaluation.benchmark import run_benchmark

if __name__ == "__main__":
    run_benchmark()
