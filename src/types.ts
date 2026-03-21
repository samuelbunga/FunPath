export interface Location {
  name: string;
  lat: number;
  lon: number;
}

export type AlgorithmType = 'bfs' | 'dijkstra' | 'astar';

export interface PathCoord {
  lat: number;
  lon: number;
}

export interface PathResponse {
  found: boolean;
  path: PathCoord[];
  nodes_explored: number;
  total_distance: number;
}
