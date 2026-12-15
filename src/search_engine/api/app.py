from contextlib import asynccontextmanager
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from search_engine.api.dependencies import initialize_search_engine
from search_engine.api.routes import documents_router, health_router, search_router, suggestions_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI Lifespan Context Manager.
    Pre-indexes documents and prepares SearchEngine instance on startup.
    """
    # Pre-index corpus ONCE during app startup
    initialize_search_engine()
    yield


app = FastAPI(
    title="Custom Search Engine API",
    description="REST API for Ground-Up Information Retrieval and Search Engine System",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration for React / Vite Frontend Integration
cors_origins_env = os.getenv("CORS_ORIGINS")
if cors_origins_env:
    ORIGINS = [origin.strip() for origin in cors_origins_env.split(",") if origin.strip()]
else:
    ORIGINS = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost",
        "http://127.0.0.1",
        "*",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(health_router)
app.include_router(search_router)
app.include_router(suggestions_router)
app.include_router(documents_router)
