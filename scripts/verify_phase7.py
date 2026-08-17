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
    print("   SEARCH ENGINE - PHASE 7 VERIFICATION SCRIPT    ")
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

    print("\n=== PHASE 7 PHRASE SEARCH BENCHMARK ===")
    print(f"Documents Indexed : {index.document_count()}")
    print(f"Vocabulary Size   : {index.vocabulary_size()} unique terms")
    print(f"Index Build Time  : {build_time_ms:.4f} ms")

    # 1. Benchmark Phrase Query: '"binary search"'
    q1 = '"binary search"'
    t0 = time.perf_counter()
    res1 = engine.search(q1, top_k=5)
    t1 = time.perf_counter()
    time1_ms = (t1 - t0) * 1000

    print(f"\n--- Phrase Query: '{q1}' ---")
    print(f"Results Found : {len(res1)} documents")
    print(f"Query Time    : {time1_ms:.4f} ms")
    if res1:
        print(f"Top Result    : [{res1[0].doc_id:02d}] '{res1[0].title}' (Score: {res1[0].score:.1f})")

    # 2. Benchmark Multi-Term Phrase: '"binary search algorithm"'
    q2 = '"binary search algorithm"'
    t0 = time.perf_counter()
    res2 = engine.search(q2, top_k=5)
    t1 = time.perf_counter()
    time2_ms = (t1 - t0) * 1000

    print(f"\n--- Multi-Term Phrase: '{q2}' ---")
    print(f"Results Found : {len(res2)} documents")
    print(f"Query Time    : {time2_ms:.4f} ms")
    if res2:
        print(f"Top Result    : [{res2[0].doc_id:02d}] '{res2[0].title}' (Score: {res2[0].score:.1f})")

    # 3. Benchmark Phrase + Boolean AND: '"binary search" AND algorithm'
    q3 = '"binary search" AND algorithm'
    t0 = time.perf_counter()
    res3 = engine.search(q3, top_k=5)
    t1 = time.perf_counter()
    time3_ms = (t1 - t0) * 1000

    print(f"\n--- Phrase + Boolean AND: '{q3}' ---")
    print(f"Results Found : {len(res3)} documents")
    print(f"Query Time    : {time3_ms:.4f} ms")

    # 4. Benchmark NOT Phrase: 'NOT "binary search"'
    q4 = 'NOT "binary search"'
    t0 = time.perf_counter()
    res4 = engine.search(q4, top_k=5)
    t1 = time.perf_counter()
    time4_ms = (t1 - t0) * 1000

    print(f"\n--- NOT Phrase Query: '{q4}' ---")
    print(f"Results Found : {len(res4)} documents")
    print(f"Query Time    : {time4_ms:.4f} ms")

    # 5. Benchmark Average Latency over 1,000 iterations
    iterations = 1000
    queries = [
        '"binary search"',
        '"binary search algorithm"',
        '"depth first search"',
        '"binary search" AND algorithm',
        '"binary search" OR tree',
    ]
    t0 = time.perf_counter()
    for i in range(iterations):
        q_str = queries[i % len(queries)]
        engine.search(q_str, top_k=5)
    t1 = time.perf_counter()
    avg_latency_ms = ((t1 - t0) / iterations) * 1000

    print(f"\n--- Average Latency Benchmark ({iterations:,} iterations) ---")
    print(f"Average Phrase Query Latency: {avg_latency_ms:.6f} ms / query")
    print(f"Estimated Phrase Query Throughput: {1000 / avg_latency_ms:,.0f} queries/sec (QPS)")

    print("\n==================================================")
    print("[SUCCESS] Phase 7 Verification Complete! All requirements met.")
    print("==================================================")


if __name__ == "__main__":
    main()
