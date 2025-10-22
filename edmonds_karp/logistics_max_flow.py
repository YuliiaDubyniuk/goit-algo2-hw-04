from collections import deque
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


G = nx.DiGraph()

# adding edges with their capacity
edges = [
    (0, 2, 25),  # Hub 1 -> Warehouse 1
    (0, 3, 20),  # Hub 1 -> Warehouse 2
    (0, 4, 15),  # Hub 1 -> Warehouse 3
    (1, 4, 15),  # Hub 2 -> Warehouse 3
    (1, 5, 30),  # Hub 2 -> Warehouse 4
    (1, 3, 10),  # Hub 2 -> Warehouse 2
    (2, 6, 15),  # Warehouse 1 -> Store 1
    (2, 7, 10),  # Warehouse 1 -> Store 2
    (2, 8, 20),  # Warehouse 1 -> Store 3
    (3, 9, 15),  # Warehouse 2 -> Store 4
    (3, 10, 10),  # Warehouse 2 -> Store 5
    (3, 11, 25),  # Warehouse 2 -> Store 6
    (4, 12, 20),  # Warehouse 3 -> Store 7
    (4, 13, 15),  # Warehouse 3 -> Store 8
    (4, 14, 10),  # Warehouse 3 -> Store 9
    (5, 15, 20),  # Warehouse 4 -> Store 10
    (5, 16, 10),  # Warehouse 4 -> Store 11
    (5, 17, 15),  # Warehouse 4 -> Store 12
    (5, 18, 5),  # Warehouse 4 -> Store 13
    (5, 19, 10),  # Warehouse 4 -> Store 14
]

G.add_weighted_edges_from(edges)

# add super-source and super-sink to graph to calculate max logistic flow
S = G.number_of_nodes()         # super-source
T = G.number_of_nodes() + 1     # super-sink
G.add_node(S)
G.add_node(T)

# connect super-source to both hubs
capacity_to_hub1 = sum(c for u, v, c in edges if u == 0)
capacity_to_hub2 = sum(c for u, v, c in edges if u == 1)
G.add_edge(S, 0, weight=capacity_to_hub1)
G.add_edge(S, 1, weight=capacity_to_hub2)

# connect all stores to super-sink
for store in range(6, 20):
    total_in = sum(c for u, v, c in edges if v == store)
    G.add_edge(store, T, weight=total_in)

# capacity matrix for logistic paths
NUM_NODES = G.number_of_nodes()
capacity_matrix = np.zeros((NUM_NODES, NUM_NODES), dtype=int)

for (u, v, data) in G.edges(data=True):
    capacity_matrix[u][v] = data['weight']


labels = {
    0: "Hub 1", 1: "Hub 2",
    2: "Warehouse 1", 3: "Warehouse 2", 4: "Warehouse 3", 5: "Warehouse 4",
    6: "Store 1", 7: "Store 2", 8: "Store 3",
    9: "Store 4", 10: "Store 5", 11: "Store 6",
    12: "Store 7", 13: "Store 8", 14: "Store 9",
    15: "Store 10", 16: "Store 11", 17: "Store 12",
    18: "Store 13", 19: "Store 14", S: "SuperSource", T: "SuperSink"
}

# nodes positioning
pos = {
    S: (1.5, 3.5), 0: (0, 3), 1: (3, 3),
    2: (0, 2), 3: (2, 2), 4: (1, 1.5), 5: (3, 1.5),
    6: (0, 1), 7: (0.5, 1), 8: (1, 1),
    9: (1.5, 1), 10: (2, 1), 11: (2.5, 1),
    12: (0.5, 0.5), 13: (1, 0.5), 14: (1.5, 0.5),
    15: (2, 0.5), 16: (2.5, 0.5), 17: (3, 0.5),
    18: (3.5, 0.5), 19: (4, 0.5), T: (1.5, -1)
}

# draw graph
plt.figure(figsize=(13, 7))
nx.draw(G, pos, labels=labels, with_labels=True, node_size=2000,
        node_color="skyblue", font_size=8, font_weight="bold", arrows=True)
edge_labels = nx.get_edge_attributes(G, 'weight')
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)
plt.title("Logistics Flow Network (with SuperSource & SuperSink)")
plt.show()


def bfs(capacity_matrix: list, flow_matrix: list, source: int, sink: int, parent: list) -> bool:
    """BFS helper for finding an augmenting path in the residual network."""
    visited = [False] * len(capacity_matrix)
    queue = deque([source])
    visited[source] = True

    while queue:
        current_node = queue.popleft()

        for neighbor in range(len(capacity_matrix)):
            # verify if the channel still has available capacity
            if not visited[neighbor] and capacity_matrix[current_node][neighbor] - flow_matrix[current_node][neighbor] > 0:
                parent[neighbor] = current_node
                visited[neighbor] = True
                if neighbor == sink:
                    return True
                queue.append(neighbor)

    return False


def edmonds_karp(capacity_matrix: list, source: int, sink: int) -> tuple[int, list]:
    """Compute the maximum flow in a flow network using the Edmonds-Karp algorithm."""
    num_nodes = len(capacity_matrix)
    # initialize the flow matrix with zeros
    flow_matrix = [[0] * num_nodes for _ in range(num_nodes)]
    parent = [-1] * num_nodes
    max_flow = 0

    # keep adding flow while augmenting paths are found
    while bfs(capacity_matrix, flow_matrix, source, sink, parent):
        # finding the minimum capacity along the found path (bottleneck)
        path_flow = float('Inf')
        current_node = sink

        while current_node != source:
            previous_node = parent[current_node]
            path_flow = min(
                path_flow, capacity_matrix[previous_node][current_node] - flow_matrix[previous_node][current_node])
            current_node = previous_node

        # update the flow along the path, taking the reverse flow into account
        current_node = sink
        while current_node != source:
            previous_node = parent[current_node]
            flow_matrix[previous_node][current_node] += path_flow
            flow_matrix[current_node][previous_node] -= path_flow
            current_node = previous_node

        # increase the maximum flow
        max_flow += path_flow

    return max_flow, flow_matrix


# computing the maximum flow in the logistics network
max_flow, flow_matrix = edmonds_karp(capacity_matrix, S, T)
print(f"Max flow: {max_flow}")

# creating table with hub -> store results
results = []
for hub in [0, 1]:
    for warehouse in range(2, 6):
        if capacity_matrix[hub][warehouse] > 0:  # hub to warehouse link exists
            for store in range(6, 20):
                # warehouse to store link exists
                if capacity_matrix[warehouse][store] > 0:
                    # compute flow value if any flow reached this store
                    flow_value = min(
                        flow_matrix[hub][warehouse],
                        flow_matrix[warehouse][store]
                    )
                    results.append([
                        f"Hub {hub+1}",
                        f"Store {store-5}",
                        flow_value
                    ])

df = pd.DataFrame(results, columns=[
                  "Hub", "Store", "Actual Flow (units)"])
df.to_csv("terminal_store_deliveries.csv", index=False, encoding='utf-8-sig')
