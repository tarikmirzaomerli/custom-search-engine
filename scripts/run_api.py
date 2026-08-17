from pathlib import Path
import sys
import uvicorn

# Add src to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from search_engine.api.app import app


def main():
    print("==================================================")
    print("     CUSTOM SEARCH ENGINE - FASTAPI REST API      ")
    print("==================================================")
    print("Starting API server on http://127.0.0.1:8000 ...")
    print("Documentation:")
    print("  Swagger UI : http://127.0.0.1:8000/docs")
    print("  ReDoc      : http://127.0.0.1:8000/redoc")
    print("Endpoints:")
    print("  Health Check : http://127.0.0.1:8000/api/health")
    print("  Search API   : http://127.0.0.1:8000/api/search?q=binary+search&ranker=bm25%2Bboost")
    print("==================================================\n")

    uvicorn.run("search_engine.api.app:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
