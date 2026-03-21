import osmnx as ox
import networkx as nx

# In-memory cache: key -> graph
_cache: dict[str, nx.MultiDiGraph] = {}


def _cache_key(lat: float, lon: float, radius_m: int) -> str:
    return f"{lat:.4f},{lon:.4f},{radius_m}"


def get_graph(lat: float, lon: float, radius_m: int = 1000) -> nx.MultiDiGraph:
    """
    Return a drivable road network graph centered at (lat, lon)
    within radius_m meters. Fetched from OpenStreetMap via OSMnx
    and cached in memory for the lifetime of the process.
    """
    key = _cache_key(lat, lon, radius_m)
    if key not in _cache:
        graph = ox.graph_from_point((lat, lon), dist=radius_m, network_type="drive")
        _cache[key] = graph
    return _cache[key]


def nearest_node(graph: nx.MultiDiGraph, lat: float, lon: float) -> int:
    """Return the graph node closest to the given coordinates."""
    return min(
        graph.nodes,
        key=lambda n: (graph.nodes[n]["y"] - lat) ** 2 + (graph.nodes[n]["x"] - lon) ** 2,
    )


def clear_cache() -> None:
    """Clear all cached graphs (useful for testing)."""
    _cache.clear()
