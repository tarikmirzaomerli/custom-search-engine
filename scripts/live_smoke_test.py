import json
import urllib.parse
import urllib.request

queries = ['binary search', 'machine learning', 'database', 'sorting algorithm']

print('=== ADIM 11 — LIVE SMOKE TEST ===')
for q in queries:
    url = 'http://127.0.0.1:8000/api/search?' + urllib.parse.urlencode({'q': q, 'ranker': 'semantic', 'top_k': 5})
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        print(f'Query: "{q}"')
        print(f'  Status: {resp.status}, Took: {data["took_ms"]}ms, Total: {data["total_results"]}')
        for r in data['results'][:3]:
            print(f'    #{r["rank"]} (Doc {r["doc_id"]}) {r["title"]} [Score: {r["score"]}]')
        print()
