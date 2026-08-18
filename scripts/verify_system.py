import json
import time
import urllib.parse
import urllib.request

print("==================================================")
print("     TARIK SEARCH ENGINE - SYSTEM VERIFICATION    ")
print("==================================================")

# 1. Backend Direct Endpoints
backend_tests = [
    ("Backend Health", "http://127.0.0.1:8000/api/health"),
    ("Backend Search (default=semantic)", "http://127.0.0.1:8000/api/search?q=tcp%20ip%20protocol"),
    ("Backend Search (ranker=semantic)", "http://127.0.0.1:8000/api/search?q=tcp%20ip%20protocol&ranker=semantic"),
    ("Backend Search (ranker=semantic_hybrid)", "http://127.0.0.1:8000/api/search?q=tcp%20ip%20protocol&ranker=semantic_hybrid"),
    ("Backend Suggestions", "http://127.0.0.1:8000/api/suggestions?q=tcp"),
]

print("\n--- 1. Testing Backend Direct Endpoints (127.0.0.1:8000) ---")
for name, url in backend_tests:
    t0 = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            t1 = time.perf_counter()
            body = resp.read().decode("utf-8")
            data = json.loads(body)
            elapsed_ms = (t1 - t0) * 1000.0
            print(f"PASS | {name} | Status: {resp.status} | Time: {elapsed_ms:.2f}ms")
            if "results" in data:
                print(f"       Ranker: {data.get('ranker')}, Results count: {len(data.get('results', []))}")
                if data.get('results'):
                    print(f"       Top 1: Doc #{data['results'][0]['doc_id']} - {data['results'][0]['title']}")
            elif "suggestions" in data:
                print(f"       Suggestions: {data.get('suggestions')}")
    except Exception as e:
        t1 = time.perf_counter()
        elapsed_ms = (t1 - t0) * 1000.0
        print(f"FAIL | {name} | Error: {e} | Time: {elapsed_ms:.2f}ms")

# 2. Frontend / Vite Proxy Endpoints
frontend_tests = [
    ("Frontend Root", "http://localhost:5173/"),
    ("Frontend Vite Proxy -> /api/health", "http://localhost:5173/api/health"),
    ("Frontend Vite Proxy -> /api/search", "http://localhost:5173/api/search?q=tcp%20ip%20protocol&ranker=semantic&top_k=10"),
    ("Frontend Vite Proxy -> /api/suggestions", "http://localhost:5173/api/suggestions?q=tcp"),
]

print("\n--- 2. Testing Frontend & Vite Proxy (localhost:5173) ---")
for name, url in frontend_tests:
    t0 = time.perf_counter()
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            t1 = time.perf_counter()
            elapsed_ms = (t1 - t0) * 1000.0
            print(f"PASS | {name} | Status: {resp.status} | Time: {elapsed_ms:.2f}ms")
    except Exception as e:
        t1 = time.perf_counter()
        elapsed_ms = (t1 - t0) * 1000.0
        print(f"FAIL | {name} | Error: {e} | Time: {elapsed_ms:.2f}ms")

# 3. Required 5 Smoke Queries
smoke_queries = [
    "binary search",
    "machine learning",
    "database",
    "sorting algorithm",
    "tcp ip protocol",
]

print("\n--- 3. Testing 5 Required Smoke Queries (semantic production default) ---")
for q in smoke_queries:
    url = f"http://127.0.0.1:8000/api/search?{urllib.parse.urlencode({'q': q, 'ranker': 'semantic', 'top_k': 5})}"
    t0 = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            t1 = time.perf_counter()
            data = json.loads(resp.read().decode("utf-8"))
            elapsed_ms = (t1 - t0) * 1000.0
            print(f"Query: \"{q}\"")
            print(f"  Status: {resp.status} | HTTP Took: {elapsed_ms:.2f}ms | Search Took: {data['took_ms']}ms | Total Results: {data['total_results']}")
            for r in data["results"][:3]:
                print(f"    #{r['rank']} (Doc {r['doc_id']}) {r['title']} [Score: {r['score']}]")
            print()
    except Exception as e:
        print(f"Query: \"{q}\" -> FAILED: {e}")

print("==================================================")
