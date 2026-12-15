from fastapi import APIRouter, Depends, HTTPException, status

from search_engine.api.dependencies import get_search_engine
from search_engine.api.models import (
    CreateDocumentRequest,
    CreateDocumentResponse,
    DocumentDetailResponse,
    DocumentStatsResponse,
)
from search_engine.search.engine import SearchEngine

router = APIRouter(prefix="/api", tags=["Documents"])


@router.get("/documents/stats", response_model=DocumentStatsResponse, summary="Corpus Document Statistics")
def get_document_stats(
    engine: SearchEngine = Depends(get_search_engine),
) -> DocumentStatsResponse:
    """Returns total indexed document count and distinct category tags."""
    docs = list(engine.doc_store.get_all())
    categories = sorted(
        {
            str(doc.metadata.get("category", "General"))
            for doc in docs
            if isinstance(doc.metadata, dict) and doc.metadata.get("category")
        }
    )
    return DocumentStatsResponse(
        total_documents=len(docs),
        categories=categories,
    )


@router.get("/documents/{doc_id}", response_model=DocumentDetailResponse, summary="Get Full Document by ID")
def get_document_detail(
    doc_id: int,
    engine: SearchEngine = Depends(get_search_engine),
) -> DocumentDetailResponse:
    """Returns the complete text content and metadata for a single indexed document."""
    doc = engine.get_document(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail=f"Document #{doc_id} not found.")

    category = "General"
    if isinstance(doc.metadata, dict) and doc.metadata.get("category"):
        category = str(doc.metadata["category"])

    return DocumentDetailResponse(
        doc_id=doc.doc_id,
        title=doc.title,
        content=doc.content,
        category=category,
        word_count=doc.raw_word_count,
        metadata=dict(doc.metadata) if isinstance(doc.metadata, dict) else {},
    )


@router.post(
    "/documents",
    response_model=CreateDocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Live-Index a New Document",
)
def create_document(
    payload: CreateDocumentRequest,
    engine: SearchEngine = Depends(get_search_engine),
) -> CreateDocumentResponse:
    """
    Indexes a new document into the live InvertedIndex and VectorStore
    so it becomes immediately searchable across all rankers.
    """
    try:
        doc = engine.add_document(
            title=payload.title,
            content=payload.content,
            category=payload.category,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    category = str(doc.metadata.get("category", "Custom")) if isinstance(doc.metadata, dict) else "Custom"
    return CreateDocumentResponse(
        doc_id=doc.doc_id,
        title=doc.title,
        category=category,
        word_count=doc.raw_word_count,
        total_documents=len(engine.doc_store),
        message=f"Document #{doc.doc_id} indexed and ready for search.",
    )
