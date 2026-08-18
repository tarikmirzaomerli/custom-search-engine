import time
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from search_engine.api.dependencies import get_search_engine
from search_engine.api.models import SearchResponse, SearchResultItemResponse
from search_engine.search.engine import SearchEngine

router = APIRouter(prefix="/api", tags=["Search"])

ALLOWED_RANKERS = {
    "baseline": "baseline",
    "tfidf": "tfidf",
    "bm25": "bm25",
    "bm25+boost": "bm25+boost",
    "bm25 boost": "bm25+boost",  # Support unescaped '+' in query string
    "baseline+boost": "baseline+boost",
    "baseline boost": "baseline+boost",
    "tfidf+boost": "tfidf+boost",
    "tfidf boost": "tfidf+boost",
    "hybrid": "hybrid",
    "semantic": "semantic",
    "semantic_hybrid": "semantic_hybrid",
    "semantic-hybrid": "semantic_hybrid",
    "semantic hybrid": "semantic_hybrid",
    "semantic_hybrid_v2": "semantic_hybrid_v2",
    "semantic-hybrid-v2": "semantic_hybrid_v2",
    "semantic hybrid v2": "semantic_hybrid_v2",
    "semantic_v2": "semantic_hybrid_v2",
    "adaptive_semantic_hybrid": "adaptive_semantic_hybrid",
    "adaptive-semantic-hybrid": "adaptive_semantic_hybrid",
    "adaptive hybrid": "adaptive_semantic_hybrid",
    "adaptive": "adaptive_semantic_hybrid",
    "phase20_ranker": "phase20_ranker",
    "phase20_reranker": "phase20_ranker",
    "phase20": "phase20_ranker",
    "quality_adaptive_ranker": "quality_adaptive_ranker",
    "quality_adaptive": "quality_adaptive_ranker",
    "quality_ranker": "quality_adaptive_ranker",
    "phase21_ranker": "quality_adaptive_ranker",
    "phase21": "quality_adaptive_ranker",
}


@router.get("/search", response_model=SearchResponse, summary="Execute Search Query")
def search(
    q: Optional[str] = Query(None, description="Search query string"),
    ranker: str = Query("semantic", description="Active ranking strategy (semantic, quality_adaptive_ranker, baseline, tfidf, bm25, bm25+boost, hybrid, semantic_hybrid)"),
    top_k: int = Query(10, ge=1, le=100, description="Maximum number of top results to return (1-100)"),
    engine: SearchEngine = Depends(get_search_engine),
) -> SearchResponse:
    """
    Executes search query against the Custom Search Engine index.
    """
    # 1. Validate Query Parameter
    if q is None or not isinstance(q, str) or not q.strip():
        raise HTTPException(status_code=400, detail="Query parameter 'q' cannot be empty.")

    clean_q = q.strip()

    # 2. Validate Ranker Strategy
    clean_ranker_raw = ranker.lower().strip()
    if clean_ranker_raw not in ALLOWED_RANKERS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid ranker '{ranker}'. Supported rankers: baseline, tfidf, bm25, bm25+boost, hybrid, semantic, semantic_hybrid.",
        )

    canonical_ranker = ALLOWED_RANKERS[clean_ranker_raw]

    # 3. Analyze Query (Query Understanding)
    query_analysis = engine.analyze_query(clean_q)

    # 4. Execute Search and Measure Took Latency
    t0 = time.perf_counter()
    search_results = engine.search(clean_q, top_k=top_k, ranker=canonical_ranker)
    t1 = time.perf_counter()

    took_ms = round((t1 - t0) * 1000.0, 4)

    # 5. Map SearchResult objects to Pydantic Response Items
    item_responses: List[SearchResultItemResponse] = []
    for rank_idx, res in enumerate(search_results, start=1):
        cat = "N/A"
        if res.metadata and isinstance(res.metadata, dict):
            cat = str(res.metadata.get("category", "N/A"))

        # Cap snippet to ~200 chars for API presentation
        snip = res.snippet[:200] if res.snippet else ""

        item_responses.append(
            SearchResultItemResponse(
                rank=rank_idx,
                doc_id=res.doc_id,
                title=res.title,
                score=round(res.score, 4),
                category=cat,
                snippet=snip,
                explanation=res.explanation,
            )
        )

    return SearchResponse(
        query=clean_q,
        ranker=canonical_ranker,
        top_k=top_k,
        total_results=len(item_responses),
        took_ms=took_ms,
        results=item_responses,
        query_analysis=query_analysis.to_dict(),
    )
