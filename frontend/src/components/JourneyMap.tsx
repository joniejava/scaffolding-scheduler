import { useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

type MarkerDef = { lat: number; lng: number; label?: string };

type Props = {
  center: [number, number];            // [lat, lng]
  markers: MarkerDef[];                // optional markers (e.g., Home)
  polyline?: string | null;            // OSRM encoded polyline6 for the day
  height?: number;                     // map height in px (default 340 / 260 on mobile via CSS if you prefer)
};

// Decode OSRM polyline6 → [lat,lng][]
// Minimal decoder to avoid extra deps.
function decodePolyline6(str: string): [number, number][] {
  let index = 0, lat = 0, lng = 0;
  const coords: [number, number][] = [];
  const step = () => {
    let result = 0, shift = 0, b: number;
    do {
      b = str.charCodeAt(index++) - 63;
      result |= (b & 0x1f) << shift;
      shift += 5;
    } while (b >= 0x20);
    return (result & 1) ? ~(result >> 1) : (result >> 1);
  };
  while (index < str.length) {
    lat += step();
    lng += step();
    coords.push([lat / 1e6, lng / 1e6]);
  }
  return coords;
}

export default function JourneyMap({ center, markers, polyline, height = 340 }: Props) {
  const divRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!divRef.current) return;
    if (!mapRef.current) {
      mapRef.current = L.map(divRef.current, { center, zoom: 11 });
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap',
      }).addTo(mapRef.current);
      layerRef.current = L.layerGroup().addTo(mapRef.current);
    }
    const map = mapRef.current!;
    const layer = layerRef.current!;

    // clear previous overlays
    layer.clearLayers();

    // markers
    markers.forEach((m, i) => {
      L.marker([m.lat, m.lng]).addTo(layer).bindPopup(m.label || `Stop ${i + 1}`);
    });

    // polyline path
    let line: L.Polyline | undefined;
    if (polyline) {
      const latlngs = decodePolyline6(polyline).map(([la, ln]) => [la, ln] as [number, number]);
      if (latlngs.length) {
        line = L.polyline(latlngs, { weight: 5 }).addTo(layer);
        map.fitBounds(line.getBounds(), { padding: [30, 30] });
      }
    }

    // if no polyline, fit to markers or center
    if (!polyline) {
      if (markers.length) {
        const group = L.featureGroup(markers.map(m => L.marker([m.lat, m.lng])));
        map.fitBounds(group.getBounds(), { padding: [30, 30] });
      } else {
        map.setView(center, 11);
      }
    }

    return () => {
      // do not remove map on unmount of overlays; only when component unmounts
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [center[0], center[1], markers, polyline]);

  // Destroy the map when component unmounts
  useEffect(() => {
    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
    };
  }, []);

  return <div ref={divRef} style={{ width: '100%', height, borderRadius: 8 }} />;
}

