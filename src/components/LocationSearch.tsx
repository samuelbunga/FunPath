import { useState } from 'react';
import { Location } from '../types';

interface Props {
  label: string;
  onSelect: (location: Location) => void;
}

export default function LocationSearch({ label, onSelect }: Props) {
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<string | null>(null);
  const [notFound, setNotFound] = useState(false);

  async function search() {
    if (!query.trim()) return;
    setNotFound(false);
    const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(query)}&format=json&limit=1`;
    const res = await fetch(url);
    const data = await res.json();
    if (data.length > 0) {
      const loc: Location = { name: data[0].display_name, lat: parseFloat(data[0].lat), lon: parseFloat(data[0].lon) };
      onSelect(loc);
      setSelected(loc.name);
    } else {
      setNotFound(true);
    }
  }

  return (
    <div>
      <label className="block text-sm font-medium mb-1">{label}</label>
      <div className="flex gap-2">
        <input
          className="flex-1 border rounded p-2 text-sm"
          placeholder="Search location..."
          value={query}
          onChange={(e) => { setQuery(e.target.value); setSelected(null); }}
          onKeyDown={(e) => e.key === 'Enter' && search()}
        />
        <button className="border rounded px-3 text-sm" onClick={search}>Go</button>
      </div>
      {selected && <p className="text-xs text-green-600 mt-1 truncate">{selected}</p>}
      {notFound && <p className="text-xs text-red-500 mt-1">Location not found.</p>}
    </div>
  );
}
