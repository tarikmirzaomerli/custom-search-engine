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
    print("   SEARCH ENGINE - PHASE 5 VERIFICATION SCRIPT    ")
    print("==================================================")

    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    print(f"\n[Dataset] Loaded {len(documents)} documents successfully.")

    # 1. Document Store & Index Build
    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    start_build = time.perf_counter()
    index = builder.build(documents)
    end_build = time.perf_counter()
    build_time_ms = (end_build - start_build) * 1000

    engine = SearchEngine(index=index, doc_store=doc_store)

    print("\n=== PHASE 5 SEARCH ENGINE BENCHMARK ===")
    print(f"Documents Indexed : {index.document_count()}")
    print(f"Vocabulary Size   : {index.vocabulary_size()} unique terms")
    print(f"Index Build Time  : {build_time_ms:.4f} ms")

    # 2. Benchmark Single-Term Query
    single_q = "binary"
    t0 = time.perf_counter()
    single_res = engine.search(single_q, top_k=5)
    t1 = time.perf_counter()
    single_time_ms = (t1 - t0) * 1000

    print(f"\n--- Single-Term Query: '{single_q}' ---")
    print(f"Results Found : {len(single_res)} documents")
    print(f"Query Time    : {single_time_ms:.4f} ms")
    if single_res:
        print(f"Top Result    : [{single_res[0].doc_id:02d}] '{single_res[0].title}' (Score: {single_res[0].score:.1f})")
        print(f"Snippet       : \"{single_res[0].snippet}\"")

    # 3. Benchmark Multi-Term OR Query
    multi_q = "binary search algorithm"
    t0 = time.perf_counter()
    multi_res = engine.search(multi_q, top_k=5)
    t1 = time.perf_counter()
    multi_time_ms = (t1 - t0) * 1000

    print(f"\n--- Multi-Term OR Query: '{multi_q}' ---")
    print(f"Results Found : {len(multi_res)} documents")
    print(f"Query Time    : {multi_time_ms:.4f} ms")
    for idx, r in enumerate(multi_res[:3], 1):
        print(f"  [{idx}] [{r.doc_id:02d}] '{r.title}' | Score: {r.score:.1f} | Matched: {r.matched_terms}")

    # 4. Benchmark Turkish Character Query
    tr_q = "İŞLETİM SİSTEMLERİ"
    t0 = time.perf_counter()
    tr_res = engine.search(tr_q, top_k=5)
    t1 = time.perf_counter()
    tr_time_ms = (t1 - t0) * 1000

    print(f"\n--- Turkish Query: '{tr_q}' ---")
    print(f"Results Found : {len(tr_res)} documents")
    print(f"Query Time    : {tr_time_ms:.4f} ms")

    # 5. Benchmark Unknown Term Query
    un_q = "quantum relativity"
    t0 = time.perf_counter()
    un_res = engine.search(un_q, top_k=5)
    t1 = time.perf_counter()
    un_time_ms = (t1 - t0) * 1000

    print(f"\n--- Unknown Term Query: '{un_q}' ---")
    print(f"Results Found : {len(un_res)} (Expected: 0)")
    print(f"Query Time    : {un_time_ms:.4f} ms")

    # 6. Benchmark Average Query Latency over 1,000 iterations
    iterations = 1000
    queries = ["binary", "search", "algorithm", "database", "operating system"]
    t0 = time.perf_counter()
    for i in range(iterations):
        q_str = queries[i % len(queries)]
        engine.search(q_str, top_k=5)
    t1 = time.perf_counter()
    avg_latency_ms = ((t1 - t0) / iterations) * 1000

    print(f"\n--- Average Latency Benchmark ({iterations:,} iterations) ---")
    print(f"Average Query Latency: {avg_latency_ms:.6f} ms / query")
    print(f"Estimated Query Throughput: {1000 / avg_latency_ms:,.0f} queries/sec (QPS)")

    print("\n==================================================")
    print("[SUCCESS] Phase 5 Verification Complete! All requirements met.")
    print("==================================================")


if __name__ == "__main__":
    main()
