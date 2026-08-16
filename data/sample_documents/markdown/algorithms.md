# Greedy Algorithms Fundamentals

A greedy algorithm is an algorithmic paradigm that makes the locally optimal choice at each step with the hope of finding a global optimum. Greedy choice property means a global optimum can be reached by choosing local optimums. Optimal substructure means an optimal solution to the problem contains optimal solutions to subproblems. Examples include Prim's Minimum Spanning Tree, Kruskal's Algorithm, Huffman Coding, and Fractional Knapsack.

# Bellman-Ford Shortest Path Algorithm

The Bellman-Ford algorithm computes shortest paths from a single source vertex to all other vertices in a weighted digraph. Unlike Dijkstra algorithm, Bellman-Ford supports negative edge weights and can detect negative weight cycles in a graph. It operates by relaxing all edges V - 1 times, running in O(V * E) time complexity.
