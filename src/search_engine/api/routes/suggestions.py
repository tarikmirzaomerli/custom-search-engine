from typing import Optional
from fastapi import APIRouter, Depends, Query
from search_engine.api.dependencies import get_search_engine
from search_engine.api.models import SuggestionResponse
from search_engine.search.engine import SearchEngine

router = APIRouter(prefix="/api", tags=["Suggestions"])


@router.get("/suggestions", response_model=SuggestionResponse, summary="Get Search Suggestions")
def get_suggestions(
    q: Optional[str] = Query(None, description="Prefix or search text for autocomplete suggestions"),
    limit: int = Query(5, ge=1, le=10, description="Maximum suggestions to return"),
    engine: SearchEngine = Depends(get_search_engine),
) -> SuggestionResponse:
    """
    Returns prefix-based autocomplete search suggestions derived from the 301 CS document corpus.
    """
    if q is None or not isinstance(q, str) or not q.strip():
        return SuggestionResponse(query="", suggestions=[], count=0)

    clean_q = q.strip()
    suggestions = engine.suggest_queries(clean_q, max_results=limit)

    return SuggestionResponse(
        query=clean_q,
        suggestions=suggestions,
        count=len(suggestions),
    )
