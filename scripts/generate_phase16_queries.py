import json
from pathlib import Path
import random

def generate_phase16_queries():
    root_dir = Path(__file__).parent.parent
    
    # Load original 25 queries
    orig_path = root_dir / "data" / "evaluation_queries.json"
    with open(orig_path, "r", encoding="utf-8") as f:
        orig_queries = json.load(f)

    # 60 additional queries to reach 85 total queries
    new_queries = [
        # --- Conceptual / Semantic Queries (Lexical Weak / Semantic Strong) ---
        {
            "query_id": "q26",
            "query": "finding an item in an ordered collection",
            "category": "Algorithms",
            "judgments": {"1": 3, "64": 2, "70": 1}
        },
        {
            "query_id": "q27",
            "query": "communication protocol used for reliable byte streams",
            "category": "Networking",
            "judgments": {"142": 3, "154": 3, "157": 2}
        },
        {
            "query_id": "q28",
            "query": "memory abstraction that allows processes to use more address space",
            "category": "Operating Systems",
            "judgments": {"100": 3, "102": 2, "272": 1}
        },
        {
            "query_id": "q29",
            "query": "mapping domain names to IP addresses",
            "category": "Networking",
            "judgments": {"148": 3, "150": 2, "267": 1}
        },
        {
            "query_id": "q30",
            "query": "system call to clone a process",
            "category": "Operating Systems",
            "judgments": {"288": 3, "88": 2, "278": 1}
        },
        {
            "query_id": "q31",
            "query": "space efficient probabilistic set membership test",
            "category": "Data Structures",
            "judgments": {"117": 3, "118": 2, "119": 1}
        },
        {
            "query_id": "q32",
            "query": "technique to eliminate redundant subproblem calculations",
            "category": "Algorithms",
            "judgments": {"28": 3, "5": 3, "40": 2}
        },
        {
            "query_id": "q33",
            "query": "self balancing binary search tree with red black nodes",
            "category": "Data Structures",
            "judgments": {"70": 3, "64": 2, "111": 2}
        },
        {
            "query_id": "q34",
            "query": "protocol for routing packets across autonomous systems",
            "category": "Networking",
            "judgments": {"256": 3, "257": 2, "258": 1}
        },
        {
            "query_id": "q35",
            "query": "hardware component that translates virtual memory addresses",
            "category": "Computer Architecture",
            "judgments": {"285": 3, "275": 2, "100": 2}
        },
        {
            "query_id": "q36",
            "query": "data structure for prefix autocomplete search",
            "category": "Data Structures",
            "judgments": {"82": 3, "125": 2, "138": 1}
        },
        {
            "query_id": "q37",
            "query": "avoiding race conditions using mutual exclusion locks",
            "category": "Operating Systems",
            "judgments": {"112": 3, "260": 2, "114": 1}
        },
        {
            "query_id": "q38",
            "query": "guaranteeing transaction atomicity and durability",
            "category": "Databases",
            "judgments": {"136": 3, "221": 3, "222": 2}
        },
        {
            "query_id": "q39",
            "query": "asynchronous message queues and event stream processing",
            "category": "Software Engineering",
            "judgments": {"231": 3, "232": 3, "233": 2}
        },
        {
            "query_id": "q40",
            "query": "compiling high level source code into abstract syntax tree",
            "category": "Programming Languages",
            "judgments": {"264": 3, "265": 3, "266": 2}
        },

        # --- Algorithms & Data Structures ---
        {
            "query_id": "q41",
            "query": "minimum spanning tree kruskal prim algorithm",
            "category": "Algorithms",
            "judgments": {"43": 3, "44": 3, "4": 1}
        },
        {
            "query_id": "q42",
            "query": "floyd warshall all pairs shortest path",
            "category": "Algorithms",
            "judgments": {"42": 3, "41": 2, "4": 1}
        },
        {
            "query_id": "q43",
            "query": "kmp knuth morris pratt string searching",
            "category": "Algorithms",
            "judgments": {"45": 3, "46": 2, "138": 1}
        },
        {
            "query_id": "q44",
            "query": "topological sort directed acyclic graph kahn",
            "category": "Algorithms",
            "judgments": {"50": 3, "40": 2, "34": 1}
        },
        {
            "query_id": "q45",
            "query": "huffman coding lossless data compression",
            "category": "Algorithms",
            "judgments": {"54": 3, "78": 1}
        },
        {
            "query_id": "q46",
            "query": "b tree vs b+ tree database index",
            "category": "Data Structures",
            "judgments": {"112": 3, "113": 3, "130": 2}
        },
        {
            "query_id": "q47",
            "query": "fenwick tree binary indexed tree prefix sums",
            "category": "Data Structures",
            "judgments": {"115": 3, "114": 2}
        },
        {
            "query_id": "q48",
            "query": "disjoint set union find path compression",
            "category": "Data Structures",
            "judgments": {"71": 3, "120": 3, "43": 2}
        },
        {
            "query_id": "q49",
            "query": "skip list probabilistic search layers",
            "category": "Data Structures",
            "judgments": {"116": 3, "58": 1}
        },
        {
            "query_id": "q50",
            "query": "hyperloglog count distinct cardinality estimation",
            "category": "Data Structures",
            "judgments": {"119": 3, "118": 2}
        },

        # --- Operating Systems & Networks ---
        {
            "query_id": "q51",
            "query": "page replacement algorithms lru fifo clock",
            "category": "Operating Systems",
            "judgments": {"250": 3, "100": 2, "251": 2}
        },
        {
            "query_id": "q52",
            "query": "inter process communication shared memory pipes",
            "category": "Operating Systems",
            "judgments": {"252": 3, "253": 3, "90": 1}
        },
        {
            "query_id": "q53",
            "query": "linux kernel inodes and file system architecture",
            "category": "Operating Systems",
            "judgments": {"255": 3, "256": 2, "246": 2}
        },
        {
            "query_id": "q54",
            "query": "cgroups and namespaces container isolation",
            "category": "Operating Systems",
            "judgments": {"270": 3, "271": 3, "273": 2}
        },
        {
            "query_id": "q55",
            "query": "bgp border gateway protocol autonomous systems",
            "category": "Networking",
            "judgments": {"256": 3, "257": 2, "144": 1}
        },
        {
            "query_id": "q56",
            "query": "tcp 3-way handshake syn ack connection",
            "category": "Networking",
            "judgments": {"254": 3, "142": 2, "154": 2}
        },
        {
            "query_id": "q57",
            "query": "nat network address translation private public ip",
            "category": "Networking",
            "judgments": {"251": 3, "248": 2}
        },
        {
            "query_id": "q58",
            "query": "dhcp dynamic host configuration dora handshake",
            "category": "Networking",
            "judgments": {"250": 3, "148": 1}
        },
        {
            "query_id": "q59",
            "query": "http/2 multiplexing vs http/3 quic protocol",
            "category": "Networking",
            "judgments": {"252": 3, "144": 2, "180": 1}
        },
        {
            "query_id": "q60",
            "query": "reverse proxy nginx load balancing ssl termination",
            "category": "Networking",
            "judgments": {"273": 3, "262": 2, "180": 1}
        },

        # --- Databases & Software Engineering ---
        {
            "query_id": "q61",
            "query": "sql query optimizer execution plan join algorithms",
            "category": "Databases",
            "judgments": {"216": 3, "130": 2, "118": 1}
        },
        {
            "query_id": "q62",
            "query": "database normalization 1nf 2nf 3nf bcnf",
            "category": "Databases",
            "judgments": {"217": 3, "218": 3, "118": 1}
        },
        {
            "query_id": "q63",
            "query": "multi-version concurrency control mvcc postgresql",
            "category": "Databases",
            "judgments": {"221": 3, "220": 2, "136": 2}
        },
        {
            "query_id": "q64",
            "query": "write ahead logging wal crash recovery durability",
            "category": "Databases",
            "judgments": {"222": 3, "136": 2}
        },
        {
            "query_id": "q65",
            "query": "cap theorem consistency availability partition tolerance",
            "category": "Databases",
            "judgments": {"225": 3, "226": 2, "124": 1}
        },
        {
            "query_id": "q66",
            "query": "design patterns gang of four creational structural behavioral",
            "category": "Software Engineering",
            "judgments": {"278": 3, "279": 2, "280": 2}
        },
        {
            "query_id": "q67",
            "query": "observer pattern pub sub event listener",
            "category": "Software Engineering",
            "judgments": {"281": 3, "231": 2}
        },
        {
            "query_id": "q68",
            "query": "cqrs command query responsibility segregation event sourcing",
            "category": "Software Engineering",
            "judgments": {"232": 3, "233": 3, "192": 1}
        },
        {
            "query_id": "q69",
            "query": "circuit breaker pattern microservices resilience",
            "category": "Software Engineering",
            "judgments": {"235": 3, "192": 2}
        },
        {
            "query_id": "q70",
            "query": "kubernetes container orchestration pods deployments",
            "category": "Software Engineering",
            "judgments": {"246": 3, "245": 2, "196": 1}
        },

        # --- Programming Languages & Computer Architecture ---
        {
            "query_id": "q71",
            "query": "compilers lexer parser code generation pipeline",
            "category": "Programming Languages",
            "judgments": {"264": 3, "265": 3, "266": 2}
        },
        {
            "query_id": "q72",
            "query": "rust ownership borrow checker memory safety",
            "category": "Programming Languages",
            "judgments": {"270": 3, "172": 2}
        },
        {
            "query_id": "q73",
            "query": "python global interpreter lock gil cpython",
            "category": "Programming Languages",
            "judgments": {"272": 3, "90": 1}
        },
        {
            "query_id": "q74",
            "query": "javascript event loop microtask macrotask queue",
            "category": "Programming Languages",
            "judgments": {"274": 3, "34": 1}
        },
        {
            "query_id": "q75",
            "query": "go goroutines and channels csp concurrency",
            "category": "Programming Languages",
            "judgments": {"275": 3, "90": 1}
        },
        {
            "query_id": "q76",
            "query": "risc vs cisc instruction set architecture isa",
            "category": "Computer Architecture",
            "judgments": {"277": 3, "276": 2}
        },
        {
            "query_id": "q77",
            "query": "cpu 5 stage pipeline hazards instruction fetch decode",
            "category": "Computer Architecture",
            "judgments": {"278": 3, "279": 3}
        },
        {
            "query_id": "q78",
            "query": "l1 l2 l3 cpu cache hierarchy latencies",
            "category": "Computer Architecture",
            "judgments": {"281": 3, "282": 2}
        },
        {
            "query_id": "q79",
            "query": "mesi protocol cache coherence bus snooping",
            "category": "Computer Architecture",
            "judgments": {"282": 3, "281": 2}
        },
        {
            "query_id": "q80",
            "query": "out of order execution tomasulo algorithm reorder buffer",
            "category": "Computer Architecture",
            "judgments": {"283": 3, "278": 2}
        },
        {
            "query_id": "q81",
            "query": "simd single instruction multiple data avx vector processing",
            "category": "Computer Architecture",
            "judgments": {"284": 3, "285": 2}
        },
        {
            "query_id": "q82",
            "query": "numa non uniform memory access architecture",
            "category": "Computer Architecture",
            "judgments": {"287": 3, "100": 1}
        },
        {
            "query_id": "q83",
            "query": "speculative execution spectre meltdown side channel",
            "category": "Computer Architecture",
            "judgments": {"292": 3, "280": 2}
        },
        {
            "query_id": "q84",
            "query": "fpga vs asic hardware accelerator tpu",
            "category": "Computer Architecture",
            "judgments": {"294": 3, "295": 3}
        },
        {
            "query_id": "q85",
            "query": "raft consensus algorithm leader election log replication",
            "category": "Databases",
            "judgments": {"246": 3, "136": 1}
        }
    ]

    all_queries = orig_queries + new_queries

    # Save full 85 queries
    full_path = root_dir / "data" / "evaluation_queries_phase16.json"
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(all_queries, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(all_queries)} total evaluation queries in {full_path}")

    # Deterministic split: seed=42, 70% tuning (~60 queries), 30% holdout (~25 queries)
    random.seed(42)
    shuffled = list(all_queries)
    random.shuffle(shuffled)

    num_tuning = int(len(shuffled) * 0.70)  # 59 tuning
    tuning_set = sorted(shuffled[:num_tuning], key=lambda x: int(x["query_id"].replace("q", "")))
    holdout_set = sorted(shuffled[num_tuning:], key=lambda x: int(x["query_id"].replace("q", "")))

    tuning_path = root_dir / "data" / "phase_16_tuning_queries.json"
    holdout_path = root_dir / "data" / "phase_16_holdout_queries.json"

    with open(tuning_path, "w", encoding="utf-8") as f:
        json.dump(tuning_set, f, indent=2, ensure_ascii=False)

    with open(holdout_path, "w", encoding="utf-8") as f:
        json.dump(holdout_set, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(tuning_set)} tuning queries to {tuning_path}")
    print(f"Saved {len(holdout_set)} holdout queries to {holdout_path}")

if __name__ == "__main__":
    generate_phase16_queries()
