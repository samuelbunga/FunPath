import heapq
import math
from collections import deque
from typing import Any

import networkx as nx


def _reconstruct_path(came_from: dict, start: Any, end: Any) -> list:
    path = []
    node = end
    while node != start:
        path.append(node)
        node = came_from[node]
    path.append(start)
    path.reverse()
    return path


def _edge_length(graph: nx.Graph, u: Any, v: Any) -> float:
    data = graph[u][v]
    if 0 in data:  # MultiDiGraph: data is AtlasView({edge_key: edge_attrs})
        data = data[0]
    return data.get("length", 1.0)


def _heuristic(graph: nx.Graph, u: Any, v: Any) -> float:
    """Haversine distance (meters) between two nodes."""
    lat1 = math.radians(graph.nodes[u]["y"])
    lon1 = math.radians(graph.nodes[u]["x"])
    lat2 = math.radians(graph.nodes[v]["y"])
    lon2 = math.radians(graph.nodes[v]["x"])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6_371_000 * 2 * math.asin(math.sqrt(a))


def bfs(graph: nx.Graph, start: Any, end: Any) -> dict:
    visited = {start}
    came_from = {start: None}
    queue = deque([start])
    nodes_explored = 0

    while queue:
        node = queue.popleft()
        nodes_explored += 1

        if node == end:
            path = _reconstruct_path(came_from, start, end)
            return {"found": True, "path": path, "nodes_explored": nodes_explored, "total_distance": _path_length(graph, path)}

        for neighbor in graph.neighbors(node):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = node
                queue.append(neighbor)

    return {"found": False, "path": [], "nodes_explored": nodes_explored, "total_distance": 0.0}


def _path_length(graph: nx.Graph, path: list) -> float:
    return sum(_edge_length(graph, path[i], path[i + 1]) for i in range(len(path) - 1))


def dijkstra(graph: nx.Graph, start: Any, end: Any) -> dict:
    dist = {start: 0.0}
    came_from = {start: None}
    heap = [(0.0, start)]
    visited = set()
    nodes_explored = 0

    while heap:
        cost, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        nodes_explored += 1

        if node == end:
            path = _reconstruct_path(came_from, start, end)
            return {"found": True, "path": path, "nodes_explored": nodes_explored, "total_distance": cost}

        for neighbor in graph.neighbors(node):
            new_cost = cost + _edge_length(graph, node, neighbor)
            if new_cost < dist.get(neighbor, float("inf")):
                dist[neighbor] = new_cost
                came_from[neighbor] = node
                heapq.heappush(heap, (new_cost, neighbor))

    return {"found": False, "path": [], "nodes_explored": nodes_explored, "total_distance": 0.0}


def astar(graph: nx.Graph, start: Any, end: Any) -> dict:
    g_score = {start: 0.0}
    came_from = {start: None}
    heap = [(_heuristic(graph, start, end), start)]
    visited = set()
    nodes_explored = 0

    while heap:
        _, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)
        nodes_explored += 1

        if node == end:
            path = _reconstruct_path(came_from, start, end)
            return {"found": True, "path": path, "nodes_explored": nodes_explored, "total_distance": g_score[node]}

        for neighbor in graph.neighbors(node):
            tentative_g = g_score[node] + _edge_length(graph, node, neighbor)
            if tentative_g < g_score.get(neighbor, float("inf")):
                g_score[neighbor] = tentative_g
                came_from[neighbor] = node
                f = tentative_g + _heuristic(graph, neighbor, end)
                heapq.heappush(heap, (f, neighbor))

    return {"found": False, "path": [], "nodes_explored": nodes_explored, "total_distance": 0.0}


ALGORITHMS = {
    "bfs": bfs,
    "dijkstra": dijkstra,
    "astar": astar,
}


def run_algorithm(graph: nx.Graph, start: Any, end: Any, algorithm: str) -> dict:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm '{algorithm}'. Choose from: {list(ALGORITHMS)}")
    return ALGORITHMS[algorithm](graph, start, end)
