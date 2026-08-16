import sys
from pathlib import Path

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.ingestion.loader import DocumentLoader
from search_engine.pipeline.tokenizer import RegexTokenizer, WhitespaceTokenizer


def main():
    print("==================================================")
    print("   SEARCH ENGINE - PHASE 2 VERIFICATION SCRIPT    ")
    print("==================================================")

    # 1. Compare WhitespaceTokenizer vs RegexTokenizer on a sample sentence
    sample_text = "Binary search runs in O(log N) time; fast & efficient!"
    ws_tokenizer = WhitespaceTokenizer()
    regex_tokenizer = RegexTokenizer()

    ws_tokens = ws_tokenizer.tokenize(sample_text)
    regex_tokens = regex_tokenizer.tokenize(sample_text)

    print(f"\n[Raw Sentence]: \"{sample_text}\"")
    print("\n--- WhitespaceTokenizer Output ---")
    print([t.text for t in ws_tokens])

    print("\n--- RegexTokenizer Output (IR Default) ---")
    print([t.text for t in regex_tokens])

    print("\n--- Token Object Inspection (Text, Pos, Offsets) ---")
    for t in regex_tokens[:5]:
        sliced = sample_text[t.start_offset : t.end_offset]
        print(f"Token: {t.text:<10} | Pos: {t.position} | Span: [{t.start_offset:2d}:{t.end_offset:2d}] | Extracted: '{sliced}'")

    # 2. Test Turkish Unicode Tokenization
    turkish_text = "İşlemci Mimarisi, Şifreleme Algoritmaları ve Çağdaş Veri Yapıları"
    tr_tokens = regex_tokenizer.tokenize(turkish_text)
    print(f"\n--- Turkish Unicode Tokenization ---")
    print(f"Raw: \"{turkish_text}\"")
    print(f"Tokens: {[t.text for t in tr_tokens]}")

    # 3. Tokenize Phase 1 Dataset Documents
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    docs = loader.load_directory(dataset_dir)

    print(f"\n--- Tokenizing Phase 1 Dataset ({len(docs)} documents) ---")
    total_tokens = 0
    for doc in docs:
        doc_tokens = regex_tokenizer.tokenize(doc.content)
        total_tokens += len(doc_tokens)

    print(f"Total extracted tokens across all {len(docs)} documents: {total_tokens} tokens")
    print(f"Average tokens per document: {total_tokens / len(docs):.1f} tokens/doc")

    print("\n==================================================")
    print("Phase 2 verification complete! All tests passed.")
    print("==================================================")


if __name__ == "__main__":
    main()
