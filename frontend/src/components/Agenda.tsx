// src/components/Agenda.tsx
import { useEffect, useState } from "react";

type AgendaRow = {
  phase_id: number;
  job_id: number;
  job_title: string;
  address: string;
  type: string;
  status: string;
  start: string;
  end: string;
  crew_name?: string | null;
};

type AgendaResp = {
  waiting_up: AgendaRow[];
  waiting_down: AgendaRow[];
};

const apiBase = (import.meta.env.VITE_API_BASE as string) || "http://127.0.0.1:8001";

function fmt(dt?: string) {
  if (!dt) return "";
  // quick human-ish format; assumes UTC stored as naive
  const d = new Date(dt);
  return d.toLocaleString();
}

export default function Agenda() {
  const [data, setData] = useState<AgendaResp | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  async function load() {
    setLoading(true);
    setErr("");
    try {
      const res = await fetch(`${apiBase}/phases/agenda`);
      if (!res.ok) throw new Error(await res.text());
      const json = (await res.json()) as AgendaResp;
      setData(json);
    } catch (e: any) {
      setErr(e.message || "Failed to load agenda");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  const Section = ({ title, rows }: { title: string; rows: AgendaRow[] }) => (
    <div style={{ border: "1px solid #ddd", borderRadius: 8, padding: 12, marginBottom: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <h3 style={{ margin: 0 }}>{title}</h3>
        <small>{rows.length} item(s)</small>
      </div>
      {rows.length === 0 ? (
        <div style={{ color: "#777", paddingTop: 8 }}>Nothing queued.</div>
      ) : (
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {rows.map((r) => (
            <li key={r.phase_id} style={{ padding: "8px 0", borderBottom: "1px solid #eee" }}>
              <div style={{ fontWeight: 600 }}>{r.job_title} · #{r.job_id}</div>
              <div style={{ fontSize: 14, color: "#555" }}>{r.address}</div>
              <div style={{ fontSize: 13, color: "#666" }}>
                {r.type} → {r.status} · {fmt(r.start)} – {fmt(r.end)} {r.crew_name ? `· ${r.crew_name}` : ""}
              </div>
              <div style={{ marginTop: 6, display: "flex", gap: 8, flexWrap: "wrap" }}>
                <a href={`${apiBase}/phases/${r.phase_id}/photos`} target="_blank" rel="noreferrer">View photos (JSON)</a>
                <a href={`${apiBase}/phases/${r.phase_id}/photos/latest`} target="_blank" rel="noreferrer">Open latest photo</a>
                <a href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(r.address)}`} target="_blank" rel="noreferrer">
                  Open in Maps
                </a>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );

  return (
    <section style={{ marginTop: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2 style={{ margin: 0 }}>Agenda (next 7 days)</h2>
        <button onClick={load} disabled={loading}>{loading ? "Refreshing…" : "Refresh"}</button>
      </div>
      {err && <div style={{ color: "crimson", marginTop: 8 }}>{err}</div>}
      {!data ? (
        !err && <div style={{ color: "#777", marginTop: 8 }}>Loading…</div>
      ) : (
        <>
          <Section title="Waiting to go up" rows={data.waiting_up} />
          <Section title="Waiting to come down" rows={data.waiting_down} />
        </>
      )}
    </section>
  );
}

