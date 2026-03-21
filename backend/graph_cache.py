import os
import logging

import osmnx as ox
import networkx as nx

logger = logging.getLogger("uvicorn.error")

# OSMnx HTTP cache — stores raw Overpass API responses as JSON files.
# Mount this as a Docker volume to persist across restarts:
#   docker run -v $(pwd)/.cache:/app/.cache -p 8000:8000 funpath-backend
CACHE_DIR = os.environ.get("GRAPH_CACHE_DIR", os.path.join(os.path.dirname(__file__), ".cache"))
os.makedirs(CACHE_DIR, exist_ok=True)
ox.settings.use_cache = True
ox.settings.cache_folder = CACHE_DIR

# In-memory cache: key -> graph (avoids rebuilding within the same session)
_memory: dict[str, nx.MultiDiGraph] = {}


def _cache_key(lat: float, lon: float, radius_m: int) -> str:
    return f"{lat:.4f},{lon:.4f},{radius_m}"


def get_graph(lat: float, lon: float, radius_m: int = 1000) -> nx.MultiDiGraph:
    key = _cache_key(lat, lon, radius_m)

    if key in _memory:
        logger.info(f"[cache] Memory hit: {key}")
        return _memory[key]

    cache_files = os.listdir(CACHE_DIR)
    if cache_files:
        logger.info(f"[cache] HTTP cache found ({len(cache_files)} files) — rebuilding graph without network request: {key}")
    else:
        logger.info(f"[cache] No HTTP cache — fetching from OpenStreetMap: {key}")

    _memory[key] = ox.graph_from_point((lat, lon), dist=radius_m, network_type="drive")
    logger.info(f"[cache] Graph ready and stored in memory: {key}")
    return _memory[key]


def nearest_node(graph: nx.MultiDiGraph, lat: float, lon: float) -> int:
    """Return the graph node closest to the given coordinates."""
    return min(
        graph.nodes,
        key=lambda n: (graph.nodes[n]["y"] - lat) ** 2 + (graph.nodes[n]["x"] - lon) ** 2,
    )


def clear_cache() -> None:
    """Clear the in-memory cache (does not delete HTTP cache files)."""
    _memory.clear()
