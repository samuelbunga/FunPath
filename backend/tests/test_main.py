from unittest.mock import patch
import networkx as nx
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def make_mock_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    G.add_node(1, x=-122.4194, y=37.7749)
    G.add_node(2, x=-122.4180, y=37.7760)
    G.add_edge(1, 2, length=200.0)
    return G


MOCK_RESULT = {
    "found": True,
    "path": [1, 2],
    "nodes_explored": 2,
    "total_distance": 200.0,
}

MOCK_RESULT_NOT_FOUND = {
    "found": False,
    "path": [],
    "nodes_explored": 3,
    "total_distance": 0.0,
}

BASE_PAYLOAD = {
    "origin_lat": 37.7749,
    "origin_lon": -122.4194,
    "dest_lat": 37.7760,
    "dest_lon": -122.4180,
    "algorithm": "dijkstra",
}


# ---------------------------------------------------------------------------
# /health
# ---------------------------------------------------------------------------

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# POST /api/find-path
# ---------------------------------------------------------------------------

class TestFindPath:
    def _mock_all(self, mock_run, mock_nearest, mock_get):
        mock_get.return_value = make_mock_graph()
        mock_nearest.return_value = 1
        mock_run.return_value = MOCK_RESULT

    @patch("main.run_algorithm")
    @patch("main.nearest_node")
    @patch("main.get_graph")
    def test_returns_200_on_success(self, mock_get, mock_nearest, mock_run):
        self._mock_all(mock_run, mock_nearest, mock_get)
        response = client.post("/api/find-path", json=BASE_PAYLOAD)
        assert response.status_code == 200

    @patch("main.run_algorithm")
    @patch("main.nearest_node")
    @patch("main.get_graph")
    def test_response_shape(self, mock_get, mock_nearest, mock_run):
        self._mock_all(mock_run, mock_nearest, mock_get)
        data = client.post("/api/find-path", json=BASE_PAYLOAD).json()
        assert data["found"] is True
        assert isinstance(data["path"], list)
        assert isinstance(data["nodes_explored"], int)
        assert isinstance(data["total_distance"], float)

    @patch("main.run_algorithm")
    @patch("main.nearest_node")
    @patch("main.get_graph")
    def test_path_coords_have_lat_lon(self, mock_get, mock_nearest, mock_run):
        self._mock_all(mock_run, mock_nearest, mock_get)
        data = client.post("/api/find-path", json=BASE_PAYLOAD).json()
        for point in data["path"]:
            assert "lat" in point
            assert "lon" in point

    @patch("main.run_algorithm")
    @patch("main.nearest_node")
    @patch("main.get_graph")
    def test_404_when_no_path(self, mock_get, mock_nearest, mock_run):
        mock_get.return_value = make_mock_graph()
        mock_nearest.return_value = 1
        mock_run.return_value = MOCK_RESULT_NOT_FOUND
        response = client.post("/api/find-path", json=BASE_PAYLOAD)
        assert response.status_code == 404

    @patch("main.run_algorithm")
    @patch("main.nearest_node")
    @patch("main.get_graph")
    def test_astar_algorithm(self, mock_get, mock_nearest, mock_run):
        self._mock_all(mock_run, mock_nearest, mock_get)
        payload = {**BASE_PAYLOAD, "algorithm": "astar"}
        response = client.post("/api/find-path", json=payload)
        assert response.status_code == 200
        mock_run.assert_called_once()
        assert mock_run.call_args[0][3] == "astar"

    def test_missing_required_fields_returns_422(self):
        response = client.post("/api/find-path", json={"origin_lat": 37.7749})
        assert response.status_code == 422
