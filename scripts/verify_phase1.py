import sys
from pathlib import Path

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.ingestion.loader import DocumentLoader


def main():
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    print("==================================================")
    print("   SEARCH ENGINE - PHASE 1 VERIFICATION SCRIPT    ")
    print("==================================================")
    print(f"Dataset path: {dataset_dir}")
    
    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    print(f"\n[SUCCESS] Loaded total {len(documents)} documents successfully!\n")
    print("--- Sample Ingested Documents Overview ---")
    
    # Display first 5 documents
    for doc in documents[:5]:
        print(f"DocID: {doc.doc_id:02d} | Title: '{doc.title}' | Format: {doc.metadata.get('format')} | Words: {doc.raw_word_count}")
        print(f"   Snippet: {doc.content[:80]}...\n")

    # Display dataset statistics by category
    categories = {}
    formats = {}
    for doc in documents:
        cat = doc.metadata.get("category", "General")
        fmt = doc.metadata.get("format", "unknown")
        categories[cat] = categories.get(cat, 0) + 1
        formats[fmt] = formats.get(fmt, 0) + 1

    print("--- Dataset Category Breakdown ---")
    for cat, count in categories.items():
        print(f"  - {cat}: {count} documents")

    print("\n--- Dataset Format Breakdown ---")
    for fmt, count in formats.items():
        print(f"  - .{fmt}: {count} documents")

    print("\n==================================================")
    print("Phase 1 verification complete! Ready for Phase 2.")
    print("==================================================")


if __name__ == "__main__":
    main()
