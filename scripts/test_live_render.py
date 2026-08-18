import json
import time
import urllib.parse
import urllib.request

BASE_URL = "https://custom-search-engine-5w7w.onrender.com"

print("==================================================")
print("     LIVE PRODUCTION TEST ON RENDER ($0 PLAN)     ")
print(f"     Target URL: {BASE_URL}              ")
print("==================================================")

# 1. Test Root Frontend
t0 = time.perf_counter()
req = urllib.request.Request(f"{BASE_URL}/", headers={"User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        t1 = time.perf_counter()
        body = resp.read().decode("utf-8")
        print(f"[FRONTEND ROOT] Status: {resp.status} | Time: {(t1-t0)*1000:.2f}ms | HTML Length: {len(body)}")
        assert "<title>" in body or "html" in body
except Exception as e:
    print(f"[FRONTEND ROOT FAILED]: {e}")

# 2. Test API Health
t0 = time.perf_counter()
req = urllib.request.Request(f"{BASE_URL}/api/health", headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        t1 = time.perf_counter()
        data = json.loads(resp.read().decode("utf-8"))
        print(f"[API HEALTH] Status: {resp.status} | Time: {(t1-t0)*1000:.2f}ms | Body: {data}")
except Exception as e:
    print(f"[API HEALTH FAILED]: {e}")

# 3. Test 5 Required Search Queries (Semantic Default)
queries = [
    "binary search",
    "machine learning",
    "database",
    "sorting algorithm",
    "tcp ip protocol"
]

print("\n--- 3. Testing 5 Live Search Queries ---")
for q in queries:
    params = urllib.parse.urlencode({"q": q, "ranker": "semantic", "top_k": 5})
    url = f"{BASE_URL}/api/search?{params}"
    t0 = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            t1 = time.perf_counter()
            data = json.loads(resp.read().decode("utf-8"))
            elapsed_ms = (t1 - t0) * 1000.0
            print(f"Query: \"{q}\"")
            print(f"  Status: {resp.status} | Latency: {elapsed_ms:.2f}ms | Server Took: {data.get('took_ms')}ms | Total: {data.get('total_results')}")
            for r in data.get("results", [])[:3]:
                print(f"    #{r['rank']} (Doc {r['doc_id']}) {r['title']} [Score: {r['score']}]")
            print()
    except Exception as e:
        print(f"Query: \"{q}\" -> FAILED: {e}\n")

# 4. Test Semantic Hybrid Ranker
params = urllib.parse.urlencode({"q": "tcp ip protocol", "ranker": "semantic_hybrid", "top_k": 5})
url = f"{BASE_URL}/api/search?{params}"
t0 = time.perf_counter()
try:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        t1 = time.perf_counter()
        data = json.loads(resp.read().decode("utf-8"))
        print(f"[SEMANTIC_HYBRID] Status: {resp.status} | Latency: {(t1-t0)*1000:.2f}ms | Server Took: {data.get('took_ms')}ms | Total: {data.get('total_results')}")
        for r in data.get("results", [])[:2]:
            print(f"    #{r['rank']} (Doc {r['doc_id']}) {r['title']} [Score: {r['score']}]")
except Exception as e:
    print(f"[SEMANTIC_HYBRID FAILED]: {e}")

# 5. Test Suggestions / Autocomplete
params = urllib.parse.urlencode({"q": "tcp"})
url = f"{BASE_URL}/api/suggestions?{params}"
t0 = time.perf_counter()
try:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        t1 = time.perf_counter()
        data = json.loads(resp.read().decode("utf-8"))
        print(f"\n[SUGGESTIONS] Status: {resp.status} | Latency: {(t1-t0)*1000:.2f}ms | Count: {data.get('count')}")
        print(f"  Suggestions: {data.get('suggestions')}")
except Exception as e:
    print(f"[SUGGESTIONS FAILED]: {e}")

# 6. Test Warm Search (Same Query again)
params = urllib.parse.urlencode({"q": "binary search", "ranker": "semantic", "top_k": 5})
url = f"{BASE_URL}/api/search?{params}"
t0 = time.perf_counter()
try:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        t1 = time.perf_counter()
        data = json.loads(resp.read().decode("utf-8"))
        print(f"\n[WARM SEARCH (binary search)] Status: {resp.status} | Network Latency: {(t1-t0)*1000:.2f}ms | Server Took: {data.get('took_ms')}ms")
except Exception as e:
    print(f"[WARM SEARCH FAILED]: {e}")

print("==================================================")
