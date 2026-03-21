import math
import pytest
import networkx as nx

from algorithms import bfs, dijkstra, astar, run_algorithm


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def make_graph() -> nx.MultiDiGraph:
    """
    Simple 4-node graph:

        A --(100m)-- B --(200m)-- C
                      |
                    (50m)
                      |
                      D --(50m)-- C

    Shortest A->C: A->B->D->C = 200m
    """
    G = nx.MultiDiGraph()

    nodes = {
        "A": {"x": 0.0,   "y": 0.0},
        "B": {"x": 0.001, "y": 0.0},
        "C": {"x": 0.002, "y": 0.0},
        "D": {"x": 0.001, "y": 0.0005},
    }
    for n, data in nodes.items():
        G.add_node(n, **data)

    edges = [
        ("A", "B", 100),
        ("B", "A", 100),
        ("B", "C", 200),
        ("C", "B", 200),
        ("B", "D", 50),
        ("D", "B", 50),
        ("D", "C", 50),
        ("C", "D", 50),
    ]
    for u, v, length in edges:
        G.add_edge(u, v, length=length)

    return G


@pytest.fixture
def graph():
    return make_graph()


# ---------------------------------------------------------------------------
# BFS
# ---------------------------------------------------------------------------

class TestBFS:
    def test_finds_path(self, graph):
        result = bfs(graph, "A", "C")
        assert result["found"] is True

    def test_path_starts_and_ends_correctly(self, graph):
        result = bfs(graph, "A", "C")
        assert result["path"][0] == "A"
        assert result["path"][-1] == "C"

    def test_same_node(self, graph):
        result = bfs(graph, "A", "A")
        assert result["found"] is True
        assert result["path"] == ["A"]

    def test_no_path(self, graph):
        graph.add_node("Z", x=1.0, y=1.0)
        result = bfs(graph, "A", "Z")
        assert result["found"] is False
        assert result["path"] == []

    def test_nodes_explored_positive(self, graph):
        result = bfs(graph, "A", "C")
        assert result["nodes_explored"] > 0


# ---------------------------------------------------------------------------
# Dijkstra
# ---------------------------------------------------------------------------

class TestDijkstra:
    def test_finds_path(self, graph):
        result = dijkstra(graph, "A", "C")
        assert result["found"] is True

    def test_shortest_path(self, graph):
        result = dijkstra(graph, "A", "C")
        assert result["total_distance"] == pytest.approx(200.0)

    def test_path_starts_and_ends_correctly(self, graph):
        result = dijkstra(graph, "A", "C")
        assert result["path"][0] == "A"
        assert result["path"][-1] == "C"

    def test_same_node(self, graph):
        result = dijkstra(graph, "A", "A")
        assert result["found"] is True
        assert result["total_distance"] == pytest.approx(0.0)
        assert result["path"] == ["A"]

    def test_no_path(self, graph):
        graph.add_node("Z", x=1.0, y=1.0)
        result = dijkstra(graph, "A", "Z")
        assert result["found"] is False
        assert result["path"] == []

    def test_nodes_explored_positive(self, graph):
        result = dijkstra(graph, "A", "C")
        assert result["nodes_explored"] > 0


# ---------------------------------------------------------------------------
# A*
# ---------------------------------------------------------------------------

class TestAstar:
    def test_finds_path(self, graph):
        result = astar(graph, "A", "C")
        assert result["found"] is True

    def test_shortest_path(self, graph):
        result = astar(graph, "A", "C")
        assert result["total_distance"] == pytest.approx(200.0)

    def test_path_starts_and_ends_correctly(self, graph):
        result = astar(graph, "A", "C")
        assert result["path"][0] == "A"
        assert result["path"][-1] == "C"

    def test_same_node(self, graph):
        result = astar(graph, "A", "A")
        assert result["found"] is True
        assert result["total_distance"] == pytest.approx(0.0)
        assert result["path"] == ["A"]

    def test_no_path(self, graph):
        graph.add_node("Z", x=1.0, y=1.0)
        result = astar(graph, "A", "Z")
        assert result["found"] is False
        assert result["path"] == []

    def test_nodes_explored_positive(self, graph):
        result = astar(graph, "A", "C")
        assert result["nodes_explored"] > 0


# ---------------------------------------------------------------------------
# Astar explores fewer nodes than Dijkstra
# ---------------------------------------------------------------------------

def test_astar_explores_fewer_nodes_than_dijkstra(graph):
    d = dijkstra(graph, "A", "C")
    a = astar(graph, "A", "C")
    assert a["nodes_explored"] <= d["nodes_explored"]


# ---------------------------------------------------------------------------
# run_algorithm dispatcher
# ---------------------------------------------------------------------------

class TestRunAlgorithm:
    def test_bfs_dispatch(self, graph):
        result = run_algorithm(graph, "A", "C", "bfs")
        assert result["found"] is True

    def test_dijkstra_dispatch(self, graph):
        result = run_algorithm(graph, "A", "C", "dijkstra")
        assert result["found"] is True

    def test_astar_dispatch(self, graph):
        result = run_algorithm(graph, "A", "C", "astar")
        assert result["found"] is True

    def test_unknown_algorithm_raises(self, graph):
        with pytest.raises(ValueError, match="Unknown algorithm"):
            run_algorithm(graph, "A", "C", "dfs")
