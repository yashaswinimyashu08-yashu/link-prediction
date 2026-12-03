

def load_graph(filename):
    graph = {}

    with open(filename, "r") as file:
        for line in file:
            parts = line.split()

            if len(parts) < 2:
                continue

            u = int(parts[0])
            v = int(parts[1])

            # Create nodes
            if u not in graph:
                graph[u] = set()

            if v not in graph:
                graph[v] = set()

            # Undirected edge
            if u != v:
                graph[u].add(v)
                graph[v].add(u)

    return graph


# --------------------------------------------------
# DISPLAY GRAPH INFORMATION
# --------------------------------------------------

def display_graph_info(graph):
    nodes = len(graph)
    edges = sum(len(neighbors) for neighbors in graph.values()) // 2

    print("\n----- GRAPH INFORMATION -----")
    print("Number of nodes:", nodes)
    print("Number of edges:", edges)

    print("\nFirst 5 adjacency lists:")
    for node in sorted(graph)[:5]:
        print(node, ":", sorted(graph[node]))


# --------------------------------------------------
# FIND NONEXISTENT EDGES
# --------------------------------------------------

def find_nonexistent_edges(graph):
    nodes = sorted(graph.keys())
    missing_edges = []

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            u = nodes[i]
            v = nodes[j]

            if v not in graph[u]:
                missing_edges.append((u, v))

    return missing_edges


# --------------------------------------------------
# JACCARD COEFFICIENT
# --------------------------------------------------

def jaccard_score(graph, u, v):
    common_neighbors = graph[u] & graph[v]
    all_neighbors = graph[u] | graph[v]

    if len(all_neighbors) == 0:
        return 0.0

    return len(common_neighbors) / len(all_neighbors)


def rank_jaccard(graph, missing_edges):
    results = []

    for u, v in missing_edges:
        score = jaccard_score(graph, u, v)
        results.append((u, v, score))

    results.sort(key=lambda x: (-x[2], x[0], x[1]))

    return results


# --------------------------------------------------
# KATZ SCORE
# --------------------------------------------------

def rank_katz(graph, missing_edges, beta=0.1, max_length=6):
    nodes = sorted(graph.keys())
    scores = {}

    # Process every source node
    for source in nodes:

        # Initial walks of length 0
        walk_counts = {source: 1}

        # Compute walks of lengths 1 to 6
        for length in range(1, max_length + 1):
            next_counts = {}

            # Extend walks by one edge
            for node, count in walk_counts.items():
                for neighbor in graph[node]:
                    next_counts[neighbor] = (
                        next_counts.get(neighbor, 0) + count
                    )

            walk_counts = next_counts

            # Katz includes lengths 2 through 6
            if length >= 2:
                weight = beta ** length

                for target in nodes:
                    if target <= source:
                        continue

                    # Skip existing edges
                    if target in graph[source]:
                        continue

                    pair = (source, target)
                    paths = walk_counts.get(target, 0)

                    scores[pair] = scores.get(pair, 0) + (
                        weight * paths
                    )

    results = []

    for (u, v), score in scores.items():
        results.append((u, v, score))

    results.sort(key=lambda x: (-x[2], x[0], x[1]))

    return results


# --------------------------------------------------
# DISPLAY TOP K
# --------------------------------------------------

def display_results(title, results, k):
    print("\n-----", title, "-----")
    print("Rank\tNode1\tNode2\tScore")

    for rank, (u, v, score) in enumerate(results[:k], start=1):
        print(f"{rank}\t{u}\t{v}\t{score:.8f}")


# --------------------------------------------------
# SAVE OUTPUT FILE
# --------------------------------------------------

def save_results(filename, title, results, k):
    with open(filename, "w") as file:
        file.write(title + "\n")
        file.write("-" * 50 + "\n")
        file.write("Rank\tNode1\tNode2\tScore\n")

        for rank, (u, v, score) in enumerate(results[:k], start=1):
            file.write(f"{rank}\t{u}\t{v}\t{score:.8f}\n")

    print("Saved:", filename)


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------

def main():
    filename = "contact-high-school-proj-graph.txt"

    # Load graph
    graph = load_graph(filename)

    # Display graph information
    display_graph_info(graph)

    # Find missing edges
    missing_edges = find_nonexistent_edges(graph)

    print("\nNumber of nonexistent edges:", len(missing_edges))

    # Get K from user
    k = int(input("\nEnter K: "))

    # Jaccard
    print("\nCalculating Jaccard scores...")
    jaccard_results = rank_jaccard(graph, missing_edges)

    display_results("TOP JACCARD EDGES", jaccard_results, k)

    save_results(
        "Jaccard.txt",
        "Jaccard Coefficient Results",
        jaccard_results,
        k
    )

    # Katz
    print("\nCalculating Katz scores...")
    katz_results = rank_katz(
        graph,
        missing_edges,
        beta=0.1,
        max_length=6
    )

    display_results("TOP KATZ EDGES", katz_results, k)

    save_results(
        "Katz.txt",
        "Katz Score Results",
        katz_results,
        k
    )

    print("\nPROJECT COMPLETED SUCCESSFULLY!")


# Run program
if __name__ == "__main__":
    main()
