from typing import List, Optional

from search_engine.index.inverted_index import InvertedIndex
from search_engine.models.document import Document
from search_engine.pipeline.normalizer import NormalizerPipeline
from search_engine.pipeline.tokenizer import BaseTokenizer, RegexTokenizer


class IndexBuilder:
    """
    Orchestrates building an InvertedIndex from raw Document objects.
    
    Flow:
      Document -> Tokenizer -> NormalizerPipeline -> InvertedIndex
    """

    def __init__(
        self,
        tokenizer: Optional[BaseTokenizer] = None,
        normalizer: Optional[NormalizerPipeline] = None,
    ) -> None:
        self.tokenizer: BaseTokenizer = tokenizer if tokenizer is not None else RegexTokenizer()
        self.normalizer: NormalizerPipeline = (
            normalizer if normalizer is not None else NormalizerPipeline.create_default_pipeline()
        )

    def build(self, documents: List[Document]) -> InvertedIndex:
        """
        Builds and returns a complete InvertedIndex from a list of Document objects.
        
        Rules:
          1. Empty documents increment document_count but add no postings.
          2. Duplicate doc_ids trigger a ValueError (DuplicateDocumentError).
          3. Original token.position is strictly preserved.
        """
        index = InvertedIndex()
        if not documents:
            return index

        for doc in documents:
            # Register document (raises ValueError if doc_id is duplicated)
            index.register_document(doc.doc_id)

            if not doc.content or not doc.content.strip():
                # Empty document registered, skip tokenization
                continue

            # 1. Tokenize text into raw tokens with original positions & offsets
            raw_tokens = self.tokenizer.tokenize(doc.content)

            # 2. Process through NormalizerPipeline (lowercasing, stopword filtering)
            norm_tokens = self.normalizer.process(raw_tokens)

            # Record document normalized token length
            index.set_doc_length(doc.doc_id, len(norm_tokens))

            # 3. Insert normalized terms into InvertedIndex
            for token in norm_tokens:
                index.add_term(
                    term=token.text,
                    doc_id=doc.doc_id,
                    position=token.position,  # Original token position preserved
                )

        return index
