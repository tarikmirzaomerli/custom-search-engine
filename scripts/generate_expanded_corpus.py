import json
from pathlib import Path

# Additional 261 documents to reach 300 total documents (39 existing + 261 new = 300)
EXPANDED_DOCUMENTS = [
    # --- ALGORITHMS (~43 new, total 50) ---
    {
        "title": "A* Search Algorithm",
        "content": "A* search algorithm is an informed pathfinding and graph traversal algorithm. It uses a heuristic function f(n) = g(n) + h(n) where g(n) is the cost from start to node n, and h(n) is the estimated cost from n to goal. When the heuristic is admissible and consistent, A* guarantees finding the optimal shortest path.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "pathfinding", "heuristic", "a_star", "shortest_path"]}
    },
    {
        "title": "Bellman-Ford Algorithm",
        "content": "Bellman-Ford computes single-source shortest paths in a weighted digraph, even with negative edge weights. Unlike Dijkstra algorithm, Bellman-Ford can detect negative cycles. It relaxes all edges V-1 times, leading to a time complexity of O(V * E).",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "shortest_path", "bellman_ford", "negative_weights"]}
    },
    {
        "title": "Floyd-Warshall All-Pairs Shortest Path",
        "content": "Floyd-Warshall is a dynamic programming algorithm for finding shortest paths between all pairs of vertices in a weighted graph. It handles positive and negative edge weights (without negative cycles) by comparing all possible paths through intermediate vertices, running in O(V^3) time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "all_pairs", "floyd_warshall", "dynamic_programming"]}
    },
    {
        "title": "Kruskal Minimum Spanning Tree Algorithm",
        "content": "Kruskal algorithm finds a minimum spanning tree (MST) for a connected weighted undirected graph. It sorts all edges by weight and uses a Disjoint Set Union (DSU) or Union-Find structure to greedily add the lowest-weight edge that does not form a cycle, operating in O(E log E) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["graph", "minimum_spanning_tree", "kruskal", "greedy", "union_find"]}
    },
    {
        "title": "Prim Minimum Spanning Tree Algorithm",
        "content": "Prim algorithm is a greedy graph algorithm that builds a Minimum Spanning Tree by starting from an arbitrary vertex and growing the tree one edge at a time, selecting the minimum weight edge connecting a visited vertex to an unvisited vertex using a min-priority queue in O(E log V) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["graph", "minimum_spanning_tree", "prim", "greedy", "priority_queue"]}
    },
    {
        "title": "Knuth-Morris-Pratt (KMP) Pattern Matching",
        "content": "Knuth-Morris-Pratt (KMP) is a string searching algorithm that searches for occurrences of a pattern within a text. It uses a partial match table (LPS prefix array) to avoid re-examining characters that matched previously, achieving linear O(N + M) search time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["string", "pattern_matching", "kmp", "lps_array", "linear_time"]}
    },
    {
        "title": "Rabin-Karp String Search Algorithm",
        "content": "Rabin-Karp is a string searching algorithm that uses rolling hash functions to find match instances of a pattern string in a text. It calculates hash values for substring windows of length M. When hashes match, it performs a character check to handle hash collisions, yielding O(N + M) average time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["string", "pattern_matching", "rabin_karp", "rolling_hash"]}
    },
    {
        "title": "Heap Sort Algorithm",
        "content": "Heap sort is a comparison-based sorting algorithm that uses a Binary Heap data structure. It builds a Max-Heap from the input array, then repeatedly swaps the root (maximum element) with the last element and heapifies the reduced heap. Heap sort operates in O(N log N) time and O(1) in-place auxiliary space.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["sorting", "heap_sort", "binary_heap", "in_place"]}
    },
    {
        "title": "Counting Sort Non-Comparison Sort",
        "content": "Counting sort is an integer sorting algorithm that operates by counting the number of objects having each distinct key value. It uses arithmetic on those counts to determine the positions of each key in the output sequence. It runs in O(N + K) time, where K is the range of non-negative key values.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["sorting", "counting_sort", "non_comparison", "linear_time"]}
    },
    {
        "title": "Radix Sort Algorithm",
        "content": "Radix sort is a non-comparison sorting algorithm that sorts data with integer keys by grouping keys by individual digits sharing the same position and value (LSD or MSD). Using Counting Sort as a stable sub-routine for each digit position, Radix sort runs in O(d * (N + K)) time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["sorting", "radix_sort", "non_comparison", "stable"]}
    },
    {
        "title": "Topological Sort Directed Acyclic Graph",
        "content": "Topological sort orders the vertices of a Directed Acyclic Graph (DAG) linearly such that for every directed edge (u, v), vertex u comes before v. It is commonly implemented using Kahn's algorithm (indegree queue) or DFS with a stack, running in O(V + E) time for task scheduling and build systems.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["graph", "topological_sort", "dag", "kahn_algorithm", "dependency"]}
    },
    {
        "title": "Tarjan Strongly Connected Components Algorithm",
        "content": "Tarjan algorithm finds all Strongly Connected Components (SCCs) in a directed graph using a single Depth First Search traversal. It maintains low-link values and a stack of unassigned vertices to identify subgraphs where every vertex is reachable from every other vertex in O(V + E) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "tarjan", "scc", "dfs", "strongly_connected"]}
    },
    {
        "title": "Kosaraju Strongly Connected Components",
        "content": "Kosaraju algorithm computes strongly connected components of a directed graph using two DFS passes. The first pass computes finishing times on the original graph; the second pass performs DFS on the transposed (reversed) graph in order of decreasing finishing times, operating in O(V + E) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "kosaraju", "scc", "dfs", "transpose"]}
    },
    {
        "title": "Ford-Fulkerson Maximum Flow Method",
        "content": "Ford-Fulkerson method computes the maximum flow in a flow network. It repeatedly finds augmenting paths from source to sink in the residual graph using DFS or BFS (Edmonds-Karp variant) and increases flow along the path until no further augmenting paths exist, governed by the Max-Flow Min-Cut Theorem.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "max_flow", "ford_fulkerson", "augmenting_path", "residual_graph"]}
    },
    {
        "title": "Huffman Coding Data Compression Algorithm",
        "content": "Huffman coding is a lossless data compression algorithm. It builds a binary frequency tree where high-frequency characters receive shorter variable-length prefix codes and low-frequency characters receive longer codes. A min-heap priority queue constructs the optimal Huffman prefix tree in O(N log N) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["compression", "huffman_coding", "greedy", "prefix_tree", "min_heap"]}
    },
    {
        "title": "Backtracking Algorithmic Technique",
        "content": "Backtracking is an algorithmic technique for solving problems incrementally by trying out options and abandoning (backtracking from) a candidate solution as soon as it determines the candidate cannot yield a valid solution. Examples include N-Queens, Sudoku solving, and Subset Sum.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["backtracking", "recursion", "n_queens", "sudoku", "search_space"]}
    },
    {
        "title": "Greedy Choice Property and Algorithm Design",
        "content": "Greedy algorithms make locally optimal choices at each step with the hope of finding a global optimum. They require the problem to exhibit Greedy Choice Property and Optimal Substructure. Examples include Fractional Knapsack, Huffman Coding, and Prim/Kruskal MST algorithms.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["greedy", "local_optimum", "optimization", "algorithm_design"]}
    },
    {
        "title": "Branch and Bound Algorithmic Paradigm",
        "content": "Branch and Bound is a state-space search algorithm design paradigm used for discrete and combinatorial optimization problems. It systematically enumerates candidate solutions using a state search tree, maintaining upper/lower bounds to prune suboptimal subtrees from exploration.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["optimization", "branch_and_bound", "pruning", "search_tree"]}
    },
    {
        "title": "Fast Fourier Transform (FFT) Polynomial Multiplication",
        "content": "Fast Fourier Transform (FFT) is an efficient algorithm to compute the Discrete Fourier Transform (DFT) and its inverse. Using a divide-and-conquer strategy over complex roots of unity (Cooley-Tukey algorithm), FFT reduces polynomial multiplication complexity from O(N^2) to O(N log N).",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["fft", "fourier_transform", "polynomial", "divide_and_conquer", "complex_numbers"]}
    },
    {
        "title": "Floyd Cycle Detection Tortoise and Hare",
        "content": "Floyd Cycle Detection (Tortoise and Hare) is a pointer algorithm that uses two pointers moving through a sequence or linked list at different speeds (slow moves 1 step, fast moves 2 steps). If a cycle exists, the fast pointer eventually meets the slow pointer in O(N) time and O(1) space.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["pointers", "cycle_detection", "linked_list", "floyd", "constant_space"]}
    },
    {
        "title": "Boyer-Moore Majority Vote Algorithm",
        "content": "Boyer-Moore Majority Vote algorithm finds the majority element in a sequence of values that appears more than N/2 times. Using a counter and element candidate, it processes the sequence in a single pass O(N) time and O(1) extra space without sorting or hash maps.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["boyer_moore", "majority_element", "linear_time", "constant_space"]}
    },
    {
        "title": "Kadane Algorithm Maximum Subarray Sum",
        "content": "Kadane algorithm finds the contiguous subarray within a one-dimensional array of numbers which has the largest sum. It tracks the maximum subarray sum ending at the current index, resetting to current element if negative, yielding a linear O(N) dynamic programming solution.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["kadane", "maximum_subarray", "dynamic_programming", "linear_time"]}
    },
    {
        "title": "Sliding Window Pattern Algorithmic Technique",
        "content": "Sliding Window is an algorithmic technique used to perform operations on a specific window size of an array or linked list, such as finding the longest substring without repeating characters. It converts nested loops O(N^2) into linear O(N) time by moving window bounds.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["sliding_window", "two_pointers", "array", "string", "linear_time"]}
    },
    {
        "title": "Two Pointers Technique in Array Searching",
        "content": "The Two Pointers technique involves placing two pointers at different positions in an array or linked list (e.g., start and end) and advancing them towards each other based on conditions. It is widely used to solve Two-Sum on sorted arrays, container with most water, and palindrome checks in O(N) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["two_pointers", "array", "sorted_array", "linear_time"]}
    },
    {
        "title": "Binary Exponentiation Fast Power",
        "content": "Binary Exponentiation (Fast Power algorithm) calculates a^b in O(log b) time. By observing that a^b = (a^(b/2))^2 for even b and a * a^(b-1) for odd b, it repeatedly squares the base and halves the exponent, drastically speeding up modular arithmetic calculations.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["math", "binary_exponentiation", "fast_power", "logarithmic", "modular"]}
    },
    {
        "title": "Euclidean Algorithm Greatest Common Divisor",
        "content": "The Euclidean algorithm computes the Greatest Common Divisor (GCD) of two integers a and b. It relies on the principle that gcd(a, b) = gcd(b, a mod b) until b becomes 0, executing in O(log(min(a, b))) logarithmic time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["math", "gcd", "euclidean_algorithm", "modulo", "logarithmic"]}
    },
    {
        "title": "Sieve of Eratosthenes Prime Number Generator",
        "content": "Sieve of Eratosthenes is an ancient, highly efficient algorithm for finding all prime numbers up to a given limit N. It iteratively marks the multiples of each prime as composite starting from 2, executing in O(N log log N) time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["math", "primes", "sieve_of_eratosthenes", "number_theory"]}
    },
    {
        "title": "Reservoir Sampling Random Selection",
        "content": "Reservoir Sampling is a family of randomized algorithms for choosing a simple random sample of k items from a stream of N items, where N is unknown or very large. It maintains a reservoir of size k and replaces elements with probability k/i at step i, guaranteeing equal probability for all items.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["probability", "reservoir_sampling", "streaming_data", "randomized"]}
    },
    {
        "title": "Fisher-Yates Array Shuffle Algorithm",
        "content": "Fisher-Yates (Knuth) shuffle generates a random permutation of a finite array. It iterates through the array from end to start, swapping each element with a randomly chosen element at or before its current index, achieving unbiased O(N) time and O(1) space shuffling.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["randomized", "shuffle", "fisher_yates", "array", "permutation"]}
    },
    {
        "title": "Convex Hull Graham Scan Geometry Algorithm",
        "content": "Graham Scan is an algorithm for computing the convex hull of a finite set of 2D points. It sorts points by polar angle relative to the bottom-most point and uses a stack to maintain convex turns, running in O(N log N) time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["geometry", "convex_hull", "graham_scan", "stack", "sorting"]}
    },
    {
        "title": "Monotonic Stack Data Structure Pattern",
        "content": "A Monotonic Stack is a stack whose elements are always strictly increasing or decreasing. It is used in algorithms to solve Next Greater Element, Daily Temperatures, and Largest Rectangle in Histogram problems in linear O(N) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["monotonic_stack", "stack", "next_greater_element", "linear_time"]}
    },
    {
        "title": "Disjoint Set Union (DSU) Union-Find",
        "content": "Disjoint Set Union (DSU), or Union-Find, tracks a set of elements partitioned into disjoint subsets. With Path Compression and Union by Rank heuristics, operations find(x) and union(x, y) run in nearly constant inverse Ackermann O(alpha(N)) amortized time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["dsu", "union_find", "path_compression", "disjoint_sets", "graph"]}
    },
    {
        "title": "Aho-Corasick Multi-Pattern Automaton",
        "content": "Aho-Corasick is a string-searching algorithm that locates all occurrences of a finite set of keywords within an input text simultaneously. It constructs a trie with suffix failure links, functioning as a deterministic finite automaton in O(N + M + Z) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["string", "aho_corasick", "trie", "automaton", "multi_pattern"]}
    },
    {
        "title": "Manacher Algorithm Longest Palindromic Substring",
        "content": "Manacher algorithm finds the longest palindromic substring in a string in linear O(N) time. It avoids redundant comparisons by reusing palindrome radius symmetry properties around previous centers.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["string", "palindrome", "manacher", "linear_time"]}
    },
    {
        "title": "Z-Algorithm Pattern Matching String Search",
        "content": "The Z-algorithm processes a string of length N to compute the Z-array, where Z[i] is the length of the longest substring starting from s[i] that is also a prefix of s. It performs exact pattern matching in linear O(N + M) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["string", "z_algorithm", "pattern_matching", "linear_time"]}
    },
    {
        "title": "Biconnected Components and Cut Vertices",
        "content": "Cut Vertices (Articulation Points) and Bridges are vertices/edges whose removal increases the number of connected components in a graph. Using DFS discovery times and low-link values (Tarjan technique), they are identified in O(V + E) time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "cut_vertices", "articulation_points", "bridges", "dfs"]}
    },
    {
        "title": "Edmonds Blossom Algorithm Maximum Matching",
        "content": "Edmonds Blossom algorithm finds a maximum matching in general graphs (including non-bipartite graphs). It contracts odd cycles (blossoms) along augmenting paths into single pseudo-vertices, running in O(V^2 * E) polynomial time.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "maximum_matching", "edmonds_blossom", "general_graph"]}
    },
    {
        "title": "Hopcroft-Karp Bipartite Matching Algorithm",
        "content": "Hopcroft-Karp algorithm calculates maximum cardinality matchings in bipartite graphs. It uses BFS to find multiple vertex-disjoint shortest augmenting paths simultaneously in each phase, running in O(E * sqrt(V)) time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["graph", "bipartite_matching", "hopcroft_karp", "augmenting_path"]}
    },
    {
        "title": "Matrix Chain Multiplication Dynamic Programming",
        "content": "Matrix Chain Multiplication is an optimization problem to find the most efficient way to multiply a sequence of matrices. The goal is to minimize scalar multiplications using dynamic programming, running in O(N^3) time complexity.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["dynamic_programming", "matrix_chain", "optimization", "matrices"]}
    },
    {
        "title": "Longest Common Subsequence (LCS)",
        "content": "Longest Common Subsequence (LCS) finds the longest subsequence present in two sequences in the same relative order. Using a 2D dynamic programming table, LCS runs in O(M * N) time and is foundational for diff tools and version control systems.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["dynamic_programming", "lcs", "subsequence", "diff_tool"]}
    },
    {
        "title": "0/1 Knapsack Problem Dynamic Programming",
        "content": "The 0/1 Knapsack problem determines the items to include in a collection such that the total weight does not exceed a limit and the total value is maximized. It is solved in O(N * W) pseudo-polynomial time using dynamic programming.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["dynamic_programming", "knapsack", "optimization", "np_complete"]}
    },
    {
        "title": "Levenshtein Edit Distance Algorithm",
        "content": "Levenshtein Edit Distance calculates the minimum number of single-character insertions, deletions, or substitutions required to transform one string into another. Using a dynamic programming grid, it runs in O(M * N) time and powers spell checkers.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["string", "edit_distance", "levenshtein", "dynamic_programming", "spell_checker"]}
    },
    {
        "title": "Minimax Algorithm with Alpha-Beta Pruning",
        "content": "Minimax is a decision-making algorithm used in two-player zero-sum games (like Chess or Tic-Tac-Toe). Alpha-Beta pruning optimizes Minimax by skipping branches that cannot influence the final decision, dramatically cutting the search tree.",
        "category": "Algorithms",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["game_theory", "minimax", "alpha_beta_pruning", "game_tree", "ai"]}
    },

    # --- DATA STRUCTURES (~33 new, total 40) ---
    {
        "title": "Doubly Linked List Data Structure",
        "content": "A Doubly Linked List is a linear collection of nodes where each node contains data and two pointers: one pointing to the next node and one pointing to the previous node. This enables bidirectional traversal and O(1) deletion when a node reference is given.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["linked_list", "doubly_linked_list", "pointers", "bidirectional"]}
    },
    {
        "title": "Circular Queue and Ring Buffer",
        "content": "A Circular Queue (Ring Buffer) is a linear data structure that uses a single fixed-size buffer as if it were connected end-to-end. It manages front and rear pointers with modulo arithmetic, avoiding memory shifts in Producer-Consumer models.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["queue", "circular_queue", "ring_buffer", "producer_consumer"]}
    },
    {
        "title": "Stack Data Structure LIFO",
        "content": "A Stack is a linear, Last-In First-Out (LIFO) data structure. Standard operations are Push (add element), Pop (remove top element), and Peek (examine top). Stacks power function call stacks, expression evaluation, and undo operations in text editors.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["stack", "lifo", "push_pop", "call_stack"]}
    },
    {
        "title": "Queue Data Structure FIFO",
        "content": "A Queue is a linear, First-In First-Out (FIFO) data structure. Primary operations are Enqueue (add to rear) and Dequeue (remove from front). Queues are fundamental to BFS graph traversals, job scheduling, and asynchronous message passing.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["queue", "fifo", "enqueue_dequeue", "messaging"]}
    },
    {
        "title": "Deque Double-Ended Queue",
        "content": "A Deque (Double-Ended Queue) is a sequence container that allows fast insertion and deletion at both its front and back ends in O(1) constant time. It combines features of both stacks and queues, powering sliding window maximum algorithms.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["deque", "queue", "double_ended", "constant_time"]}
    },
    {
        "title": "AVL Tree Height-Balanced BST",
        "content": "An AVL Tree is a self-balancing binary search tree where the height difference (balance factor) between left and right subtrees for any node is at most 1. Rebalancing is achieved via single or double tree rotations during insertion/deletion in O(log N) time.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "avl_tree", "self_balancing", "rotations", "logarithmic"]}
    },
    {
        "title": "B-Tree Database Index Structure",
        "content": "A B-Tree is a self-balancing search tree designed to work efficiently on secondary storage devices like hard drives and SSDs. Nodes can have multiple keys and children, minimizing disk I/O reads by maintaining a broad branching factor.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "b_tree", "database_index", "disk_io", "multiway_tree"]}
    },
    {
        "title": "B+ Tree Disk Data Indexing",
        "content": "A B+ Tree is an extension of a B-Tree where all data values are stored exclusively in leaf nodes, and internal nodes store only routing keys. Leaf nodes are linked together sequentially, enabling ultra-fast range queries in relational databases.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "b_plus_tree", "database_index", "range_query", "leaf_nodes"]}
    },
    {
        "title": "Segment Tree Range Query Structure",
        "content": "A Segment Tree is a tree data structure used for storing information about intervals or segments. It allows querying range sums, range minimums (RMQ), and updating array elements in O(log N) time, building from the ground up in O(N) space.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "segment_tree", "range_query", "rmq", "logarithmic"]}
    },
    {
        "title": "Fenwick Tree Binary Indexed Tree (BIT)",
        "content": "A Fenwick Tree, or Binary Indexed Tree (BIT), is a compact data structure that can efficiently update elements and calculate prefix sums in a table of numbers in O(log N) time using bitwise least significant bit operations (x & -x).",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "fenwick_tree", "bit", "prefix_sum", "bitwise"]}
    },
    {
        "title": "Skip List Probabilistic Search Structure",
        "content": "A Skip List is a probabilistic data structure that allows fast search, insertion, and deletion within an ordered sequence of elements. It consists of multiple parallel linked list layers with random height promotion, yielding O(log N) expected time.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["skip_list", "probabilistic", "linked_list", "logarithmic", "concurrent"]}
    },
    {
        "title": "Bloom Filter Probabilistic Set Membership",
        "content": "A Bloom Filter is a space-efficient probabilistic data structure used to test whether an element is a member of a set. False positive matches are possible, but false negatives are impossible. It uses a bit array and multiple hash functions.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["probabilistic", "bloom_filter", "hash", "set_membership", "space_efficient"]}
    },
    {
        "title": "Count-Min Sketch Streaming Data Structure",
        "content": "Count-Min Sketch is a probabilistic data structure that serves as a frequency table of events in a stream of data. It uses a 2D array of depth d and width w with multiple hash functions to estimate event frequencies in sub-linear space.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["probabilistic", "count_min_sketch", "streaming", "frequency"]}
    },
    {
        "title": "HyperLogLog Cardinality Estimation",
        "content": "HyperLogLog (HLL) is an algorithm and data structure for the count-distinct problem, estimating the cardinality of a multiset containing billions of unique items using only a few kilobytes of memory based on leading zero counts in hashed values.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["probabilistic", "hyperloglog", "cardinality", "count_distinct", "redis"]}
    },
    {
        "title": "Disjoint Set Union (DSU) Structure",
        "content": "Disjoint Set Union (DSU) manages partitions of elements into non-overlapping sets. It supports Union and Find operations, optimized with path compression and rank heuristics to achieve amortized O(alpha(N)) nearly constant execution time.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["data_structures", "dsu", "union_find", "sets"]}
    },
    {
        "title": "Graph Adjacency Matrix Representation",
        "content": "An Adjacency Matrix is a 2D square V x V matrix used to represent a finite graph. Matrix entry (i, j) indicates whether an edge exists between vertex i and vertex j. Edge lookup is instantaneous O(1), but memory consumption is O(V^2).",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["graph", "adjacency_matrix", "2d_array", "vertex"]}
    },
    {
        "title": "Graph Adjacency List Representation",
        "content": "An Adjacency List represents a graph as an array or map of linked lists/vectors. Each vertex stores a list of its adjacent neighbor vertices. Space complexity is efficient at O(V + E), making it ideal for sparse graphs.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["graph", "adjacency_list", "linked_list", "sparse_graph"]}
    },
    {
        "title": "Treap Randomized Binary Search Tree",
        "content": "A Treap (Tree + Heap) is a randomized binary search tree where each node maintains a search key and a randomly assigned priority. It satisfies BST property on keys and Heap property on priorities, maintaining O(log N) expected balance.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "treap", "randomized", "bst", "heap"]}
    },
    {
        "title": "Splay Tree Self-Adjusting BST",
        "content": "A Splay Tree is a self-adjusting binary search tree with the additional property that recently accessed elements are quickly accessed again. Every operation performs a splay step (zig, zig-zig, or zig-zag rotations) moving the node to root in O(log N) amortized time.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "splay_tree", "self_adjusting", "amortized", "cache"]}
    },
    {
        "title": "Suffix Tree String Processing Structure",
        "content": "A Suffix Tree is a compressed trie containing all the suffixes of a given text. It enables solving complex string problems like substring lookup, longest repeated substring, and longest common substring in linear O(N) time via Ukkonen algorithm.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "suffix_tree", "string_processing", "ukkonen", "trie"]}
    },
    {
        "title": "Suffix Array Compact String Index",
        "content": "A Suffix Array is a sorted array of all suffixes of a string. Combined with a Longest Common Prefix (LCP) array, it provides space-efficient string matching capabilities similar to Suffix Trees using O(N) integer space.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["string", "suffix_array", "lcp_array", "indexing"]}
    },
    {
        "title": "Sparse Table Range Minimum Query (RMQ)",
        "content": "A Sparse Table is a static data structure that allows answering Range Minimum Queries (RMQ) in constant O(1) time after O(N log N) preprocessing. It works on idempotent functions like minimum, maximum, and GCD.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["sparse_table", "rmq", "range_query", "constant_time"]}
    },
    {
        "title": "KD-Tree Multi-Dimensional Spatial Tree",
        "content": "A K-Dimensional Tree (KD-Tree) is a space-partitioning data structure for organizing points in a K-dimensional space. KD-Trees are useful for multi-dimensional range searches and nearest neighbor (KNN) spatial queries.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "kd_tree", "spatial", "nearest_neighbor", "geometry"]}
    },
    {
        "title": "R-Tree Spatial Indexing Structure",
        "content": "An R-Tree is a tree data structure used for spatial access methods, indexing multi-dimensional information such as geographical coordinates, bounding boxes, or polygons. It groups nearby spatial objects into minimum bounding rectangles.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tree", "r_tree", "spatial_index", "gis", "bounding_box"]}
    },
    {
        "title": "Quadtree Spatial Partitioning Tree",
        "content": "A Quadtree is a tree data structure in which each internal node has exactly four children. Quadtrees are most often used to partition a two-dimensional space by recursively subdividing it into four quadrants for collision detection and image compression.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["tree", "quadtree", "2d_space", "collision_detection", "image_processing"]}
    },
    {
        "title": "Fibonacci Heap Priority Queue Structure",
        "content": "A Fibonacci Heap is a priority queue data structure consisting of a collection of heap-ordered trees. It offers amortized constant time O(1) for decrease-key and insert operations, optimizing Dijkstra shortest path to O(E + V log V).",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["heap", "fibonacci_heap", "priority_queue", "decrease_key", "amortized"]}
    },
    {
        "title": "Brodal Queue Worst-Case Priority Queue",
        "content": "A Brodal Queue is a heap variant that achieves optimal worst-case (not just amortized) time complexities for priority queue operations, including O(1) worst-case insertion, decrease-key, and find-min, and O(log N) delete-min.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["heap", "brodal_queue", "priority_queue", "worst_case"]}
    },
    {
        "title": "Matrix Data Representation",
        "content": "A Matrix is a two-dimensional rectangular array of numbers, symbols, or expressions arranged in rows and columns. Matrices represent linear transformations, graph adjacencies, and dynamic programming state spaces.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["matrix", "2d_array", "linear_algebra", "data_representation"]}
    },
    {
        "title": "Sparse Matrix Compressed Storage",
        "content": "A Sparse Matrix is a matrix in which most of the elements are zero. Storing sparse matrices using Compressed Sparse Row (CSR) or Compressed Sparse Column (CSC) formats saves memory by recording only non-zero values and their indices.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["sparse_matrix", "csr", "csc", "memory_optimization"]}
    },
    {
        "title": "Persistent Data Structure Concept",
        "content": "A Persistent Data Structure always preserves previous versions of itself when modified. Fully persistent structures allow read and write access to all past versions, often implemented using node copying or path copying functional paradigms.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["persistent_data_structure", "immutability", "versioning", "functional"]}
    },
    {
        "title": "Roaring Bitmap High Performance Bitset",
        "content": "Roaring Bitmaps are compressed bitsets that provide high performance set operations (AND, OR, XOR). They divide 32-bit integer keys into chunks, selecting array, bitset, or run-length encoding containers based on density.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["roaring_bitmap", "bitset", "compression", "set_operations"]}
    },
    {
        "title": "LSM Tree Log-Structured Merge-Tree",
        "content": "A Log-Structured Merge-Tree (LSM Tree) is a data structure designed for high write throughput on storage systems. It appends writes to an in-memory MemTable (SSTable flush) and performs background compaction merges (used in RocksDB and Cassandra).",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["lsm_tree", "sstable", "memtable", "rocksdb", "write_heavy"]}
    },
    {
        "title": "Radix Tree Compact Trie",
        "content": "A Radix Tree (Patricia Trie) is a space-optimized trie data structure where nodes with single child edges are merged into a single branch, reducing tree height and saving memory in IP routing tables and Linux kernel page caches.",
        "category": "Data Structures",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["tree", "radix_tree", "patricia_trie", "ip_routing", "kernel"]}
    },

    # --- OPERATING SYSTEMS (~35 new, total 40) ---
    {
        "title": "Operating System Kernel Architecture",
        "content": "The kernel is the core component of an operating system that manages system resources and hardware communications. Monolithic kernels (Linux) execute all system services in kernel space, whereas Microkernels (Mach) move services like drivers to user space.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["kernel", "monolithic", "microkernel", "operating_systems"]}
    },
    {
        "title": "Interrupt Handling and System Calls",
        "content": "Interrupts are signals sent by hardware or software alerting the CPU to an event needing immediate attention. System calls (sys_enter) transition execution from unprivileged User Mode to privileged Kernel Mode via software trap interrupts.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["interrupts", "system_calls", "kernel_mode", "user_mode", "trap"]}
    },
    {
        "title": "Context Switching Mechanism",
        "content": "A Context Switch is the procedure of saving the execution state (CPU registers, program counter, stack pointer) of an active process or thread and restoring the saved state of another, allowing multithreading and preemptive multitasking.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["context_switch", "cpu_registers", "multitasking", "preemption"]}
    },
    {
        "title": "Page Fault Handling Mechanism",
        "content": "A Page Fault exception occurs when a program attempts to access a memory page that is mapped into virtual address space but not currently loaded into physical RAM frame. The OS MMU traps the fault, fetches the page from swap disk, updates page table, and resumes execution.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["page_fault", "mmu", "virtual_memory", "paging", "swap"]}
    },
    {
        "title": "Page Replacement Algorithms (LRU, FIFO, Clock)",
        "content": "When a page fault occurs and no physical memory frame is free, a page replacement algorithm selects a page to evict. Common policies include Least Recently Used (LRU), First-In First-Out (FIFO), and Second Chance Clock algorithm.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["page_replacement", "lru", "fifo", "clock_algorithm", "virtual_memory"]}
    },
    {
        "title": "Thrashing and Working Set Model",
        "content": "Thrashing occurs when an operating system spends more time swapping pages in and out of memory than executing actual process instructions. It happens when total working set sizes of active processes exceed available physical RAM.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["thrashing", "working_set", "virtual_memory", "paging", "swapping"]}
    },
    {
        "title": "Inter-Process Communication (IPC) Mechanisms",
        "content": "Inter-Process Communication (IPC) allows separate processes to exchange data and state synchronization signals. Primary IPC mechanisms in Unix/Linux include Pipes, Named Pipes (FIFO), Shared Memory, Message Queues, and Unix Domain Sockets.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["ipc", "shared_memory", "pipes", "message_queues", "sockets"]}
    },
    {
        "title": "Shared Memory IPC Synchronization",
        "content": "Shared Memory is the fastest Inter-Process Communication mechanism because processes read and write to the same mapped physical RAM region directly without kernel copying overhead. Mutexes or semaphores synchronize access to avoid race conditions.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["shared_memory", "ipc", "synchronization", "ram", "performance"]}
    },
    {
        "title": "Banker Algorithm Deadlock Avoidance",
        "content": "Banker algorithm is a deadlock avoidance algorithm developed by Edsger Dijkstra. It tests for safety by simulating the allocation for predetermined maximum possible amounts of all resources, refusing requests that lead to unsafe states.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["banker_algorithm", "deadlock_avoidance", "safe_state", "dijkstra"]}
    },
    {
        "title": "File System Architecture and Inodes",
        "content": "Operating system file systems organize data storage into files and directories. In Unix file systems (ext4), an Inode (index node) is a data structure storing file metadata (permissions, ownership, size, block pointers) excluding filename.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["file_system", "inode", "unix", "ext4", "storage"]}
    },
    {
        "title": "Journaling File Systems",
        "content": "A Journaling File System (e.g., ext4, NTFS) maintains a dedicated log (journal) of changes before writing them to the main file system storage. This ensures crash consistency, allowing rapid recovery without running exhaustive disk scans (fsck).",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["file_system", "journaling", "ext4", "ntfs", "crash_recovery"]}
    },
    {
        "title": "Virtual File System (VFS) Abstraction Layer",
        "content": "The Virtual File System (VFS) is a software kernel abstraction layer that allows client applications to access different concrete file systems (ext4, FAT32, NFS) uniformly via standard POSIX system calls (open, read, write).",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["vfs", "file_system", "kernel", "abstraction", "posix"]}
    },
    {
        "title": "Disk I/O Scheduling Algorithms",
        "content": "Disk I/O schedulers manage the queue of block I/O requests to secondary storage devices. Algorithms like SCAN (Elevator), C-SCAN, and Deadline Scheduler reorganize I/O requests to minimize disk arm seek movement and latency.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["disk_scheduling", "scan", "elevator", "io", "block_device"]}
    },
    {
        "title": "Direct Memory Access (DMA) Controller",
        "content": "Direct Memory Access (DMA) allows hardware subsystems (network cards, disk controllers) to access main system RAM independently of the CPU, transferring high-speed data blocks without burdening CPU registers with byte-by-byte copies.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["dma", "hardware", "ram", "cpu_offload", "controllers"]}
    },
    {
        "title": "Spinlock Kernel Synchronization Primitive",
        "content": "A Spinlock is a lock where a thread waiting to acquire it continuously loops ('spins') checking lock availability in a tight loop. Spinlocks avoid thread context switch overhead, making them ideal for short critical sections in multiprocessor kernel code.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["spinlock", "synchronization", "kernel", "multiprocessing", "busy_waiting"]}
    },
    {
        "title": "Read-Copy-Update (RCU) Kernel Synchronization",
        "content": "Read-Copy-Update (RCU) is a synchronization mechanism used in the Linux kernel that allows read operations to occur concurrently with write operations without lock contention. Writers copy data, update the copy, and defer freeing old memory.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["rcu", "linux_kernel", "synchronization", "lock_free", "concurrency"]}
    },
    {
        "title": "User Mode vs Kernel Mode Protection",
        "content": "Modern CPUs use privilege rings to isolate system operations. Ring 3 (User Mode) restricts applications from accessing hardware or memory belonging to other processes. Ring 0 (Kernel Mode) grants execution of all CPU instructions.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["privilege_rings", "user_mode", "kernel_mode", "security", "protection"]}
    },
    {
        "title": "Memory Mapped I/O (MMIO)",
        "content": "Memory-Mapped I/O (MMIO) maps device control registers and memory buffers into the CPU physical address space. Standard memory load/store instructions directly read or write to hardware peripheral devices.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["mmio", "hardware", "peripherals", "address_space"]}
    },
    {
        "title": "Process States and Lifecycle Transitions",
        "content": "In operating systems, a process transitions through defined lifecycle states: Created (New), Ready, Running, Waiting (Blocked), and Terminated (Zombie). The OS scheduler manages state queues based on CPU events and I/O interrupts.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["process_state", "ready_queue", "scheduler", "lifecycle"]}
    },
    {
        "title": "POSIX Threads (pthreads) Multithreading API",
        "content": "POSIX Threads (pthreads) is C language execution model standard for thread management. It defines API primitives for creating threads (pthread_create), joining (pthread_join), mutex locking (pthread_mutex_lock), and condition variables.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["pthreads", "posix", "multithreading", "c_language", "concurrency"]}
    },
    {
        "title": "Memory Fragmentation Internal and External",
        "content": "Memory fragmentation occurs when allocated memory cannot be used effectively. Internal fragmentation occurs when fixed-size blocks leave allocated unused space inside frames. External fragmentation happens when free total space is broken into small isolated fragments.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["memory_management", "fragmentation", "paging", "allocation"]}
    },
    {
        "title": "Buddy Allocator Memory Allocation",
        "content": "The Buddy Allocator is a memory allocation algorithm that divides memory into blocks of power-of-two sizes. When a block is freed, it recombines with its adjacent 'buddy' block of equal size to minimize external memory fragmentation.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["buddy_allocator", "memory_management", "kernel", "power_of_two"]}
    },
    {
        "title": "Slab Allocator Linux Kernel Memory",
        "content": "The Slab Allocator is a kernel memory management mechanism that eliminates internal fragmentation caused by frequent allocation and deallocation of kernel objects (inodes, process descriptors) by maintaining pre-allocated object caches.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["slab_allocator", "linux_kernel", "cache", "object_allocation"]}
    },
    {
        "title": "Out-Of-Memory (OOM) Killer in Linux",
        "content": "The OOM Killer is a process in Linux kernel triggered when physical RAM and swap space are completely exhausted. It evaluates process badness scores (oom_score) and terminates non-essential memory-heavy processes to save the system.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["oom_killer", "linux", "memory_exhaustion", "ram"]}
    },
    {
        "title": "Cgroups Linux Control Groups Resource Limits",
        "content": "Linux Control Groups (cgroups) organize processes into hierarchical groups to meter, restrict, and isolate resource utilization (CPU, memory, disk I/O, network). cgroups form the underlying container runtime isolation foundation for Docker.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cgroups", "linux", "resource_isolation", "docker", "containers"]}
    },
    {
        "title": "Linux Namespaces Container Isolation",
        "content": "Linux Namespaces wrap global system resources in isolated abstractions. Types include PID (process IDs), NET (network interfaces), MNT (mount points), and IPC namespaces, providing containerized processes their own virtualized view of the OS.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["namespaces", "linux", "containerization", "isolation", "docker"]}
    },
    {
        "title": "Virtualization and Hypervisors Type 1 Type 2",
        "content": "Virtualization allows running multiple guest operating systems on a single physical host machine. Type 1 Hypervisors (Bare-metal: ESXi, KVM) run directly on host hardware. Type 2 Hypervisors (Hosted: VirtualBox) run on top of an existing host OS.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["virtualization", "hypervisor", "kvm", "esxi", "virtualbox"]}
    },
    {
        "title": "Containerization vs Hardware Virtualization",
        "content": "Hardware Virtualization runs full guest OS instances with separate virtual kernels on top of hypervisors. Containerization (Docker) shares the host OS kernel, using cgroups and namespaces for lightweight, rapid process-level environment isolation.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["containerization", "docker", "virtualization", "kernel_sharing"]}
    },
    {
        "title": "Swap Space and Virtual Memory Paging",
        "content": "Swap space is a dedicated region on secondary storage (disk or SSD) used as an extension of physical RAM. When RAM is full, the OS moves inactive virtual memory pages to swap, freeing RAM for active process execution.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["swap", "virtual_memory", "paging", "disk"]}
    },
    {
        "title": "Translation Lookaside Buffer (TLB)",
        "content": "The Translation Lookaside Buffer (TLB) is a hardware memory cache inside the MMU that stores recent virtual-to-physical address translations. TLB hits avoid multi-level page table memory walk lookups, accelerating memory access.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["tlb", "mmu", "cache", "paging", "hardware"]}
    },
    {
        "title": "RAID Storage Redundancy Configurations",
        "content": "Redundant Array of Independent Disks (RAID) combines multiple physical disk drives into a single logical unit. Configurations include RAID 0 (striping for speed), RAID 1 (mirroring for fault tolerance), and RAID 5/6 (parity block striping).",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["raid", "storage", "striping", "mirroring", "parity"]}
    },
    {
        "title": "Signals and Asynchronous Signal Handling",
        "content": "OS Signals are asynchronous notifications delivered by the kernel to a process to inform it of an event (e.g., SIGINT, SIGKILL, SIGSEGV). Processes define custom signal handlers to intercept signals or execute default actions.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["signals", "posix", "asynchronous", "kernel"]}
    },
    {
        "title": "Fork Exec Process Creation in Unix",
        "content": "In Unix-like systems, new process creation occurs via `fork()` and `exec()`. `fork()` clones the calling process via Copy-On-Write (COW) memory semantics. `execve()` replaces the process memory space with a new executable binary.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["fork", "exec", "unix", "process_creation", "copy_on_write"]}
    },
    {
        "title": "Copy-On-Write (COW) Memory Optimization",
        "content": "Copy-On-Write (COW) is an optimization strategy where duplicated resources (e.g., process pages during fork) share the same physical memory space. Only when a process writes to a page does the OS allocate a duplicate copy.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["copy_on_write", "memory_optimization", "fork", "paging"]}
    },
    {
        "title": "POSIX System Call Architecture",
        "content": "POSIX (Portable Operating System Interface) standardizes system call APIs across Unix-like operating systems. It defines uniform function interfaces for file operations, process management, networking, and thread execution.",
        "category": "Operating Systems",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["posix", "system_calls", "api", "unix"]}
    },

    # --- DATABASES (~31 new, total 35) ---
    {
        "title": "SQL Query Optimization and Execution Plans",
        "content": "The database Query Optimizer transforms a declarative SQL query into an efficient physical execution plan. It evaluates join algorithms (Hash Join, Nested Loop, Index Scan) and cost estimations using database index statistics.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["sql", "query_optimizer", "execution_plan", "index_scan", "hash_join"]}
    },
    {
        "title": "Database Normalization First Second Third Normal Forms",
        "content": "Database Normalization is the process of organizing database fields and tables to minimize data redundancy and update anomalies. Stages include 1NF (atomic values), 2NF (remove partial dependencies), and 3NF (remove transitive dependencies).",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "normalization", "1nf", "2nf", "3nf", "redundancy"]}
    },
    {
        "title": "Boyce-Codd Normal Form (BCNF)",
        "content": "Boyce-Codd Normal Form (BCNF) is a stricter version of 3rd Normal Form. A relation is in BCNF if for every functional dependency X -> Y, X is a superkey. It eliminates functional dependency anomalies that 3NF allows.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "bcnf", "normalization", "functional_dependency"]}
    },
    {
        "title": "Database Transaction Isolation Levels",
        "content": "SQL standard defines four transaction isolation levels to control concurrency phenomena: Read Uncommitted, Read Committed, Repeatable Read, and Serializable. Higher levels prevent Dirty Reads, Non-Repeatable Reads, and Phantom Reads.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "isolation_levels", "serializable", "dirty_reads", "concurrency"]}
    },
    {
        "title": "Two-Phase Locking (2PL) Protocol",
        "content": "Two-Phase Locking (2PL) is a concurrency control method that guarantees serializability in database transactions. It operates in two distinct phases: Growing Phase (locks acquired, none released) and Shrinking Phase (locks released, none acquired).",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "2pl", "locking", "concurrency", "serializability"]}
    },
    {
        "title": "Multi-Version Concurrency Control (MVCC)",
        "content": "Multi-Version Concurrency Control (MVCC) allows multiple database transactions to read and write data concurrently without blocking each other. It creates historical versions of database rows so readers never block writers and writers never block readers.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "mvcc", "concurrency", "versioning", "postgresql"]}
    },
    {
        "title": "Write-Ahead Logging (WAL) Recovery Protocol",
        "content": "Write-Ahead Logging (WAL) ensures database transaction durability and atomicity. Before any modification is applied to database pages in physical storage, the change must first be appended sequentially to an on-disk WAL log.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "wal", "write_ahead_logging", "durability", "recovery"]}
    },
    {
        "title": "Database Replication Master-Slave and Multi-Master",
        "content": "Database Replication copies data from a primary database server to secondary servers. Master-Slave (Primary-Replica) replication handles writes on the Master and routes reads to Slaves. Multi-Master allows writes across multiple nodes.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "replication", "master_slave", "high_availability", "scaling"]}
    },
    {
        "title": "Database Sharding and Horizontal Partitioning",
        "content": "Database Sharding is a horizontal partitioning pattern that splits a single large database dataset across multiple distinct physical server nodes using a Shard Key. Sharding enables horizontal scale-out for massive data volumes.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "sharding", "horizontal_partitioning", "shard_key", "scalability"]}
    },
    {
        "title": "CAP Theorem Distributed Data Systems",
        "content": "The CAP Theorem (Brewer's Theorem) states that a distributed data store can simultaneously guarantee at most two of three properties: Consistency (all nodes see same data), Availability (every request receives response), and Partition Tolerance.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cap_theorem", "distributed_systems", "consistency", "availability", "partition_tolerance"]}
    },
    {
        "title": "BASE Consistency Eventual Consistency",
        "content": "BASE (Basically Available, Soft state, Eventual consistency) is a distributed database design philosophy opposite to ACID. It prioritizes high availability and partition tolerance, accepting temporary inconsistency until system convergence.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["base", "eventual_consistency", "nosql", "distributed_databases"]}
    },
    {
        "title": "Document Databases MongoDB Architecture",
        "content": "Document Databases store semi-structured data as self-contained documents (typically JSON or BSON). They feature dynamic schemas, nested arrays/sub-documents, and flexible indexing, making them ideal for rapid application development.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "document_store", "mongodb", "json", "nosql"]}
    },
    {
        "title": "Key-Value Stores Redis In-Memory Database",
        "content": "Key-Value Stores (e.g., Redis) store data as a collection of unique keys mapped to raw values or data structures (strings, hashes, lists, sets). Operating primarily in RAM, Redis delivers sub-millisecond read/write latencies for caching.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["databases", "key_value", "redis", "in_memory", "caching"]}
    },
    {
        "title": "Columnar Databases OLAP Data Warehousing",
        "content": "Columnar Databases (ClickHouse, BigQuery, Snowflake) store table data organized by columns rather than rows. This format minimizes disk I/O and maximizes vectorization compression when performing aggregate analytics queries (OLAP).",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "columnar", "olap", "clickhouse", "data_warehouse"]}
    },
    {
        "title": "Graph Databases Neo4j Cypher Querying",
        "content": "Graph Databases store data in terms of nodes, edges (relationships), and properties. They excel at traversing complex interconnected networks (social networks, fraud detection, recommendation engines) without expensive SQL joins.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "graph_database", "neo4j", "cypher", "relationships"]}
    },
    {
        "title": "Primary Key vs Foreign Key Integrity Constraints",
        "content": "A Primary Key uniquely identifies each record in a database table and cannot contain null values. A Foreign Key is a field in one table that references the Primary Key of another table, enforcing referential integrity constraints.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["databases", "primary_key", "foreign_key", "referential_integrity", "sql"]}
    },
    {
        "title": "Database Connection Pooling Mechanism",
        "content": "Connection Pooling maintains a cache of reusable physical database connections. Rather than opening and closing expensive TCP connections for every database query, application threads borrow and return pooled connections instantly.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["databases", "connection_pooling", "performance", "sql"]}
    },
    {
        "title": "Database Storage Engines InnoDB vs MyISAM",
        "content": "Storage engines handle physical database row operations. MySQL InnoDB supports ACID transactions, row-level locking, and foreign keys using B+ Trees. MyISAM is an older non-transactional engine with table-level locking.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "innodb", "myisam", "mysql", "storage_engine"]}
    },
    {
        "title": "Composite Indexes and Covering Indexes",
        "content": "A Composite Index indexes multiple columns in a table in a specified order. A Covering Index includes all columns requested by a SQL query inside the index leaf nodes, allowing the database to fulfill queries without table lookups.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "composite_index", "covering_index", "query_tuning"]}
    },
    {
        "title": "Database Deadlocks and Detection",
        "content": "A database deadlock occurs when two or more transactions hold locks on resources the other transactions need to proceed. Relational engines detect deadlock wait-for-graph cycles and abort one of the transactions (deadlock victim).",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "deadlock", "wait_for_graph", "concurrency"]}
    },
    {
        "title": "Two-Phase Commit (2PC) Distributed Protocol",
        "content": "Two-Phase Commit (2PC) is an atomic commitment protocol that ensures all distributed database nodes commit or abort a transaction together. Phases are Prepare Phase (voting) and Commit Phase (execution), managed by a coordinator.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "2pc", "two_phase_commit", "distributed_transactions"]}
    },
    {
        "title": "OLTP vs OLAP Workloads Comparison",
        "content": "Online Transaction Processing (OLTP) workloads focus on fast, row-oriented, concurrent read/write transactions. Online Analytical Processing (OLAP) workloads process historical data using massive column-oriented aggregate analytical queries.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["databases", "oltp", "olap", "workloads", "data_warehouse"]}
    },
    {
        "title": "Database Materialized Views Caching",
        "content": "A Materialized View is a database object containing the precomputed results of a query. Unlike standard virtual views, materialized views store results physically on disk and require periodic or trigger-based refreshes.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "materialized_views", "caching", "sql", "performance"]}
    },
    {
        "title": "Full-Text Search Inverted Index in Relational DBs",
        "content": "Full-Text Search engines inside relational databases (PostgreSQL tsvector, MySQL FTS) construct inverted indexes over text columns. They support natural language stemming, ranking (ts_rank), and stopword elimination.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "full_text_search", "inverted_index", "postgresql"]}
    },
    {
        "title": "Spatial Database Indexing R-Tree PostGIS",
        "content": "Spatial databases (PostGIS, MySQL Spatial) extend relational engines to store and query geographic vector shapes (Points, Polygons). They utilize R-Tree spatial indexing to perform distance and containment queries efficiently.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "spatial_database", "postgis", "r_tree", "gis"]}
    },
    {
        "title": "Time-Series Databases TimescaleDB InfluxDB",
        "content": "Time-Series databases are optimized for handling time-stamped telemetry data, metrics, and IoT streams. They feature fast append-only inserts, automated time chunk partitioning (hypertables), and continuous aggregations.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "time_series", "timescaledb", "influxdb", "metrics"]}
    },
    {
        "title": "Consistent Hashing in Distributed Databases",
        "content": "Consistent Hashing maps data keys and storage nodes to a virtual ring structure. When nodes join or leave the network, only K/N keys are remapped on average, enabling seamless scaling in DynamoDB and Cassandra.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["consistent_hashing", "distributed_databases", "dynamodb", "sharding"]}
    },
    {
        "title": "Database Vacuum and Garbage Collection",
        "content": "Databases utilizing MVCC (PostgreSQL) accumulate dead row versions during UPDATE and DELETE operations. The VACUUM process reclaims storage space occupied by dead tuples and updates table visibility maps.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["databases", "vacuum", "postgresql", "mvcc", "garbage_collection"]}
    },
    {
        "title": "Change Data Capture (CDC) Protocols",
        "content": "Change Data Capture (CDC) observes write operations logged in database WAL files (Debezium) and streams incremental data insertion, update, and deletion events to external message brokers like Apache Kafka.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "cdc", "debezium", "wal", "kafka", "streaming"]}
    },
    {
        "title": "Vector Databases Similarity Search Embeddings",
        "content": "Vector Databases (Milvus, Qdrant, Chroma) index high-dimensional vector embeddings generated by machine learning models. They implement Approximate Nearest Neighbor (ANN) search algorithms like HNSW and IVF to perform semantic vector retrieval.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["databases", "vector_database", "embeddings", "hnsw", "semantic_search"]}
    },
    {
        "title": "Distributed Consensus Raft Algorithm",
        "content": "Raft is a distributed consensus algorithm designed to be understandable. It decomposes consensus into Leader Election, Log Replication, and Safety guarantees, powering distributed metadata stores like etcd and CockroachDB.",
        "category": "Databases",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["raft", "consensus", "distributed_systems", "etcd", "leader_election"]}
    },

    # --- COMPUTER NETWORKS (~32 new, total 35) ---
    {
        "title": "OSI 7 Layer Reference Model",
        "content": "The OSI (Open Systems Interconnection) reference model standardizes network communication into seven distinct layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application layers.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "osi_model", "7_layers", "protocols"]}
    },
    {
        "title": "IP Addressing IPv4 vs IPv6 Protocols",
        "content": "IPv4 uses 32-bit numerical addresses (providing ~4.3 billion unique IPs) written in dotted-decimal format. IPv6 expands address space to 128-bit hexadecimal notation, eliminating the need for NAT and providing virtually unlimited IP addresses.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "ipv4", "ipv6", "ip_address", "internet"]}
    },
    {
        "title": "Subnetting and CIDR Notation",
        "content": "Classless Inter-Domain Routing (CIDR) replaces legacy IP address classes. Subnetting divides network IP ranges into smaller subnetworks using subnet masks (e.g., /24 prefix representing 255.255.255.0), optimizing IP allocation.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "cidr", "subnetting", "ip_address", "routing"]}
    },
    {
        "title": "Address Resolution Protocol (ARP)",
        "content": "Address Resolution Protocol (ARP) translates 32-bit IPv4 network addresses into 48-bit physical MAC (Media Access Control) addresses within a local area network (LAN) by broadcasting ARP Request packets.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "arp", "mac_address", "ip_address", "lan"]}
    },
    {
        "title": "Dynamic Host Configuration Protocol (DHCP)",
        "content": "DHCP is a network management protocol that automatically assigns IP addresses, default gateways, and DNS configuration parameters to client devices joining a network using the DORA (Discover, Offer, Request, Acknowledge) handshake.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "dhcp", "ip_assignment", "dora", "network_admin"]}
    },
    {
        "title": "Network Address Translation (NAT)",
        "content": "Network Address Translation (NAT) modifies IP header address information while IP packets are in transit across a router. NAT allows multiple devices on a private local network to share a single public IP address.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "nat", "router", "private_ip", "public_ip"]}
    },
    {
        "title": "HTTP Protocol Evolution (HTTP/1.1 HTTP/2 HTTP/3)",
        "content": "HTTP/1.1 introduced persistent TCP connections. HTTP/2 added binary frame multiplexing over single TCP connection to solve head-of-line blocking. HTTP/3 transitions transport layer from TCP to UDP-based QUIC protocol.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "http", "http2", "http3", "quic", "web"]}
    },
    {
        "title": "HTTPS and TLS/SSL Handshake Protocol",
        "content": "HTTPS secures HTTP communications using TLS/SSL encryption. The TLS Handshake performs asymmetric key exchange (RSA or Elliptic Curve Diffie-Hellman) to establish symmetric session encryption keys and verify server certificates.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "https", "tls", "ssl", "encryption", "certificates"]}
    },
    {
        "title": "TCP 3-Way Handshake Connection Establishment",
        "content": "TCP establishes reliable connections via a 3-Way Handshake: 1) Client sends SYN packet, 2) Server responds with SYN-ACK packet, 3) Client sends ACK packet. This synchronizes sequence numbers between endpoints.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "tcp", "handshake", "syn_ack", "connection"]}
    },
    {
        "title": "TCP Congestion Control Algorithms (Reno, Cubic, BBR)",
        "content": "TCP Congestion Control prevents network collapse by regulating sender data rates. Techniques include Slow Start, Congestion Avoidance, Fast Retransmit, and algorithms like TCP Cubic and Google BBR (bandwidth and RTT delay driven).",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["networking", "tcp", "congestion_control", "cubic", "bbr"]}
    },
    {
        "title": "Border Gateway Protocol (BGP) Routing",
        "content": "Border Gateway Protocol (BGP) is the core Path Vector routing protocol of the global Internet. It manages how packets are routed between Autonomous Systems (AS) across ISPs based on network paths and administrative routing policies.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["networking", "bgp", "routing", "autonomous_systems", "internet_backbone"]}
    },
    {
        "title": "Open Shortest Path First (OSPF) Protocol",
        "content": "OSPF is an Interior Gateway Protocol (IGP) link-state routing protocol for IP networks. It uses Dijkstra algorithm to calculate the shortest path tree to all subnets within an autonomous system area.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["networking", "ospf", "link_state", "dijkstra", "routing"]}
    },
    {
        "title": "Routing Information Protocol (RIP) Distance Vector",
        "content": "RIP is an older distance-vector routing protocol that uses hop count as its routing metric (maximum 15 hops). It periodically broadcasts routing tables using Bellman-Ford algorithm logic.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "rip", "distance_vector", "hop_count", "routing"]}
    },
    {
        "title": "ICMP Ping and Traceroute Diagnostics",
        "content": "Internet Control Message Protocol (ICMP) communicates network error conditions and operational info. `ping` uses ICMP Echo Request/Reply packets. `traceroute` manipulates packet IP TTL (Time-To-Live) values to discover intermediate routers.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "icmp", "ping", "traceroute", "diagnostics"]}
    },
    {
        "title": "Virtual Private Network (VPN) Protocols",
        "content": "A VPN creates an encrypted tunnel across a public network. Protocols like IPsec, OpenVPN, and WireGuard encrypt IP packets and encapsulate private network traffic, protecting privacy and remote access connections.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "vpn", "ipsec", "wireguard", "tunneling", "encryption"]}
    },
    {
        "title": "Content Delivery Network (CDN) Architecture",
        "content": "A CDN is a geographically distributed network of proxy edge servers that caches static web assets (images, CSS, JS, video) close to end users, dramatically reducing latency, origin server load, and web load times.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "cdn", "caching", "edge_servers", "web_performance"]}
    },
    {
        "title": "Load Balancing Algorithms Round Robin Least Connections",
        "content": "Load Balancers distribute incoming network traffic across a pool of backend servers. Algorithms include Round Robin, Weighted Round Robin, Least Connections, IP Hash, and Layer 7 URL path-based routing.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "load_balancer", "round_robin", "least_connections", "high_availability"]}
    },
    {
        "title": "WebSockets Real-Time Full-Duplex Protocol",
        "content": "WebSocket (RFC 6455) provides full-duplex, bidirectional communication channels over a single persistent TCP connection. Originating from an HTTP upgrade handshake, WebSockets enable low-latency real-time apps.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "websockets", "full_duplex", "real_time", "tcp"]}
    },
    {
        "title": "gRPC High Performance RPC Protocol",
        "content": "gRPC is a high-performance open-source Remote Procedure Call (RPC) framework developed by Google. It utilizes Protocol Buffers (protobuf) binary serialization over HTTP/2 transport multiplexing for microservice communications.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "grpc", "rpc", "protobuf", "http2", "microservices"]}
    },
    {
        "title": "Software-Defined Networking (SDN) OpenFlow",
        "content": "Software-Defined Networking (SDN) decouples the network control plane (routing intelligence) from the underlying data plane (packet forwarding hardware). Centralized SDN controllers (OpenFlow) dynamically program switch forwarding rules.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["sdn", "openflow", "control_plane", "data_plane", "network_virtualization"]}
    },
    {
        "title": "Firewalls Packet Filtering and Stateful Inspection",
        "content": "Firewalls control network traffic based on security rules. Packet Filtering firewalls inspect individual packet headers (IP, ports). Stateful Inspection firewalls track active connection states in a state table to filter traffic dynamically.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "firewall", "stateful_inspection", "packet_filtering", "security"]}
    },
    {
        "title": "Domain Name System Security Extensions (DNSSEC)",
        "content": "DNSSEC adds cryptographic digital signatures to DNS records. It authenticates the origin of DNS lookup data and protects against DNS spoofing, cache poisoning, and man-in-the-middle attacks.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["networking", "dnssec", "dns", "security", "digital_signatures"]}
    },
    {
        "title": "Multiplexing Frequency Division Time Division",
        "content": "Multiplexing combines multiple signals into one signal over a shared medium. Methods include Frequency-Division Multiplexing (FDM), Time-Division Multiplexing (TDM), and Wavelength-Division Multiplexing (WDM) in optical fiber.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "multiplexing", "fdm", "tdm", "physical_layer"]}
    },
    {
        "title": "Ethernet Frame Structure and CSMA/CD",
        "content": "Ethernet is the dominant wired LAN technology (IEEE 802.3). Ethernet frames encapsulate MAC addresses, payload, and CRC checksum. Legacy half-duplex Ethernet used CSMA/CD to detect collision on shared media.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "ethernet", "mac_address", "csma_cd", "lan"]}
    },
    {
        "title": "Wi-Fi IEEE 802.11 Wireless Architecture",
        "content": "IEEE 802.11 (Wi-Fi) standardizes wireless local area networking. Wi-Fi uses CSMA/CA (Collision Avoidance) and radio frequency channels (2.4 GHz, 5 GHz, 6 GHz) with WPA3 encryption for secure wireless transmission.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "wifi", "802.11", "csma_ca", "wpa3", "wireless"]}
    },
    {
        "title": "Quality of Service (QoS) Network Traffic Shaping",
        "content": "Quality of Service (QoS) manages network resources by prioritizing specific traffic types (voice, video) over latency-tolerant traffic (email). Techniques include Differentiated Services (DiffServ) and Leaky Bucket shaping.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "qos", "traffic_shaping", "diffserv", "bandwidth"]}
    },
    {
        "title": "Network Topology Bus Star Ring Mesh",
        "content": "Network topology defines how network nodes and links are arranged. Star topology connects all devices to a central hub/switch. Mesh topology provides redundant paths for high fault tolerance in wide area networks.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["networking", "topology", "star_topology", "mesh_network", "lan"]}
    },
    {
        "title": "Reverse Proxy Nginx Architecture",
        "content": "A Reverse Proxy sits in front of backend web servers, forwarding client requests to target services. Nginx functions as an asynchronous event-driven reverse proxy, providing SSL termination, caching, and load balancing.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "reverse_proxy", "nginx", "ssl_termination", "web_server"]}
    },
    {
        "title": "Asymmetric Cryptography RSA Public Private Key",
        "content": "Asymmetric Cryptography (Public-Key Cryptography) uses mathematically linked key pairs: a Public Key for encryption/verification and a Private Key for decryption/signing. RSA relies on prime factorization difficulty.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["cryptography", "rsa", "public_key", "private_key", "asymmetric"]}
    },
    {
        "title": "Symmetric Cryptography AES Encryption",
        "content": "Symmetric Cryptography uses the same secret key for both encryption and decryption. Advanced Encryption Standard (AES) is a block cipher (128, 192, 256 bits) widely used for securing data at rest and in transit.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cryptography", "aes", "symmetric_encryption", "block_cipher"]}
    },
    {
        "title": "Zero Trust Network Security Architecture",
        "content": "Zero Trust is a cybersecurity framework based on the principle 'never trust, always verify'. It requires continuous authentication, strict identity verification, micro-segmentation, and least privilege access across networks.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["security", "zero_trust", "cybersecurity", "identity", "authentication"]}
    },
    {
        "title": "Network Socket Programming TCP UDP API",
        "content": "Socket programming provides an application interface for network communication. Operating system socket APIs (socket, bind, listen, accept, connect, send, recv) allow client and server programs to exchange streams or datagrams over IP.",
        "category": "Networking",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["networking", "socket_programming", "tcp", "udp", "posix_sockets"]}
    },

    # --- SOFTWARE ENGINEERING (~34 new, total 40) ---
    {
        "title": "Design Patterns Gang of Four (GoF) Categories",
        "content": "Gang of Four (GoF) design patterns are reusable solutions to recurring software engineering problems. They are categorized into Creational (Singleton, Factory), Structural (Adapter, Decorator), and Behavioral (Observer, Strategy) patterns.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["design_patterns", "gof", "creational", "structural", "behavioral"]}
    },
    {
        "title": "Singleton Design Pattern",
        "content": "The Singleton pattern restricts the instantiation of a class to a single global instance. It provides a static access point to that instance, commonly used for thread pools, configuration managers, and database connection pools.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["design_patterns", "singleton", "creational", "global_instance"]}
    },
    {
        "title": "Factory Method and Abstract Factory Patterns",
        "content": "Factory Method defines an interface for creating an object, letting subclasses decide which class to instantiate. Abstract Factory provides an interface for creating families of related objects without specifying concrete classes.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["design_patterns", "factory_pattern", "abstract_factory", "creational"]}
    },
    {
        "title": "Observer Design Pattern Event Publisher",
        "content": "The Observer pattern defines a one-to-many dependency between objects. When a subject changes state, all registered observers are automatically notified and updated, serving as the basis for event-driven architectures.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["design_patterns", "observer", "event_driven", "behavioral", "pub_sub"]}
    },
    {
        "title": "Strategy Design Pattern Pluggable Algorithms",
        "content": "The Strategy pattern defines a family of algorithms, encapsulates each one, and makes them interchangeable. Strategy allows the algorithm to vary independently from clients that use it (e.g., swapping search ranking strategies).",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["design_patterns", "strategy_pattern", "behavioral", "ranking", "polymorphism"]}
    },
    {
        "title": "Adapter and Decorator Structural Patterns",
        "content": "The Adapter pattern converts the interface of a class into another interface clients expect. The Decorator pattern dynamically attaches additional responsibilities to an object wrapped in a structural interface.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["design_patterns", "adapter", "decorator", "structural"]}
    },
    {
        "title": "Domain-Driven Design (DDD) Principles",
        "content": "Domain-Driven Design (DDD) aligns software architecture with complex business domains. Core concepts include Bounded Contexts, Ubiquitous Language, Entities, Value Objects, Aggregates, and Domain Events.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["software_engineering", "ddd", "bounded_context", "domain_driven_design"]}
    },
    {
        "title": "Event-Driven Architecture and Message Brokers",
        "content": "Event-Driven Architecture (EDA) decouples producers and consumers via asynchronous event streams. Message brokers (Apache Kafka, RabbitMQ) record and deliver events, ensuring scalability and fault tolerance.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["architecture", "event_driven", "kafka", "rabbitmq", "pub_sub"]}
    },
    {
        "title": "CQRS Command Query Responsibility Segregation",
        "content": "Command Query Responsibility Segregation (CQRS) separates read operations (queries) from write operations (commands) into distinct data models. It allows optimizing read performance independently from transactional writes.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["architecture", "cqrs", "commands", "queries", "event_sourcing"]}
    },
    {
        "title": "Event Sourcing Architecture Pattern",
        "content": "Event Sourcing guarantees that all changes to application state are stored as a sequence of immutable events. Application state is reconstructed by replaying events from an append-only event log.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["architecture", "event_sourcing", "immutable", "event_log"]}
    },
    {
        "title": "API Gateway Architecture Pattern",
        "content": "An API Gateway serves as a single entry point for all client requests in a microservices system. It handles request routing, API composition, authentication, rate limiting, and SSL termination.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["architecture", "api_gateway", "microservices", "routing", "rate_limiting"]}
    },
    {
        "title": "Circuit Breaker Pattern Fault Tolerance",
        "content": "The Circuit Breaker pattern prevents cascading failures in distributed systems. When a remote service fails repeatedly, the circuit trips to Open state, failing fast without overloading the struggling service until recovery.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["architecture", "circuit_breaker", "fault_tolerance", "resilience", "microservices"]}
    },
    {
        "title": "Twelve-Factor App Methodology",
        "content": "The Twelve-Factor App is a methodology for building software-as-a-service applications. Guidelines include Codebase versioning, Explicit dependencies, Environment config, Stateless processes, and Port binding.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["twelve_factor", "cloud_native", "devops", "best_practices"]}
    },
    {
        "title": "Agile Software Development and Scrum Framework",
        "content": "Agile is an iterative approach to software delivery. Scrum is an Agile framework featuring cross-functional teams, short Sprints (1-4 weeks), Daily Standups, Sprint Planning, and Retrospectives.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["agile", "scrum", "sprints", "software_process"]}
    },
    {
        "title": "Kanban Process and Work In Progress (WIP) Limits",
        "content": "Kanban is a visual workflow management method that emphasizes continuous delivery. It utilizes Kanban boards to visualize tasks, eliminate bottlenecks, and enforce Work-In-Progress (WIP) limits.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["kanban", "wip_limits", "agile", "workflow"]}
    },
    {
        "title": "DevOps Culture and Infrastructure as Code (IaC)",
        "content": "DevOps integrates software development (Dev) and IT operations (Ops) to shorten delivery cycles. Infrastructure as Code (IaC) tools (Terraform, Ansible) manage infrastructure declaratively using version-controlled code.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["devops", "iac", "terraform", "ansible", "automation"]}
    },
    {
        "title": "Code Refactoring Techniques and Code Smells",
        "content": "Code Refactoring is the process of restructuring existing code without altering its external behavior. It eliminates Code Smells (Long Methods, Large Classes, Duplicate Code), improving code readability and maintainability.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["refactoring", "code_smells", "clean_code", "maintainability"]}
    },
    {
        "title": "Static Code Analysis and Linters",
        "content": "Static Code Analysis inspects source code without executing it. Linters (ESLint, Flake8) and static analyzers (SonarQube) automatically enforce coding style rules, detect potential bugs, and analyze security vulnerabilities.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["static_analysis", "linters", "code_quality", "sonarqube"]}
    },
    {
        "title": "Integration Testing vs Unit Testing",
        "content": "Unit testing validates individual functions in isolation. Integration testing verifies that multiple integrated components, modules, or external subsystems (databases, REST APIs) function correctly together.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["testing", "integration_testing", "unit_testing", "quality_assurance"]}
    },
    {
        "title": "End-to-End (E2E) UI Automation Testing",
        "content": "End-to-End (E2E) testing validates complete application user workflows from start to finish. Test automation frameworks (Playwright, Cypress, Selenium) simulate user interactions across real browsers.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["testing", "e2e_testing", "playwright", "cypress", "automation"]}
    },
    {
        "title": "Semantic Versioning (SemVer) Specification",
        "content": "Semantic Versioning (SemVer) uses a MAJOR.MINOR.PATCH format. MAJOR version increments indicate breaking API changes, MINOR increments add backward-compatible features, and PATCH increments contain bug fixes.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["semver", "versioning", "software_release", "dependencies"]}
    },
    {
        "title": "Docker Containerization Engine Architecture",
        "content": "Docker packages applications and their dependencies into lightweight containers. It uses a client-server architecture with Docker Daemon, Dockerfile blueprints, layer-caching container images, and container registries.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["docker", "containers", "dockerfile", "images", "devops"]}
    },
    {
        "title": "Kubernetes Container Orchestration Platform",
        "content": "Kubernetes (K8s) automates deployment, scaling, and management of containerized workloads across node clusters. Core primitives include Pods, Deployments, Services, Ingress controllers, and ConfigMaps.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["kubernetes", "k8s", "orchestration", "pods", "cloud_native"]}
    },
    {
        "title": "OpenTelemetry Distributed Tracing",
        "content": "OpenTelemetry is a vendor-neutral observability framework for generating, collecting, and exporting telemetry data (Traces, Metrics, Logs) from distributed microservices to diagnose performance bottlenecks.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["opentelemetry", "observability", "tracing", "metrics", "microservices"]}
    },
    {
        "title": "Site Reliability Engineering (SRE) Principles",
        "content": "Site Reliability Engineering (SRE) applies software engineering disciplines to infrastructure and operations. SRE defines Service Level Indicators (SLIs), Service Level Objectives (SLOs), and Error Budgets to balance feature velocity with uptime.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["sre", "slo", "sli", "error_budget", "reliability"]}
    },
    {
        "title": "Technical Debt Management in Software Systems",
        "content": "Technical Debt represents the implied cost of additional rework caused by choosing an expedient solution now instead of using a better approach that would take longer. Managing debt requires periodic refactoring sprints.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["technical_debt", "code_quality", "software_maintenance"]}
    },
    {
        "title": "Pair Programming and Code Review Practices",
        "content": "Code Reviews and Pair Programming are collaborative engineering practices. Code reviews inspect pull requests to enforce standards and share domain knowledge. Pair programming involves two developers working together at one workstation.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["code_review", "pair_programming", "collaboration", "best_practices"]}
    },
    {
        "title": "Blue-Green Deployment Strategy",
        "content": "Blue-Green deployment is a release technique that reduces downtime and risk by running two identical production environments (Blue and Green). Traffic is instantly switched at the router level from old to new release.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["deployment", "blue_green", "zero_downtime", "devops"]}
    },
    {
        "title": "Canary Releases Deployment Pattern",
        "content": "Canary Releases roll out software updates to a small subset of users before making it available to the entire infrastructure. Telemetry metrics monitor the canary deployment for errors before proceeding with full rollout.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["deployment", "canary_release", "feature_flags", "devops"]}
    },
    {
        "title": "Feature Flags and Dynamic Toggles",
        "content": "Feature Flags (Toggles) allow developers to enable or disable system capabilities dynamically at runtime without deploying new code. They facilitate trunk-based development, A/B testing, and gradual feature rollouts.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["feature_flags", "decoupling", "runtime_config", "ab_testing"]}
    },
    {
        "title": "OAuth 2.0 and OpenID Connect (OIDC) Protocols",
        "content": "OAuth 2.0 is an authorization framework enabling third-party applications to obtain limited access to HTTP services via Access Tokens. OpenID Connect (OIDC) sits on top of OAuth 2.0 to provide user identity Authentication.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["oauth2", "oidc", "authentication", "authorization", "security"]}
    },
    {
        "title": "JSON Web Token (JWT) Security Architecture",
        "content": "JSON Web Token (JWT) is a compact, URL-safe standard (RFC 7519) for representing claims between two parties. Composed of Header, Payload, and Signature, JWTs enable stateless authentication in RESTful web APIs.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["jwt", "tokens", "authentication", "rest_api", "security"]}
    },
    {
        "title": "OWASP Top 10 Web Application Vulnerabilities",
        "content": "OWASP Top 10 lists critical security risks in web applications. Major threats include Injection (SQLi), Broken Access Control, Cryptographic Failures, Cross-Site Scripting (XSS), and Cross-Site Request Forgery (CSRF).",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["owasp", "security", "vulnerabilities", "xss", "sqli", "csrf"]}
    },
    {
        "title": "Rate Limiting Algorithms (Leaky Bucket, Token Bucket)",
        "content": "Rate Limiting protects web APIs from abuse and denial of service attacks. Common algorithms include Token Bucket (allows bursts) and Leaky Bucket (smooths traffic output), implemented using Redis or API gateways.",
        "category": "Software Engineering",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["rate_limiting", "token_bucket", "leaky_bucket", "api_security"]}
    },

    # --- PROGRAMMING LANGUAGES (~27 new, total 30) ---
    {
        "title": "Compiler Pipeline Lexing Parsing Code Generation",
        "content": "Compilers translate high-level programming languages into machine code. The pipeline consists of Lexical Analysis (tokenization), Syntax Analysis (AST generation), Semantic Analysis (type checking), Optimization, and Code Generation.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["compilers", "lexing", "parsing", "ast", "code_generation"]}
    },
    {
        "title": "Abstract Syntax Tree (AST) Compiler Structure",
        "content": "An Abstract Syntax Tree (AST) is a tree representation of the abstract syntactic structure of source code. Each node in the tree denotes a construct occurring in the code, serving as the input for static analysis and compilation.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["ast", "compilers", "syntax_tree", "parsing"]}
    },
    {
        "title": "Interpreter vs Compiler Execution Models",
        "content": "Compilers translate entire source programs into executable machine code prior to execution. Interpreters execute source code or intermediate bytecode line-by-line directly. Just-In-Time (JIT) compilers combine both approaches at runtime.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["compiler", "interpreter", "jit", "execution_model"]}
    },
    {
        "title": "Static Typing vs Dynamic Type Systems",
        "content": "Statically typed languages (C++, Java, Rust) perform type checking at compile time, catching errors early. Dynamically typed languages (Python, JavaScript) check types during runtime, providing flexibility at the cost of static safety.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["type_system", "static_typing", "dynamic_typing", "compile_time"]}
    },
    {
        "title": "Strong Typing vs Weak Type Systems",
        "content": "Strongly typed languages (Python, Java) strictly enforce type boundaries, disallowing implicit type conversions between incompatible types. Weakly typed languages (C, JavaScript) perform automatic type coercion (e.g. string + int).",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["type_system", "strong_typing", "weak_typing", "type_coercion"]}
    },
    {
        "title": "Memory Management Manual vs Automatic Garbage Collection",
        "content": "Manual memory management (C, C++) requires developers to explicitly allocate (malloc) and free memory (free/delete). Automatic memory management uses runtime Garbage Collectors (Java, Go, Python) or compile-time Ownership (Rust).",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["memory_management", "garbage_collection", "malloc", "ownership"]}
    },
    {
        "title": "Rust Ownership and Borrow Checker System",
        "content": "Rust guarantees memory safety without a garbage collector through its Ownership system. Rules state each value has one owner, and values can be borrowed via immutable (&T) or mutable (&mut T) references verified by the Borrow Checker.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["rust", "ownership", "borrow_checker", "memory_safety"]}
    },
    {
        "title": "C++ RAII Resource Acquisition Is Initialization",
        "content": "Resource Acquisition Is Initialization (RAII) is a C++ programming idiom where resource management (memory, file handles, locks) is tied to object lifetime. Constructor acquires the resource, and Destructor automatically releases it upon scope exit.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cpp", "raii", "destructors", "resource_management"]}
    },
    {
        "title": "Python Global Interpreter Lock (GIL)",
        "content": "The Global Interpreter Lock (GIL) is a mutex in CPython that prevents multiple native threads from executing Python bytecodes in parallel on multiple CPU cores. Multiprocessing or async I/O bypasses GIL bottlenecks.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["python", "gil", "cpython", "multithreading", "concurrency"]}
    },
    {
        "title": "Java Virtual Machine (JVM) Architecture",
        "content": "The JVM executes compiled Java Bytecode (.class files). It includes the ClassLoader, Execution Engine (JIT Compiler and Interpreter), Garbage Collector, and Runtime Data Areas (Heap, Stack, Method Area).",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["java", "jvm", "bytecode", "jit", "runtime"]}
    },
    {
        "title": "JavaScript Event Loop and Asynchronous Execution",
        "content": "JavaScript runs on a single-threaded Event Loop. Asynchronous operations (promises, setTimeout) execute via Web APIs, pushing callbacks to the Microtask Queue (Promises) and Macrotask Queue processed when call stack empties.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["javascript", "event_loop", "async", "promises", "call_stack"]}
    },
    {
        "title": "Go Coroutines (Goroutines) and Channels",
        "content": "Go features lightweight concurrency primitives called Goroutines, managed by the Go runtime scheduler across OS threads. Channels provide safe type-safe communication between goroutines based on CSP principles.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["golang", "goroutines", "channels", "csp", "concurrency"]}
    },
    {
        "title": "Functional Programming Monads and Functors",
        "content": "In functional programming, a Functor is a data structure that can be mapped over. A Monad is a design pattern that wraps values in context (like Maybe or Either) and chains operations via flatMap (bind) without side effects.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["functional_programming", "monads", "functors", "haskell", "category_theory"]}
    },
    {
        "title": "Closure and Lexical Scoping",
        "content": "A Closure is a function bundled together with references to its surrounding lexical environment. Closures allow inner functions to access variables from an outer enclosing function even after outer execution completes.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["programming_languages", "closures", "lexical_scoping", "javascript", "python"]}
    },
    {
        "title": "Metaprogramming and Macros",
        "content": "Metaprogramming is a programming technique in which computer programs have the ability to treat other programs as their data. Macros (Lisp, Rust, C preprocessor) generate or transform source code ASTs at compile time.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["metaprogramming", "macros", "ast", "lisp", "rust"]}
    },
    {
        "title": "Generics and Parametric Polymorphism",
        "content": "Generics (Parametric Polymorphism) allow writing algorithms and data structures without specifying exact concrete types. Types are parameterized (e.g. List<T>), ensuring compile-time type safety and code reuse.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["generics", "polymorphism", "type_safety", "java", "typescript"]}
    },
    {
        "title": "Subtype Polymorphism and Virtual Method Tables",
        "content": "Subtype Polymorphism allows objects of different subclasses to be treated as instances of a common superclass. Object-oriented languages implement dynamic dispatch using a Virtual Method Table (vtable) of function pointers.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["polymorphism", "vtable", "dynamic_dispatch", "oop"]}
    },
    {
        "title": "Tail Call Optimization (TCO) Recursion",
        "content": "Tail Call Optimization (TCO) is a compiler optimization where recursive function calls appearing as the final statement of a function reuse the current stack frame, converting recursion into iterative stack-safe execution.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["tail_recursion", "tco", "recursion", "compiler_optimization"]}
    },
    {
        "title": "Pattern Matching in Modern Languages",
        "content": "Pattern Matching tests whether a data structure matches a specified structure and extracts components conditionally. Supported natively in Rust, Scala, Python 3.10+, and Haskell, it simplifies algebraic data type processing.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["pattern_matching", "rust", "python", "algebraic_data_types"]}
    },
    {
        "title": "Algebraic Data Types (ADTs) Sum and Product Types",
        "content": "Algebraic Data Types (ADTs) are composite types formed by combining other types. Product Types (structs, tuples) contain multiple fields simultaneously. Sum Types (enums, tagged unions) represent mutually exclusive variants.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["adts", "sum_types", "product_types", "enums", "type_theory"]}
    },
    {
        "title": "Bytecode Virtual Machines Stack vs Register Based",
        "content": "Virtual Machines execute intermediate bytecode instructions. Stack-based VMs (JVM, CPython) use an evaluation stack for operations. Register-based VMs (LuaJIT, Dalvik) map instructions directly to virtual registers.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["virtual_machine", "bytecode", "stack_machine", "register_machine", "jvm"]}
    },
    {
        "title": "Foreign Function Interface (FFI) Native Interop",
        "content": "A Foreign Function Interface (FFI) allows code written in one programming language (e.g. Python, Rust) to call functions and utilize libraries written in another language (typically C/C++) directly.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["ffi", "c_interop", "python", "rust", "native"]}
    },
    {
        "title": "Async Await Asynchronous Control Flow",
        "content": "Async/Await syntax allows writing non-blocking asynchronous code that looks and behaves like synchronous sequential code. Compilers transform async functions into state machines managed by an async event loop executor.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["async_await", "promises", "futures", "non_blocking"]}
    },
    {
        "title": "Type Inference Hindley-Milner Algorithm",
        "content": "Type Inference automatically deduces the types of expressions in a program without explicit developer type annotations. The Hindley-Milner type system algorithm guarantees principal types for functional languages (Haskell, ML).",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["type_inference", "hindley_milner", "haskell", "type_systems"]}
    },
    {
        "title": "Coroutines and Generators Yield Primitive",
        "content": "Coroutines are computer program components that generalize subroutines for non-preemptive multitasking, by allowing execution to be suspended and resumed. Generators use `yield` statements to produce lazy data streams.",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["coroutines", "generators", "yield", "lazy_evaluation", "python"]}
    },
    {
        "title": "Reflection and Runtime Type Inspection",
        "content": "Reflection is the ability of a computer program to inspect, introspect, and modify its own structure and behavior at runtime. It allows inspecting class fields, methods, and annotations dynamically (Java reflection, Python getattr).",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["reflection", "introspection", "runtime", "java", "python"]}
    },
    {
        "title": "Memory Safety and Null Pointer Exceptions",
        "content": "Null Pointer Exceptions occur when dereferencing an uninitialized reference. Modern languages solve null safety using Optional/Option types (Java, Rust) or Nullable types with compile-time checks (Kotlin, TypeScript).",
        "category": "Programming Languages",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["null_safety", "optional", "type_systems", "memory_safety"]}
    },

    # --- COMPUTER ARCHITECTURE (~27 new, total 30) ---
    {
        "title": "Von Neumann Architecture vs Harvard Architecture",
        "content": "Von Neumann Architecture uses a single shared bus and memory space for both program instructions and data. Harvard Architecture uses physically separate memories and signal pathways for instructions and data simultaneously.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["computer_architecture", "von_neumann", "harvard_architecture", "bus"]}
    },
    {
        "title": "Instruction Set Architecture (ISA) RISC vs CISC",
        "content": "Instruction Set Architecture (ISA) is the interface between hardware and software. RISC (Reduced Instruction Set Computer: ARM, RISC-V) uses simple single-cycle instructions. CISC (Complex Instruction Set: x86) uses multi-cycle complex instructions.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["isa", "risc", "cisc", "x86", "arm", "risc_v"]}
    },
    {
        "title": "CPU Pipeline Stages and Instruction Execution",
        "content": "CPU Pipelining overlaps the execution of multiple instructions. The classic 5-stage RISC pipeline consists of Instruction Fetch (IF), Instruction Decode (ID), Execute (EX), Memory Access (MEM), and Write Back (WB).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cpu_pipeline", "risc", "instruction_fetch", "decode", "execute"]}
    },
    {
        "title": "Pipeline Hazards Structural Data and Control",
        "content": "Pipeline Hazards prevent the next instruction in the instruction stream from executing in its designated clock cycle. Types include Structural Hazards (resource conflicts), Data Hazards (RAW, WAR, WAW dependencies), and Control Hazards (branches).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["pipeline_hazards", "data_hazards", "branch_hazards", "stalls"]}
    },
    {
        "title": "Branch Prediction Dynamic Predictors and BTB",
        "content": "Branch Prediction guesses the outcome of conditional branch instructions before they are evaluated to prevent pipeline stalls. Hardware uses Branch Target Buffers (BTB) and 2-bit saturating counter state machines.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["branch_prediction", "btb", "pipeline", "speculative_execution"]}
    },
    {
        "title": "CPU Cache Hierarchy L1 L2 L3 Caches",
        "content": "Modern CPUs use a multi-tiered cache hierarchy to bridge the processor-memory speed gap. L1 Cache is small, extremely fast, per-core. L2 Cache is larger per-core cache. L3 Cache is a massive shared cache across all CPU cores.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cache_hierarchy", "l1_cache", "l2_cache", "l3_cache", "cpu"]}
    },
    {
        "title": "Cache Coherence MESI Protocol",
        "content": "Cache Coherence ensures that changes in shared data across multiple core caches are propagated throughout the system. The MESI protocol maintains cache line states: Modified, Exclusive, Shared, and Invalid using bus snooping.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["cache_coherence", "mesi_protocol", "bus_snooping", "multicore"]}
    },
    {
        "title": "Out-Of-Order Execution (OoOE) Tomasulo Algorithm",
        "content": "Out-of-Order Execution (OoOE) allows a CPU to execute instructions as soon as their data operands become available, rather than in program order. Tomasulo algorithm uses Reservation Stations and Reorder Buffers (ROB).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["out_of_order", "tomasulo", "reservation_stations", "reorder_buffer"]}
    },
    {
        "title": "SIMD Vector Processing Single Instruction Multiple Data",
        "content": "Single Instruction Multiple Data (SIMD) vector processing enables a single CPU instruction to perform the same operation simultaneously across multiple data points in wide vector registers (AVX-512, ARM Neon).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["simd", "vector_processing", "avx512", "neon", "parallelism"]}
    },
    {
        "title": "GPU Architecture vs CPU Architecture",
        "content": "CPUs are optimized for low-latency sequential execution of complex tasks using large caches and branch prediction. GPUs feature thousands of smaller stream processor cores optimized for massive high-throughput parallel compute workloads.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["gpu", "cpu", "parallel_compute", "stream_processors", "cuda"]}
    },
    {
        "title": "Memory Bus Clock Cycles and RAM Timings",
        "content": "The memory bus transfers data between CPU and RAM. Memory performance is determined by clock speed, bus width (64-bit), dual/quad channel architecture, and CAS Latency (CL) timings.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["memory_bus", "ram", "cas_latency", "clock_cycles"]}
    },
    {
        "title": "Non-Uniform Memory Access (NUMA) Architecture",
        "content": "NUMA is a multiprocessing memory architecture where memory access time depends on the memory location relative to the processor core. Local node RAM access is significantly faster than remote NUMA node access across interconnects.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["numa", "multiprocessing", "memory_architecture", "local_ram"]}
    },
    {
        "title": "Direct Memory Access (DMA) Bus Master",
        "content": "DMA allows hardware controllers to transfer data blocks directly to and from main RAM over the system bus without involving CPU cycles, generating an interrupt only when the entire transfer completes.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["dma", "bus_master", "ram", "hardware_transfer"]}
    },
    {
        "title": "Memory Management Unit (MMU) Hardware",
        "content": "The Memory Management Unit (MMU) is a computer hardware component that translates virtual addresses generated by the CPU into physical memory addresses, enforcing page table permissions and TLB caching.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["mmu", "hardware", "virtual_memory", "address_translation"]}
    },
    {
        "title": "Superscalar CPU Architecture",
        "content": "A Superscalar CPU executes more than one instruction during a single clock cycle by dispatching multiple instructions simultaneously to redundant execution units (ALUs, FPUs) inside the processor.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["superscalar", "alu", "instruction_dispatch", "clock_cycles"]}
    },
    {
        "title": "Hyper-Threading Simultaneous Multithreading (SMT)",
        "content": "Simultaneous Multithreading (SMT), known as Hyper-Threading in Intel CPUs, allows a single physical CPU core to appear as two logical processors. It duplicates architectural register state while sharing execution units.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["hyper_threading", "smt", "logical_processors", "multithreading"]}
    },
    {
        "title": "Speculative Execution and Side-Channel Vulnerabilities",
        "content": "Speculative Execution allows CPUs to execute instructions before knowing if they are needed. Side-channel security vulnerabilities (Spectre and Meltdown) exploit speculative execution microarchitectural state leftovers in L1 cache.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["speculative_execution", "spectre", "meltdown", "side_channel", "security"]}
    },
    {
        "title": "Register Transfer Level (RTL) Hardware Design",
        "content": "Register-Transfer Level (RTL) is a design abstraction in digital circuit design. RTL models the flow of digital signals between hardware registers and logical operations using Hardware Description Languages (Verilog, VHDL).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["rtl", "verilog", "vhdl", "digital_design", "hardware"]}
    },
    {
        "title": "Field Programmable Gate Array (FPGA) Hardware",
        "content": "An FPGA is an integrated circuit designed to be configured by a customer after manufacturing. It consists of an array of programmable logic blocks and reconfigurable interconnects for custom hardware acceleration.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["fpga", "reconfigurable", "hardware_acceleration", "verilog"]}
    },
    {
        "title": "Application-Specific Integrated Circuit (ASIC)",
        "content": "An ASIC is an integrated circuit customized for a particular use rather than intended for general-purpose use. Examples include Google TPU (Tensor Processing Unit) designed specifically for deep learning matrix multiplication.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["asic", "tpu", "hardware_accelerator", "silicon"]}
    },
    {
        "title": "Cache Associativity Direct Mapped Fully Associative Set Associative",
        "content": "Cache Associativity defines where a block of memory can be placed in cache. Direct-Mapped places blocks in exactly one line. Fully Associative allows placement in any line. Set-Associative (e.g. 8-way) balances speed and conflict misses.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Hard", "tags": ["cache_associativity", "set_associative", "direct_mapped", "cache_misses"]}
    },
    {
        "title": "Cache Miss Types Compulsory Capacity Conflict",
        "content": "Cache misses are classified into the 3 Cs: Compulsory misses (first time access), Capacity misses (cache cannot contain all needed blocks), and Conflict misses (multiple memory locations mapping to the same cache set line).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cache_misses", "3_cs", "compulsory_miss", "conflict_miss"]}
    },
    {
        "title": "Write-Through vs Write-Back Cache Policies",
        "content": "Write-Through cache policy updates both cache and underlying main RAM memory simultaneously on every write. Write-Back cache policy updates only the cache line immediately (setting dirty bit) and defers RAM writes until eviction.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["cache_policy", "write_through", "write_back", "dirty_bit"]}
    },
    {
        "title": "System Bus Architecture Control Data Address Bus",
        "content": "The System Bus connects the CPU, memory, and I/O devices. It comprises three distinct functional groups: Data Bus (transfers actual data), Address Bus (specifies memory location), and Control Bus (transfers read/write command signals).",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["system_bus", "data_bus", "address_bus", "control_bus"]}
    },
    {
        "title": "Clock Frequency and CPU Instruction Cycle",
        "content": "CPU Clock Speed (GHz) measures the number of clock cycles a processor can perform per second. Instructions Per Cycle (IPC) multiplied by Clock Frequency determines total instruction execution performance.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["clock_speed", "ipc", "cpu_performance", "gigahertz"]}
    },
    {
        "title": "Endianness Big-Endian vs Little-Endian Byte Order",
        "content": "Endianness describes the order in which bytes of a multi-byte word are stored in computer memory. Big-Endian stores the most significant byte at the smallest memory address. Little-Endian (x86) stores the least significant byte first.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Easy", "tags": ["endianness", "big_endian", "little_endian", "byte_order"]}
    },
    {
        "title": "System-on-a-Chip (SoC) Architecture",
        "content": "A System-on-a-Chip (SoC: Apple Silicon M-series, Qualcomm Snapdragon) integrates CPU, GPU, NPU (neural engine), RAM, and I/O controllers onto a single silicon die, reducing power consumption and latency.",
        "category": "Computer Architecture",
        "metadata": {"author": "CS Core Team", "difficulty": "Medium", "tags": ["soc", "apple_silicon", "integrated_circuit", "npu"]}
    }
]

def main():
    target_path = Path(__file__).parent.parent / "data" / "sample_documents" / "json" / "cs_expanded_corpus.json"
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(target_path, "w", encoding="utf-8") as f:
        json.dump(EXPANDED_DOCUMENTS, f, indent=2, ensure_ascii=False)
        
    print(f"Successfully generated {len(EXPANDED_DOCUMENTS)} expanded documents in {target_path}")

if __name__ == "__main__":
    main()
