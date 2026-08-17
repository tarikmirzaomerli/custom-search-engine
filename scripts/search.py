from pathlib import Path
import sys

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.boolean.parser import BooleanSyntaxError
from search_engine.index.index_builder import IndexBuilder
from search_engine.ingestion.loader import DocumentLoader
from search_engine.search.engine import SearchEngine
from search_engine.storage.document_store import DocumentStore


def main():
    print("==================================================")
    print("        CUSTOM SEARCH ENGINE - TERMINAL CLI       ")
    print("==================================================")

    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    print(f"Loading documents from {dataset_dir} ...")

    loader = DocumentLoader()
    documents = loader.load_directory(dataset_dir)

    doc_store = DocumentStore()
    doc_store.add_batch(documents)

    builder = IndexBuilder()
    index = builder.build(documents)

    engine = SearchEngine(index=index, doc_store=doc_store)

    print(f"[Ready] Indexed {index.document_count()} docs | {index.vocabulary_size()} terms in vocabulary.\n")
    print("Supports Boolean Queries: AND, OR, NOT, Parentheses ()")
    print("Example: 'binary AND search', 'algorithm OR structure', 'search NOT tree'")
    print("Type your query and press Enter. (Type 'exit' or 'quit' to exit)\n")

    while True:
        try:
            query = input("Search > ").strip()
            if query.lower() in {"exit", "quit", ":q"}:
                print("Exiting Search Engine CLI. Goodbye!")
                break

            if not query:
                continue

            try:
                results = engine.search(query, top_k=5)
            except BooleanSyntaxError as e:
                print(f"[Invalid Boolean Query Syntax]: {e}\n")
                continue

            print(f"\n--- Search Results for '{query}' (Found {len(results)} matches) ---")
            if not results:
                print("No documents matched your query.\n")
                continue

            for idx, res in enumerate(results, 1):
                print(f"[{idx}] {res.title} (DocID: {res.doc_id:02d}) | Score: {res.score:.1f}")
                print(f"    Matched Terms: {res.matched_terms}")
                print(f"    Snippet: \"{res.snippet}\"\n")

        except (KeyboardInterrupt, EOFError):
            print("\nExiting Search Engine CLI. Goodbye!")
            break


if __name__ == "__main__":
    main()
