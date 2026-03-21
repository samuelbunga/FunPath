import { useState } from 'react';
import { Location, AlgorithmType, PathResponse } from './types';
import Sidebar from './components/Sidebar';
import MapView from './components/MapView';
import StatsPanel from './components/StatsPanel';

export default function App() {
  const [origin, setOrigin] = useState<Location | null>(null);
  const [destination, setDestination] = useState<Location | null>(null);
  const [algorithm, setAlgorithm] = useState<AlgorithmType>('dijkstra');
  const [result, setResult] = useState<PathResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    if (!origin || !destination) {
      setError('Please select both origin and destination.');
      return;
    }
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await fetch('/api/find-path', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          origin_lat: origin.lat,
          origin_lon: origin.lon,
          dest_lat: destination.lat,
          dest_lon: destination.lon,
          algorithm,
        }),
      });
      if (!res.ok) throw new Error('No path found.');
      const data: PathResponse = await res.json();
      setResult(data);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Something went wrong.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-screen">
      <div className="flex flex-col">
        <Sidebar
          algorithm={algorithm}
          onAlgorithmChange={setAlgorithm}
          onOriginSelect={setOrigin}
          onDestSelect={setDestination}
          onRun={handleRun}
          loading={loading}
          error={error}
        />
        {result && <StatsPanel result={result} />}
      </div>
      <div className="flex-1">
        <MapView origin={origin} destination={destination} path={result?.path ?? []} />
      </div>
    </div>
  );
}
