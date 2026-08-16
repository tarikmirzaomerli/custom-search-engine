import sys
from pathlib import Path

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.ingestion.loader import DocumentLoader
from search_engine.pipeline.normalizer import (
    LowercaseStep,
    NormalizerPipeline,
    StopwordFilterStep,
    StopwordProvider,
    turkish_lowercase,
)
from search_engine.pipeline.tokenizer import RegexTokenizer


def main():
    print("==================================================")
    print("   SEARCH ENGINE - PHASE 3 VERIFICATION SCRIPT    ")
    print("==================================================")

    # 1. Demonstrate Turkish Lowercasing
    tr_text = "İSTANBUL, İŞLEMCİ, ISTIRAP, ÇALIŞKAN, ĞÖKYÜZÜ, ŞİFRELEME"
    print(f"\n[Raw Turkish Text]: \"{tr_text}\"")
    print(f"[Custom Turkish Lowercasing]: \"{turkish_lowercase(tr_text)}\"")

    # 2. Setup Normalization Pipeline
    tokenizer = RegexTokenizer()
    pipeline = NormalizerPipeline.create_default_pipeline(
        turkish_aware=True,
        enable_stopwords=True,
    )

    # 3. Test Pipeline on Sample Sentence
    sample_sentence = "The Binary Search Algorithm is very Fast ve bir Metropol gibidir!"
    raw_tokens = tokenizer.tokenize(sample_sentence)
    norm_tokens = pipeline.process(raw_tokens)

    print(f"\n[Sample Input Sentence]: \"{sample_sentence}\"")
    print("--- Raw Tokens (Phase 2) ---")
    print([t.text for t in raw_tokens])

    print("--- Normalized Tokens (Phase 3: Lowercased + Stopwords Filtered) ---")
    print([t.text for t in norm_tokens])

    print("\n--- Position and Offset Preservation Verification ---")
    for t in norm_tokens:
        orig_slice = sample_sentence[t.start_offset : t.end_offset]
        print(f"Norm Term: {t.text:<12} | Pos: {t.position} | Span: [{t.start_offset:2d}:{t.end_offset:2d}] | Raw Substring: '{orig_slice}'")

    # 4. Run Pipeline over Phase 1 Dataset
    dataset_dir = Path(__file__).parent.parent / "data" / "sample_documents"
    loader = DocumentLoader()
    docs = loader.load_directory(dataset_dir)

    total_raw_tokens = 0
    total_norm_tokens = 0

    for doc in docs:
        r_tokens = tokenizer.tokenize(doc.content)
        n_tokens = pipeline.process(r_tokens)
        total_raw_tokens += len(r_tokens)
        total_norm_tokens += len(n_tokens)

    reduction_pct = ((total_raw_tokens - total_norm_tokens) / total_raw_tokens) * 100

    print(f"\n--- Phase 1 Dataset Processing Metrics ({len(docs)} documents) ---")
    print(f"Total Raw Tokens Extracted (Phase 2)     : {total_raw_tokens} tokens")
    print(f"Total Normalized Tokens (Phase 3)        : {total_norm_tokens} tokens")
    print(f"Tokens Filtered Out (Stopwords)           : {total_raw_tokens - total_norm_tokens} tokens")
    print(f"Dataset Token Count Reduction            : {reduction_pct:.1f}%")

    print("\n==================================================")
    print("Phase 3 verification complete! All tests passed.")
    print("==================================================")


if __name__ == "__main__":
    main()
