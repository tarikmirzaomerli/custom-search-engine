import os
from pathlib import Path
import sys
import uvicorn

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.api.app import app  # noqa: E402


def main():
    host = os.getenv("API_HOST", "127.0.0.1")
    port = int(os.getenv("API_PORT", "8000"))
    reload = os.getenv("API_RELOAD", "false").lower() == "true"

    print("==================================================")
    print("     CUSTOM SEARCH ENGINE - FASTAPI REST API      ")
    print("==================================================")
    print(f"Starting API server on http://{host}:{port} ...")
    print("Documentation:")
    print(f"  Swagger UI : http://{host}:{port}/docs")
    print(f"  ReDoc      : http://{host}:{port}/redoc")
    print("Endpoints:")
    print(f"  Health Check : http://{host}:{port}/api/health")
    print(f"  Search API   : http://{host}:{port}/api/search?q=binary+search&ranker=bm25%2Bboost")
    print("==================================================\n")

    uvicorn.run("search_engine.api.app:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    main()
