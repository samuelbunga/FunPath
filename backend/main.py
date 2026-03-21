import math

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from algorithms import run_algorithm
from graph_cache import get_graph, nearest_node

app = FastAPI(title="FunPath API")


class PathRequest(BaseModel):
    origin_lat: float
    origin_lon: float
    dest_lat: float
    dest_lon: float
    algorithm: str  # "dijkstra" or "astar"


class PathResponse(BaseModel):
    found: bool
    path: list[dict]       # [{"lat": ..., "lon": ...}, ...]
    nodes_explored: int
    total_distance: float  # meters


def _midpoint_and_radius(lat1: float, lon1: float, lat2: float, lon2: float) -> tuple[float, float, int]:
    mid_lat = (lat1 + lat2) / 2
    mid_lon = (lon1 + lon2) / 2
    φ1, φ2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((φ2 - φ1) / 2) ** 2 + math.cos(φ1) * math.cos(φ2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    dist_m = 6_371_000 * 2 * math.asin(math.sqrt(a))
    radius_m = max(1000, int(dist_m * 0.6))
    return mid_lat, mid_lon, radius_m


@app.post("/api/find-path", response_model=PathResponse)
def find_path(req: PathRequest):
    mid_lat, mid_lon, radius_m = _midpoint_and_radius(req.origin_lat, req.origin_lon, req.dest_lat, req.dest_lon)
    graph = get_graph(mid_lat, mid_lon, radius_m)

    start = nearest_node(graph, req.origin_lat, req.origin_lon)
    end = nearest_node(graph, req.dest_lat, req.dest_lon)

    result = run_algorithm(graph, start, end, req.algorithm)

    if not result["found"]:
        raise HTTPException(status_code=404, detail="No path found between the given locations.")

    path_coords = [
        {"lat": graph.nodes[n]["y"], "lon": graph.nodes[n]["x"]}
        for n in result["path"]
    ]

    return PathResponse(
        found=True,
        path=path_coords,
        nodes_explored=result["nodes_explored"],
        total_distance=result["total_distance"],
    )


@app.get("/health")
def health():
    return {"status": "ok"}
