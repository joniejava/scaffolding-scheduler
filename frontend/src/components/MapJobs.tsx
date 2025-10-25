// frontend/src/components/MapJobs.tsx
import { API } from "../lib/api";
import { useEffect, useRef, useState } from "react";
import maplibregl, { Map, Marker, Popup } from "maplibre-gl";

type MarkerRow = {
  phase_id: number;
  job_id: number;
  title?: string | null;
  address?: string | null;
  status?: string | null;
  type?: string | null;
  start?: string | null;
  end?: string | null;
  customer_name?: string | null;
  lat: number;
  lng: number;
};

// API base (no stray backslashes please!)

// Macclesfield SK10 (lng, lat)
const CENTER: [number, number] = [-2.1296, 53.2707];
const DEFAULT_ZOOM = 12;

export default function MapJobs() {
  const divRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<Map | null>(null);
  const markersRef = useRef<Marker[]>([]);
  const [rows, setRows] = useState<MarkerRow[]>([]);
  const [err, setErr] = useState<string | null>(null);

  // 1) Init / teardown map once
  useEffect(() => {
    if (!divRef.current || mapRef.current) return;

    mapRef.current = new maplibregl.Map({
      container: divRef.current,
      center: CENTER,
      zoom: DEFAULT_ZOOM,
      style: {
        version: 8,
        sources: {
          osm: {
            type: "raster",
            tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
            tileSize: 256,
            attribution: "© OpenStreetMap contributors",
          },
        },
        layers: [{ id: "osm", type: "raster", source: "osm" }],
      },
    });

    mapRef.current.addControl(new maplibregl.NavigationControl(), "top-right");

    return () => {
      markersRef.current.forEach(m => m.remove());
      markersRef.current = [];
      mapRef.current?.remove();
      mapRef.current = null;
    };
  }, []);

  // 2) Fetch markers
  useEffect(() => {
    (async () => {
      try {
        setErr(null);
        const res = await fetch(`${API}/map/markers`);
        if (!res.ok) throw new Error(await res.text());
        const data: MarkerRow[] = await res.json();
        setRows(data || []);
      } catch (e: any) {
        setErr(e.message || "Failed to load markers");
      }
    })();
  }, []);

  // 3) Render markers whenever rows change
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // clear old
    markersRef.current.forEach(m => m.remove());
    markersRef.current = [];

    rows.forEach(r => {
      // custom marker element
      const el = document.createElement("div");
      el.style.width = "18px";
      el.style.height = "18px";
      el.style.borderRadius = "50%";
      el.style.border = "2px solid #111";
      el.style.background = "#0af";
      el.style.boxShadow = "0 0 0 2px rgba(255,255,255,0.9)";
      el.style.cursor = "pointer";

      const html = `
        <div style="font: 14px/1.4 -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif; max-width: 280px;">
          <div style="font-weight:600; margin-bottom:4px;">${r.title || "Job"}</div>
          <div>${r.address || ""}</div>
          <div style="opacity:.7; margin-top:4px;">${(r.start || "").replace("T"," ")} → ${(r.end || "").replace("T"," ")}</div>
          <div style="opacity:.7;">${r.customer_name || ""}</div>
        </div>`;

      const popup = new Popup({ offset: 12 }).setHTML(html);
      const mk = new Marker({ element: el }).setLngLat([r.lng, r.lat]).setPopup(popup).addTo(map);
      markersRef.current.push(mk);
    });
  }, [rows]);

  return (
    <div style={{ border: "1px solid #ddd", borderRadius: 8, overflow: "hidden", marginTop: 12 }}>
      {err && <div style={{ color: "crimson", padding: 8 }}>{err}</div>}
      <div ref={divRef} style={{ height: 420 }} />
    </div>
  );
}

