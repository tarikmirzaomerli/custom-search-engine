# CUSTOM SEARCH ENGINE

[![CI/CD Pipeline](https://github.com/user/custom-search-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/user/custom-search-engine/actions)
![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)
![React](https://img.shields.io/badge/React-19.0.0-61dafb)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ed)
![Tests](https://img.shields.io/badge/Tests-153%20Passed-brightgreen)

A production-grade, ground-up **Information Retrieval & Custom Search Engine System** built with Python, FastAPI, React 19, TypeScript, Vite, Nginx, Docker, and GitHub Actions CI/CD.

Designed from scratch without third-party search libraries (e.g. Elasticsearch, Lucene, Solr) for deep educational clarity, performance benchmarking, and CV/portfolio demonstration.

---

## 🚀 Key Features & Capabilities

- **Custom Text Pipeline**: Multilingual RegexTokenizer with token positions, character offsets, Turkish-aware lowercasing, and configurable stopword filtering.
- **Inverted Index Engine**: Posting lists storing document frequency ($DF$), term frequency ($TF$), and exact token position arrays for fast positional lookups.
- **Boolean & Phrase Search**: AST-based Recursive Descent Parser supporting `AND`, `OR`, `NOT`, implicit `AND`, parenthesized expressions, and multi-term positional phrase matching (`"binary search"`).
- **Advanced Relevance Ranking**:
  - **Baseline**: Sum of raw term frequencies ($\sum TF$).
  - **TF-IDF**: Smoothed Term Frequency - Inverse Document Frequency.
  - **BM25**: Okapi BM25 with document length normalization ($b=0.75$) and term frequency saturation ($k_1=1.2$).
  - **BM25 + Metadata Boost**: Field weighting strategy giving boost multipliers to Title ($2.5\times$) and Category ($1.5\times$) matches.
- **IR Evaluation Framework**: Automated evaluation metrics including **Precision@K**, **Recall@K**, **F1@K**, **MRR (Mean Reciprocal Rank)**, **MAP (Mean Average Precision)**, and **NDCG@K (Normalized Discounted Cumulative Gain)**.
- **FastAPI REST API**: High-performance API layer with pre-indexed singleton lifespan state, sub-5ms query latency (`took_ms`), and interactive OpenAPI Swagger UI docs.
- **Modern React Web UI**: Developer-tool dark theme built with React 19, TypeScript, Lucide icons, safe JSX term highlighting (no raw `innerHTML`), active model selection tabs, search history, and URL state sync.
- **Dockerization & Nginx Proxy**: Production multi-stage Docker build serving React SPA assets via Nginx reverse proxy to FastAPI container backend.
- **Automated CI/CD**: GitHub Actions pipeline executing 143 Pytest backend unit tests, 10 Vitest React UI tests, TypeScript compilation, and Docker image builds on every push/PR.

---

## 🏗️ System Architecture

```text
                                  +---------------------------------------+
                                  |         Browser / Web Client          |
                                  |        http://localhost:5173          |
                                  +-------------------+-------------------+
                                                      |
                                                      v
                                  +-------------------+-------------------+
                                  |          Nginx Reverse Proxy          |
                                  |            (Port 80 / 5173)           |
                                  +---------+-------------------+---------+
                                            |                   |
                     Static Assets (React)  |                   | /api/* Proxy
                                            v                   v
                                  +---------+--------+  +-------+---------+
                                  |  React 19 + TS   |  |   FastAPI REST  |
                                  |  Production Dist |  |   API Backend   |
                                  +------------------+  |   (Port 8000)   |
                                                        +-------+---------+
                                                                |
                                                                v
                                                        +-------+---------+
                                                        |  SearchEngine   |
                                                        |    Singleton    |
                                                        +-------+---------+
                                                                |
                                            +-------------------+-------------------+
                                            |                                       |
                                            v                                       v
                                 +----------+----------+                 +----------+----------+
                                 |  Inverted Index &   |                 |   Ranking Strategies    |
                                 |  Positional Postings|                 | (BM25, TF-IDF, Boost)   |
                                 +---------------------+                 +---------------------+
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Core Search** | Python 3.11 | Tokenizer, Indexing, AST Parser, IR Ranking Strategies |
| **API Layer** | FastAPI, Uvicorn, Pydantic | REST API, OpenAPI docs, Request/Response validation |
| **Frontend UI** | React 19, TypeScript, Vite | Interactive web interface, controlled inputs, state sync |
| **UI Styling** | Custom CSS System, Lucide React | Developer-tool dark theme, glassmorphism, responsive cards |
| **Proxy / Web Server** | Nginx Alpine | Production static file server & `/api` reverse proxy |
| **Containerization** | Docker, Docker Compose | Multi-container orchestration, isolated bridge network |
| **CI/CD Pipeline** | GitHub Actions | Automated linting, backend testing, frontend testing & build |
| **Testing** | Pytest, Vitest, React Testing Library | 143 backend unit tests + 10 frontend integration tests |

---

## 💻 Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 20+ and npm 10+

### 1. Backend Setup
```bash
# Clone repository
git clone https://github.com/user/custom-search-engine.git
cd custom-search-engine

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate

# Install dependencies in editable mode
pip install -e .[test]

# Run 143 backend unit tests
pytest -v

# Start FastAPI API server on http://127.0.0.1:8000
python scripts/run_api.py
```

### 2. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run 10 Vitest UI unit tests
npm run test

# Run Vite dev server on http://localhost:5173
npm run dev
```

---

## 🐳 Docker Deployment (`docker compose up`)

Deploy the entire stack (FastAPI Backend + Nginx React Frontend) with a single command:

```bash
# Build and launch containers in background
docker compose up -d --build

# View container logs
docker compose logs -f

# Stop containers
docker compose down
```

### Access Services:
- **Web UI**: [http://localhost](http://localhost)
- **FastAPI API**: [http://localhost:8000](http://localhost:8000)
- **Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📡 API Endpoints

### 1. Health Check
```http
GET /api/health
```
**Response (`HTTP 200 OK`)**:
```json
{
  "status": "ok",
  "service": "custom-search-engine"
}
```

### 2. Search API
```http
GET /api/search?q=binary+search&ranker=bm25%2Bboost&top_k=10
```
**Query Parameters**:
- `q` *(string, required)*: Search term, Boolean query (`dijkstra AND algorithm`), or Phrase (`"binary search"`).
- `ranker` *(string, optional)*: `bm25+boost` *(default)*, `bm25`, `tfidf`, `baseline`.
- `top_k` *(integer, optional)*: Max results to return (1–100, default: 10).

**Response (`HTTP 200 OK`)**:
```json
{
  "query": "binary search",
  "ranker": "bm25+boost",
  "top_k": 10,
  "total_results": 2,
  "took_ms": 3.1142,
  "results": [
    {
      "rank": 1,
      "doc_id": 1,
      "title": "Binary Search Algorithm",
      "score": 41.2773,
      "category": "Algorithms",
      "snippet": "Binary search is an efficient search algorithm in sorted arrays..."
    }
  ]
}
```

---

## 📊 Evaluation & Benchmarking Results

Evaluated against 25 curated Computer Science benchmark queries (`data/evaluation_queries.json`):

| Ranker Strategy | MAP | MRR | NDCG@5 | NDCG@10 | Mean Latency |
|---|---|---|---|---|---|
| **BM25 + Metadata Boost** | **0.8872** | **0.9167** | **0.9088** | **0.9022** | **0.58 ms** |
| **BM25** | 0.8145 | 0.8667 | 0.8351 | 0.8294 | 0.52 ms |
| **TF-IDF** | 0.7420 | 0.8000 | 0.7612 | 0.7580 | 0.49 ms |
| **Baseline** | 0.6310 | 0.7133 | 0.6482 | 0.6410 | 0.41 ms |

---

## 🔄 CI/CD Automation (GitHub Actions)

The repository uses GitHub Actions (`.github/workflows/ci.yml`) for Continuous Integration on every push & pull request:

1. **`backend-test`**: Sets up Python 3.11, installs dependencies, and runs all 143 Pytest backend unit tests.
2. **`frontend-test-and-build`**: Sets up Node.js 20, runs Vitest unit tests, and verifies TypeScript production build (`npm run build`).
3. **`docker-build-verification`**: Verifies building backend and frontend Docker container images via Docker Buildx.

---

## 📄 Project Phase Roadmap

- ✅ **Phase 1-4**: Text Tokenizer, Normalizer Pipeline, Inverted Index, Positional Postings.
- ✅ **Phase 5-7**: Query Processor, Boolean AST Parser (`AND`/`OR`/`NOT`), Phrase Search Engine.
- ✅ **Phase 8-9**: Relevance Ranking (TF-IDF, BM25), Field Boosting (Title & Category).
- ✅ **Phase 10**: Information Retrieval Evaluation Framework (MAP, MRR, NDCG@K).
- ✅ **Phase 11A**: FastAPI Search REST API with singleton lifespan indexing.
- ✅ **Phase 11B**: React 19 + TypeScript Interactive Web Interface with term highlighting.
- ✅ **Phase 12**: Productionization, Multi-Stage Dockerization, Nginx Proxy & GitHub Actions CI/CD.

---

## 📜 License

MIT License. Designed for education, research, and portfolio showcase.
