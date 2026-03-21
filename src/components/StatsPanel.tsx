import { PathResponse } from '../types';

interface Props {
  result: PathResponse;
}

export default function StatsPanel({ result }: Props) {
  return (
    <div className="p-4 bg-white shadow mt-2">
      <h2 className="font-semibold mb-2">Results</h2>
      <p className="text-sm">Distance: {(result.total_distance / 1609.34).toFixed(2)} mi</p>
      <p className="text-sm">Nodes explored: {result.nodes_explored}</p>
      <p className="text-sm">Path points: {result.path.length}</p>
    </div>
  );
}
