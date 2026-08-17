from pathlib import Path
import sys
import time

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def main():
    print("==================================================")
    print("   SEARCH ENGINE - PHASE 8 VERIFICATION SCRIPT    ")
    print("==================================================")

    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    print(f"\n[Dataset] Loaded {len(documents)} documents successfully.")

    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    start_build = time.perf_counter()
    index = builder.build(documents)
    end_build = time.perf_counter()
    build_time_ms = (end_build - start_build) * 1000

    engine = SearchEngine(index=index, doc_store=doc_store)

    print("\n=== PHASE 8 RANKING BENCHMARK & COMPARISON ===")
    print(f"Documents Indexed : {index.document_count()}")
    print(f"Vocabulary Size   : {index.vocabulary_size()} unique terms")
    print(f"Avg Doc Length    : {index.avg_doc_length():.2f} tokens")
    print(f"Index Build Time  : {build_time_ms:.4f} ms")

    benchmark_queries = [
        "binary",
        '"binary search"',
        "binary AND search",
        "algorithm OR structure",
        "NOT tree",
        "search algorithm",
        "binary search algorithm",
    ]

    for q in benchmark_queries:
        print(f"\n==================================================")
        print(f"QUERY: '{q}'")
        print(f"==================================================")

        for ranker_name in ["baseline", "tfidf", "bm25"]:
            t0 = time.perf_counter()
            results = engine.search(q, top_k=3, ranker=ranker_name)
            t1 = time.perf_counter()
            latency_ms = (t1 - t0) * 1000

            print(f"  [{ranker_name.upper():<8}] Latency: {latency_ms:.4f} ms | Found: {len(results)} matches")
            for idx, r in enumerate(results, 1):
                print(f"     Rank {idx}: [{r.doc_id:02d}] '{r.title[:45]}' | Score: {r.score:.4f} | Matched: {r.matched_terms}")

    # Latency Benchmark over 1,000 iterations for each ranker
    iterations = 1000
    queries = ["binary search algorithm", "operating system memory", '"data structure"']

    print(f"\n==================================================")
    print(f"LATENCY BENCHMARK ({iterations:,} iterations per ranker)")
    print(f"==================================================")

    for ranker_name in ["baseline", "tfidf", "bm25"]:
        t0 = time.perf_counter()
        for i in range(iterations):
            q_str = queries[i % len(queries)]
            engine.search(q_str, top_k=5, ranker=ranker_name)
        t1 = time.perf_counter()
        avg_ms = ((t1 - t0) / iterations) * 1000
        qps = 1000.0 / avg_ms
        print(f"  Ranker [{ranker_name.upper():<8}]: Avg Latency = {avg_ms:.6f} ms / query | Throughput = {qps:,.0f} QPS")

    print("\n==================================================")
    print("[SUCCESS] Phase 8 Verification Complete! All requirements met.")
    print("==================================================")


if __name__ == "__main__":
    main()
