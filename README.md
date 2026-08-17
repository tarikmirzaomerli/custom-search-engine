# TARIK SEARCH ENGINE

[![CI/CD Pipeline](https://github.com/user/custom-search-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/user/custom-search-engine/actions)
![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)
![React](https://img.shields.io/badge/React-19.0.0-61dafb)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-blue)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ed)
![Tests](https://img.shields.io/badge/Tests-168%20Passed-brightgreen)

A production-grade, ground-up **Information Retrieval & Custom Search Engine System** built with Python, FastAPI, React 19, TypeScript, Vite, Nginx, Docker, and GitHub Actions CI/CD.

Designed from scratch without third-party search libraries (e.g. Elasticsearch, Lucene, Solr) for deep educational clarity, scientific evaluation, performance benchmarking, and portfolio demonstration.

---

## 🚀 Key Features & Capabilities

- **Custom Text Pipeline**: Multilingual RegexTokenizer with token positions, character offsets, Turkish-aware lowercasing, and configurable stopword filtering.
- **Inverted Index Engine**: Posting lists storing document frequency ($DF$), term frequency ($TF$), and exact token position arrays for fast positional lookups.
- **Boolean & Phrase Search**: AST-based Recursive Descent Parser supporting `AND`, `OR`, `NOT`, implicit `AND`, parenthesized expressions, and multi-term positional phrase matching (`"binary search"`).
- **Advanced Relevance Ranking**:
  - **Baseline**: Sum of raw term frequencies ($\sum TF$).
  - **TF-IDF**: Smoothed Term Frequency - Inverse Document Frequency.
  - **BM25**: Okapi BM25 with document length normalization ($b=0.0$) and term frequency saturation ($k_1=1.5$) tuned for technical corpora.
  - **BM25 + Metadata Boost**: Field weighting strategy giving boost multipliers to Title ($3.0\times$) and Category ($1.0\times$) matches.
  - **Hybrid Search (Optimized)**: Min-Max normalized score fusion combining BM25, TF-IDF, Title Match Signal, and Exact Phrase Match Signal.
- **Deterministic Query Normalization**: NFKC normalization, lowercasing, hyphen/punctuation normalization, and duplicate whitespace collapse.
- **IR Evaluation & Benchmarking Framework**: Multi-metric evaluation suite calculating **Precision@K**, **Recall@K**, **F1@K**, **MRR (Mean Reciprocal Rank)**, **MAP (Mean Average Precision)**, **NDCG@K (Normalized Discounted Cumulative Gain)**, search latency stats, and relative ranker improvements across 25 ground-truth benchmark queries.
- **FastAPI REST API**: High-performance API layer with pre-indexed singleton lifespan state, sub-3ms query latency (`took_ms`), and interactive OpenAPI Swagger UI docs.
- **Modern React Web UI**: Clean, minimal search engine web interface (**Tarık Search Engine**) built with React 19, TypeScript, Lucide icons, safe JSX term highlighting (no raw `innerHTML`), active model selection including Hybrid Search, search history, and URL state sync.
- **Dockerization & Nginx Proxy**: Production multi-stage Docker build serving React SPA assets via Nginx reverse proxy to FastAPI container backend.
- **Automated CI/CD**: GitHub Actions pipeline executing 157 Pytest backend unit tests, 11 Vitest React UI tests, TypeScript compilation, and Docker image builds on every push/PR.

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
                                 |  Positional Postings|                 | (Hybrid, BM25, TF-IDF)  |
                                 +---------------------+                 +---------------------+
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Core Search** | Python 3.11 | Tokenizer, Indexing, AST Parser, IR Ranking Strategies, Hybrid Search |
| **Evaluation Suite** | Python 3.11, Pytest | Precision@K, Recall@K, MRR, MAP, NDCG@K, Latency Benchmark |
| **API Layer** | FastAPI, Uvicorn, Pydantic | REST API, OpenAPI docs, Request/Response validation |
| **Frontend UI** | React 19, TypeScript, Vite | Interactive Tarık Search web interface, controlled inputs |
| **UI Styling** | Custom Light Design System | Clean search engine layout, `#1A73E8` blue, `#FFF3CD` highlight |
| **Proxy / Web Server** | Nginx Alpine | Production static file server & `/api` reverse proxy |
| **Containerization** | Docker, Docker Compose | Multi-container orchestration, isolated bridge network |
| **CI/CD Pipeline** | GitHub Actions | Automated linting, backend testing, frontend testing & build |
| **Testing** | Pytest, Vitest, React Testing Library | 157 backend unit tests + 11 frontend integration tests (168 total) |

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

# Run 157 backend unit tests
pytest -v

# Run Phase 14 & 15 IR Evaluation Benchmark Suite
python scripts/run_evaluation.py

# Start FastAPI API server on http://127.0.0.1:8000
python scripts/run_api.py
```

### 2. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run 11 Vitest UI unit tests
npm run test

# Run Vite dev server on http://localhost:5173
npm run dev
```

---

## 📊 Evaluation & Benchmarking Results

Evaluated against 25 ground-truth benchmark queries (`data/evaluation_queries.json`):

| Ranker | P@5 | Recall@5 | F1@5 | MRR | MAP | NDCG@5 | NDCG@10 | Mean Latency |
|---|---|---|---|---|---|---|---|---|
| **HYBRID** | 0.3680 | 0.6900 | 0.4705 | **0.9533** | 0.6820 | 0.8749 | **0.8867** | 2.51 ms |
| **BASELINE** | 0.3840 | 0.7100 | 0.4883 | 0.9533 | 0.6835 | 0.8825 | 0.8859 | 0.53 ms |
| **TFIDF** | 0.3840 | 0.7133 | 0.4894 | 0.9333 | 0.6692 | 0.8644 | 0.8731 | 0.58 ms |
| **BM25** | 0.3760 | 0.7033 | 0.4805 | 0.9500 | 0.6608 | 0.8666 | 0.8725 | 1.83 ms |
| **BM25+BOOST** | 0.3680 | 0.6933 | 0.4716 | 0.9433 | 0.6574 | 0.8614 | 0.8685 | 2.28 ms |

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

## 📄 Project Phase Roadmap

- ✅ **Phase 1-4**: Text Tokenizer, Normalizer Pipeline, Inverted Index, Positional Postings.
- ✅ **Phase 5-7**: Query Processor, Boolean AST Parser (`AND`/`OR`/`NOT`), Phrase Search Engine.
- ✅ **Phase 8-9**: Relevance Ranking (TF-IDF, BM25), Field Boosting (Title & Category).
- ✅ **Phase 10-11A**: Evaluation Infrastructure & FastAPI Search REST API with singleton lifespan indexing.
- ✅ **Phase 11B**: React 19 + TypeScript Interactive Web Interface with term highlighting.
- ✅ **Phase 12**: Productionization, Multi-Stage Dockerization, Nginx Proxy & GitHub Actions CI/CD.
- ✅ **Phase 13**: Search Clear Bug Fix & Tarık Search Engine UI Redesign.
- ✅ **Phase 14**: Search Quality & Information Retrieval Evaluation Framework (MAP, MRR, NDCG@K, Latency Benchmark).
- ✅ **Phase 15**: Ranking Optimization, Query Normalization & Min-Max Hybrid Search.

---

## 📜 License

MIT License. Designed for education, research, and portfolio showcase.
