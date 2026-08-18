import ctypes
from ctypes import wintypes
import os
import time
from pathlib import Path

class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]

def get_process_memory_mb():
    try:
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            return counters.WorkingSetSize / (1024 * 1024)
    except Exception:
        pass
    return 0.0

print("==================================================")
print("     MEMORY CONSUMPTION & CPU VALIDATION          ")
print("==================================================")

mem_start = get_process_memory_mb()
print(f"[Initial Process RAM]: {mem_start:.2f} MB")

# Import Search Engine components
from search_engine.storage.document_store import DocumentStore
from search_engine.ingestion.loader import DocumentLoader
from search_engine.index.index_builder import IndexBuilder
from search_engine.search.engine import SearchEngine

mem_after_imports = get_process_memory_mb()
print(f"[RAM after imports]: {mem_after_imports:.2f} MB (+{mem_after_imports - mem_start:.2f} MB)")

# Load Corpus and Build Inverted Index
docs = DocumentLoader().load_directory(Path("data/sample_documents"))
ds = DocumentStore()
ds.add_batch(docs)
idx = IndexBuilder().build(docs)
engine = SearchEngine(index=idx, doc_store=ds)

mem_after_index = get_process_memory_mb()
print(f"[RAM after Corpus & Inverted Index (301 docs)]: {mem_after_index:.2f} MB (+{mem_after_index - mem_after_imports:.2f} MB)")

# Warm up SentenceTransformers model (CPU)
t0 = time.perf_counter()
res1 = engine.search("tcp ip protocol", ranker="semantic", top_k=10)
t1 = time.perf_counter()

mem_after_model = get_process_memory_mb()
print(f"[RAM after SentenceTransformers Model & Embedding Vector Store]: {mem_after_model:.2f} MB (+{mem_after_model - mem_after_index:.2f} MB)")
print(f"[First Search (Model Warmup) Latency]: {(t1 - t0) * 1000:.2f} ms")

# Warm search
t0 = time.perf_counter()
res2 = engine.search("tcp ip protocol", ranker="semantic", top_k=10)
t1 = time.perf_counter()
print(f"[Warm Search Latency]: {(t1 - t0) * 1000:.2f} ms")

# Hybrid search
t0 = time.perf_counter()
res3 = engine.search("tcp ip protocol", ranker="semantic_hybrid", top_k=10)
t1 = time.perf_counter()
print(f"[Semantic Hybrid Latency]: {(t1 - t0) * 1000:.2f} ms")

mem_final = get_process_memory_mb()
print(f"[Final Total Process Working Set RAM]: {mem_final:.2f} MB")
print(f"[RAM Limit]: 512.00 MB")
print(f"[RAM Usage Ratio]: {(mem_final / 512.0) * 100:.1f} %")
print(f"[OOM Risk]: {'NO (Safe - well below 512 MB limit)' if mem_final < 450 else 'YES (Danger)'}")
print("==================================================")
