from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "custom-search-engine"


class SearchResultItemResponse(BaseModel):
    rank: int = Field(..., description="1-based rank position of search result")
    doc_id: int = Field(..., description="Document unique ID")
    title: str = Field(..., description="Document title")
    score: float = Field(..., description="Relevance score computed by active ranker")
    category: str = Field(default="N/A", description="Document category metadata")
    snippet: str = Field(..., description="Highlighted query snippet")
    explanation: Optional[Dict[str, Any]] = Field(default=None, description="Score breakdown and match rationale")


class SearchResponse(BaseModel):
    query: str = Field(..., description="Cleaned search query string")
    ranker: str = Field(..., description="Active ranker strategy (baseline, tfidf, bm25, bm25+boost)")
    top_k: int = Field(..., description="Requested top_k count")
    total_results: int = Field(..., description="Total matches returned in top_k")
    took_ms: float = Field(..., description="Search execution latency in milliseconds")
    results: List[SearchResultItemResponse] = Field(default_factory=list, description="Ranked list of search results")
    query_analysis: Optional[Dict[str, Any]] = Field(default=None, description="Query understanding analysis and intent classification")


class SuggestionResponse(BaseModel):
    query: str = Field(..., description="Input prefix search string")
    suggestions: List[str] = Field(default_factory=list, description="List of matching autocomplete suggestions")
    count: int = Field(..., description="Number of suggestions returned")


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None


class DocumentDetailResponse(BaseModel):
    doc_id: int = Field(..., description="Document unique ID")
    title: str = Field(..., description="Full document title")
    content: str = Field(..., description="Full raw document body")
    category: str = Field(default="General", description="Document category")
    word_count: int = Field(..., description="Whitespace word count")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Document metadata dictionary")


class CreateDocumentRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200, description="Document title")
    content: str = Field(..., min_length=10, max_length=20000, description="Document text content")
    category: str = Field(default="Custom", max_length=60, description="Optional category tag")


class CreateDocumentResponse(BaseModel):
    doc_id: int
    title: str
    category: str
    word_count: int
    total_documents: int
    message: str


class DocumentStatsResponse(BaseModel):
    total_documents: int
    categories: List[str] = Field(default_factory=list)


class CompareResultItemResponse(SearchResultItemResponse):
    rank_delta: Optional[int] = Field(
        default=None,
        description="Rank promotion/demotion relative to baseline side (+N moved up, -N moved down, None = new in top_k)",
    )


class CompareSideResponse(BaseModel):
    ranker: str
    took_ms: float
    total_results: int
    results: List[CompareResultItemResponse] = Field(default_factory=list)


class CompareResponse(BaseModel):
    query: str
    top_k: int
    left: CompareSideResponse
    right: CompareSideResponse
    overlap_count: int = Field(..., description="Number of documents appearing in both top-K lists")
    jaccard_at_k: float = Field(..., description="Jaccard similarity |L ∩ R| / |L ∪ R| between top-K lists")
    shared_doc_ids: List[int] = Field(default_factory=list)
