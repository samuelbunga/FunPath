import { useEffect } from 'react';
import { MapContainer, TileLayer, Polyline, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import { PathCoord, Location } from '../types';

import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png';
import markerIcon from 'leaflet/dist/images/marker-icon.png';
import markerShadow from 'leaflet/dist/images/marker-shadow.png';

// Fix broken Leaflet marker icons in Vite
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({ iconUrl: markerIcon, iconRetinaUrl: markerIcon2x, shadowUrl: markerShadow });

function PanTo({ location }: { location: Location | null }) {
  const map = useMap();
  useEffect(() => {
    if (location) map.setView([location.lat, location.lon], 13);
  }, [location, map]);
  return null;
}

interface Props {
  origin: Location | null;
  destination: Location | null;
  path: PathCoord[];
}

export default function MapView({ origin, destination, path }: Props) {
  const polyline = path.map((p) => [p.lat, p.lon] as [number, number]);

  return (
    <MapContainer center={[37.7749, -122.4194]} zoom={13} className="h-full w-full">
      <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      <PanTo location={origin} />
      {origin && (
        <Marker position={[origin.lat, origin.lon]}>
          <Popup>Origin: {origin.name}</Popup>
        </Marker>
      )}
      {destination && (
        <Marker position={[destination.lat, destination.lon]}>
          <Popup>Destination: {destination.name}</Popup>
        </Marker>
      )}
      {polyline.length > 0 && <Polyline positions={polyline} color="blue" />}
    </MapContainer>
  );
}
