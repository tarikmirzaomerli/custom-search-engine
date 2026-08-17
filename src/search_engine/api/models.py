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
