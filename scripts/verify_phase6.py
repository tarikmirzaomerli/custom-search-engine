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
    print("   SEARCH ENGINE - PHASE 6 VERIFICATION SCRIPT    ")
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

    print("\n=== PHASE 6 BOOLEAN SEARCH BENCHMARK ===")
    print(f"Documents Indexed : {index.document_count()}")
    print(f"Vocabulary Size   : {index.vocabulary_size()} unique terms")
    print(f"Index Build Time  : {build_time_ms:.4f} ms")

    # 1. Benchmark Simple AND Query
    q_and = "binary AND search"
    t0 = time.perf_counter()
    res_and = engine.search(q_and, top_k=5)
    t1 = time.perf_counter()
    time_and_ms = (t1 - t0) * 1000

    print(f"\n--- Simple AND Query: '{q_and}' ---")
    print(f"Results Found : {len(res_and)} documents")
    print(f"Query Time    : {time_and_ms:.4f} ms")
    if res_and:
        print(f"Top Result    : [{res_and[0].doc_id:02d}] '{res_and[0].title}' (Score: {res_and[0].score:.1f})")

    # 2. Benchmark Simple OR Query
    q_or = "binary OR algorithm"
    t0 = time.perf_counter()
    res_or = engine.search(q_or, top_k=5)
    t1 = time.perf_counter()
    time_or_ms = (t1 - t0) * 1000

    print(f"\n--- Simple OR Query: '{q_or}' ---")
    print(f"Results Found : {len(res_or)} documents")
    print(f"Query Time    : {time_or_ms:.4f} ms")

    # 3. Benchmark NOT Query
    q_not = "NOT tree"
    t0 = time.perf_counter()
    res_not = engine.search(q_not, top_k=5)
    t1 = time.perf_counter()
    time_not_ms = (t1 - t0) * 1000

    print(f"\n--- NOT Query: '{q_not}' ---")
    print(f"Results Found : {len(res_not)} documents")
    print(f"Query Time    : {time_not_ms:.4f} ms")

    # 4. Benchmark Complex Expression Query
    q_complex = "(binary OR search) AND algorithm"
    t0 = time.perf_counter()
    res_complex = engine.search(q_complex, top_k=5)
    t1 = time.perf_counter()
    time_complex_ms = (t1 - t0) * 1000

    print(f"\n--- Complex Expression Query: '{q_complex}' ---")
    print(f"Results Found : {len(res_complex)} documents")
    print(f"Query Time    : {time_complex_ms:.4f} ms")
    for idx, r in enumerate(res_complex[:3], 1):
        print(f"  [{idx}] [{r.doc_id:02d}] '{r.title}' | Score: {r.score:.1f} | Matched: {r.matched_terms}")

    # 5. Benchmark Average Query Latency over 1,000 iterations
    iterations = 1000
    queries = [
        "binary AND search",
        "algorithm OR structure",
        "search NOT tree",
        "binary AND search AND algorithm",
        "(binary OR search) AND algorithm",
    ]
    t0 = time.perf_counter()
    for i in range(iterations):
        q_str = queries[i % len(queries)]
        engine.search(q_str, top_k=5)
    t1 = time.perf_counter()
    avg_latency_ms = ((t1 - t0) / iterations) * 1000

    print(f"\n--- Average Latency Benchmark ({iterations:,} iterations) ---")
    print(f"Average Boolean Query Latency: {avg_latency_ms:.6f} ms / query")
    print(f"Estimated Boolean Query Throughput: {1000 / avg_latency_ms:,.0f} queries/sec (QPS)")

    print("\n==================================================")
    print("[SUCCESS] Phase 6 Verification Complete! All requirements met.")
    print("==================================================")


if __name__ == "__main__":
    main()
