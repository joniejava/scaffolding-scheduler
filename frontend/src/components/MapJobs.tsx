import { useEffect, useRef, useState } from "react";
import maplibregl, { Map, Marker, Popup } from "maplibre-gl";

// API base
const API = (import.meta.env.VITE_API_BASE as string) || "http://127.0.0.1:8001";

// types from /map/markers
type MarkerRow = {
  id: number;
  title: string | null;
  customer_name: string | null;
  site_address: string | null;
  start_dt: string | null;
  lat: number | null;
  lng: number | null;
  phone?: string | null;
  email?: string | null;
};

export default function MapJobs() {
  const divRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<Map | null>(null);
  const [rows, setRows] = useState<MarkerRow[]>([]);
  const [err, setErr] = useState<string>("");

  // fetch markers
  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const res = await fetch(`${API}/map/markers`);
        if (!res.ok) throw new Error(await res.text());
        const data = (await res.json()) as MarkerRow[];
        if (alive) setRows(data.filter(r => Number.isFinite(r.lat) && Number.isFinite(r.lng)));
      } catch (e: any) {
        if (alive) setErr(e.message || String(e));
      }
    })();
    return () => { alive = false; };
  }, []);

  // init map once (OSM raster, no key needed)
  useEffect(() => {
    if (!divRef.current || mapRef.current) return;

    const style = {
      version: 8 as const,
      sources: {
        osm: {
          type: "raster" as const,
          tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
          tileSize: 256,
          attribution: '© OpenStreetMap contributors',
        },
      },
      layers: [
        { id: "osm", type: "raster" as const, source: "osm" },
      ],
    };

    const map = new maplibregl.Map({
      container: divRef.current,
      style,
      center: [-2.129, 53.259], // Macclesfield-ish
      zoom: 10,
    });

    // add simple nav controls
    map.addControl(new maplibregl.NavigationControl({ showZoom: true, showCompass: true }), "top-right");

    mapRef.current = map;
    return () => {
      mapRef.current?.remove();
      mapRef.current = null;
    };
  }, []);

  // add markers when rows change
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // clear previous markers by storing them on the map instance
    (map as any)._markers?.forEach((m: Marker) => m.remove());
    (map as any)._markers = [];

    rows.forEach((r) => {
      if (!Number.isFinite(r.lng) || !Number.isFinite(r.lat)) return;

      const el = document.createElement("div");
      el.style.width = "18px";
      el.style.height = "18px";
      el.style.borderRadius = "50%";
      el.style.background = "#0066ff88";
      el.style.boxShadow = "0 0 0 2px #ffffffcc";

      const html = `
        <div style="font: 14px/1.4 -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif; max-width: 280px;">
          <div style="font-weight:600; margin-bottom:4px;">${r.title || "Job"}</div>
          <div>${r.customer_name ?? ""}</div>
          <div>${r.site_address ?? ""}</div>
          <div>${r.start_dt ? new Date(r.start_dt).toLocaleString() : ""}</div>
          ${r.phone ? `<div>☎ ${r.phone}</div>` : ""}
          ${r.email ? `<div>✉ ${r.email}</div>` : ""}
          <a href="${API}/jobs/${r.id}" target="_blank" rel="noreferrer">Open job</a>
        </div>
      `;
      const popup = new Popup({ offset: 12 }).setHTML(html);
      const marker = new Marker({ element: el }).setLngLat([r.lng!, r.lat!]).setPopup(popup).addTo(map);
      (map as any)._markers.push(marker);
    });

    // fit bounds if we have markers
    if (rows.length) {
      const bounds = new maplibregl.LngLatBounds();
      rows.forEach((r) => bounds.extend([r.lng!, r.lat!]));
      map.fitBounds(bounds, { padding: 60, maxZoom: 14 });
    }
  }, [rows]);

  return (
    <div style={{ border: "1px solid #ddd", borderRadius: 8, overflow: "hidden", marginTop: 12 }}>
      {err && <div style={{ color: "crimson", padding: 8 }}>{err}</div>}
      <div ref={divRef} style={{ height: 420 }} />
    </div>
  );
}

