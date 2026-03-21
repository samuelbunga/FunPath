import { AlgorithmType } from '../types';

interface Props {
  value: AlgorithmType;
  onChange: (value: AlgorithmType) => void;
}

export default function AlgorithmSelector({ value, onChange }: Props) {
  return (
    <div>
      <label className="block text-sm font-medium mb-1">Algorithm</label>
      <select
        className="w-full border rounded p-2"
        value={value}
        onChange={(e) => onChange(e.target.value as AlgorithmType)}
      >
        <option value="bfs">BFS</option>
        <option value="dijkstra">Dijkstra</option>
        <option value="astar">A*</option>
      </select>
    </div>
  );
}
