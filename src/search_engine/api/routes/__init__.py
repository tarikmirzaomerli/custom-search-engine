from search_engine.api.routes.health import router as health_router
from search_engine.api.routes.search import router as search_router
from search_engine.api.routes.suggestions import router as suggestions_router

__all__ = ["health_router", "search_router", "suggestions_router"]
