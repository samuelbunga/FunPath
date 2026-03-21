import { Location, AlgorithmType } from '../types';
import LocationSearch from './LocationSearch';
import AlgorithmSelector from './AlgorithmSelector';

interface Props {
  algorithm: AlgorithmType;
  onAlgorithmChange: (a: AlgorithmType) => void;
  onOriginSelect: (l: Location) => void;
  onDestSelect: (l: Location) => void;
  onRun: () => void;
  loading: boolean;
  error: string | null;
}

export default function Sidebar({ algorithm, onAlgorithmChange, onOriginSelect, onDestSelect, onRun, loading, error }: Props) {
  return (
    <div className="w-72 p-4 bg-white shadow flex flex-col gap-4">
      <h1 className="text-xl font-bold">FunPath</h1>
      <LocationSearch label="Origin" onSelect={onOriginSelect} />
      <LocationSearch label="Destination" onSelect={onDestSelect} />
      <AlgorithmSelector value={algorithm} onChange={onAlgorithmChange} />
      <button
        className="bg-blue-600 text-white rounded p-2 disabled:opacity-50"
        onClick={onRun}
        disabled={loading}
      >
        {loading ? 'Finding path...' : 'Find Path'}
      </button>
      {error && <p className="text-red-500 text-sm">{error}</p>}
    </div>
  );
}
