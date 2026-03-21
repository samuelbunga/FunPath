from unittest.mock import patch, MagicMock
import networkx as nx
import pytest

import graph_cache
from graph_cache import get_graph, nearest_node, clear_cache


@pytest.fixture(autouse=True)
def reset_cache():
    """Clear the in-memory cache before each test."""
    clear_cache()


def make_mock_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    G.add_node(1, x=-122.4194, y=37.7749)
    G.add_node(2, x=-122.4180, y=37.7760)
    G.add_edge(1, 2, length=200.0)
    return G


# ---------------------------------------------------------------------------
# get_graph
# ---------------------------------------------------------------------------

class TestGetGraph:
    def test_returns_graph(self):
        with patch("graph_cache.ox.graph_from_point", return_value=make_mock_graph()) as mock_fetch:
            result = get_graph(37.7749, -122.4194)
            assert isinstance(result, nx.MultiDiGraph)
            mock_fetch.assert_called_once()

    def test_caches_on_second_call(self):
        with patch("graph_cache.ox.graph_from_point", return_value=make_mock_graph()) as mock_fetch:
            get_graph(37.7749, -122.4194)
            get_graph(37.7749, -122.4194)
            assert mock_fetch.call_count == 1

    def test_different_coords_fetch_separately(self):
        with patch("graph_cache.ox.graph_from_point", return_value=make_mock_graph()) as mock_fetch:
            get_graph(37.7749, -122.4194)
            get_graph(40.7128, -74.0060)
            assert mock_fetch.call_count == 2

    def test_different_radius_fetches_separately(self):
        with patch("graph_cache.ox.graph_from_point", return_value=make_mock_graph()) as mock_fetch:
            get_graph(37.7749, -122.4194, radius_m=500)
            get_graph(37.7749, -122.4194, radius_m=1000)
            assert mock_fetch.call_count == 2

    def test_passes_correct_args_to_osmnx(self):
        with patch("graph_cache.ox.graph_from_point", return_value=make_mock_graph()) as mock_fetch:
            get_graph(37.7749, -122.4194, radius_m=800)
            mock_fetch.assert_called_once_with((37.7749, -122.4194), dist=800, network_type="drive")


# ---------------------------------------------------------------------------
# nearest_node
# ---------------------------------------------------------------------------

class TestNearestNode:
    def test_returns_node_id(self):
        graph = make_mock_graph()
        with patch("graph_cache.ox.nearest_nodes", return_value=1) as mock_nn:
            result = nearest_node(graph, 37.7749, -122.4194)
            assert result == 1
            mock_nn.assert_called_once_with(graph, -122.4194, 37.7749)

    def test_lon_lat_order(self):
        """OSMnx expects (graph, lon, lat) — verify we pass them in the right order."""
        graph = make_mock_graph()
        with patch("graph_cache.ox.nearest_nodes") as mock_nn:
            nearest_node(graph, lat=10.0, lon=20.0)
            args = mock_nn.call_args[0]
            assert args[1] == 20.0  # lon
            assert args[2] == 10.0  # lat


# ---------------------------------------------------------------------------
# clear_cache
# ---------------------------------------------------------------------------

class TestClearCache:
    def test_clear_forces_refetch(self):
        with patch("graph_cache.ox.graph_from_point", return_value=make_mock_graph()) as mock_fetch:
            get_graph(37.7749, -122.4194)
            clear_cache()
            get_graph(37.7749, -122.4194)
            assert mock_fetch.call_count == 2
