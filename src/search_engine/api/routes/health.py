from fastapi import APIRouter
from search_engine.api.models import HealthResponse

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Health Check")
def health_check() -> HealthResponse:
    """Returns application health status independent of SearchEngine."""
    return HealthResponse(status="ok", service="custom-search-engine")
