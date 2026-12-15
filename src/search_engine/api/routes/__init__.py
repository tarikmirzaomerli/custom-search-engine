from search_engine.api.routes.documents import router as documents_router
from search_engine.api.routes.health import router as health_router
from search_engine.api.routes.search import router as search_router
from search_engine.api.routes.suggestions import router as suggestions_router

__all__ = ["documents_router", "health_router", "search_router", "suggestions_router"]
