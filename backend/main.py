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
    radius_m: int = 1000


class PathResponse(BaseModel):
    found: bool
    path: list[dict]       # [{"lat": ..., "lon": ...}, ...]
    nodes_explored: int
    total_distance: float  # meters


@app.post("/api/find-path", response_model=PathResponse)
def find_path(req: PathRequest):
    graph = get_graph(req.origin_lat, req.origin_lon, req.radius_m)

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
