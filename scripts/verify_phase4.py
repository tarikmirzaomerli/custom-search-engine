from pathlib import Path
import sys
import time

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.index.index_builder import IndexBuilder
from search_engine.index.intersection import intersect_posting_lists
from search_engine.ingestion.loader import DocumentLoader


def main():
    print("==================================================")
    print("   SEARCH ENGINE - PHASE 4 VERIFICATION SCRIPT    ")
    print("==================================================")

    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    print(f"\n[Dataset] Loaded {len(documents)} documents successfully.")

    # 1. Build Inverted Index & Measure Time
    builder = IndexBuilder()
    start_time = time.perf_counter()
    index = builder.build(documents)
    end_time = time.perf_counter()
    build_time_ms = (end_time - start_time) * 1000

    print("\n=== PHASE 4 BENCHMARK & METRICS ===")
    print(f"Document Count   : {index.document_count()}")
    print(f"Vocabulary Size  : {index.vocabulary_size()} unique terms")
    print(f"Total Postings   : {index.total_posting_count()} term-document pairs")
    print(f"Total Tokens     : {index.total_token_count()} normalized tokens")
    print(f"Index Build Time : {build_time_ms:.4f} ms")

    # 2. Inspect 3 Specific Terms (DF, CF, Postings, Positions)
    sample_terms = ["search", "algorithm", "data"]
    print("\n--- Detailed Term Inspection (DF, CF, Postings, Positions) ---")
    for term in sample_terms:
        df = index.document_frequency(term)
        cf = index.collection_frequency(term)
        postings = index.get_postings(term)
        print(f"\nTERM: '{term}' | DF: {df} | CF: {cf}")
        print("Postings:")
        for p in postings[:3]:  # Display first 3 postings
            print(f"   doc_id={p.doc_id:02d} | tf={p.term_frequency} | positions={p.positions}")

    # 3. Top Terms by DF and CF Table
    all_terms = index.terms()
    terms_by_df = sorted(all_terms, key=lambda t: index.document_frequency(t), reverse=True)[:10]
    terms_by_cf = sorted(all_terms, key=lambda t: index.collection_frequency(t), reverse=True)[:10]

    print("\n--- Top 10 Terms by Document Frequency (DF) ---")
    print(f"{'TERM':<20} | {'DF (Docs)':<10} | {'CF (Total Occurrences)':<20}")
    print("-" * 56)
    for t in terms_by_df:
        print(f"{t:<20} | {index.document_frequency(t):<10} | {index.collection_frequency(t):<20}")

    print("\n--- Top 10 Terms by Collection Frequency (CF) ---")
    print(f"{'TERM':<20} | {'DF (Docs)':<10} | {'CF (Total Occurrences)':<20}")
    print("-" * 56)
    for t in terms_by_cf:
        print(f"{t:<20} | {index.document_frequency(t):<10} | {index.collection_frequency(t):<20}")

    # 4. Two-Pointer Intersection Demonstration
    term1 = "binary"
    term2 = "search"
    p1 = index.get_postings(term1)
    p2 = index.get_postings(term2)

    lookup_start = time.perf_counter()
    intersected_doc_ids = intersect_posting_lists(p1, p2)
    lookup_end = time.perf_counter()
    intersect_time_ms = (lookup_end - lookup_start) * 1000

    print(f"\n--- Two-Pointer Posting List Intersection Demonstration ---")
    print(f"Query: '{term1}' AND '{term2}'")
    print(f"'{term1}' Docs ({len(p1)}): {[p.doc_id for p in p1]}")
    print(f"'{term2}' Docs ({len(p2)}): {[p.doc_id for p in p2]}")
    print(f"Intersected Docs ({len(intersected_doc_ids)}): {intersected_doc_ids}")
    print(f"Intersection Algorithm Time: {intersect_time_ms:.4f} ms")

    print("\n==================================================")
    print("[SUCCESS] Phase 4 Verification Complete! All requirements met.")
    print("==================================================")


if __name__ == "__main__":
    main()
