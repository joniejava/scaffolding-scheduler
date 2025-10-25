import { useEffect, useState } from "react";
import MapJobs from "./components/MapJobs";
import { API } from "./lib/api";

type Job = { id: number; title: string; customer_name?: string | null; site_address?: string | null; created_at?: string };
type Phase = { id: number; job_id: number; type: string; status: string; start?: string; end?: string; crew_name?: string };
function iso(d: Date) {
  const z = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${z(d.getMonth()+1)}-${z(d.getDate())}T${z(d.getHours())}:${z(d.getMinutes())}:00`;
}

function p2(n: number) { return String(n).padStart(2, "0"); }
function isoLocal(d: Date) {
  return `${p2(d.getDate())}/${p2(d.getMonth() + 1)}/${d.getFullYear()} ${p2(d.getHours())}:${p2(d.getMinutes())}`;
}

export default function App() {

  async function createJob() {
  try {
    // 1) Create the job
    const jobPayload = {
      title: "Walton Rd — Facade",
      customer_name: "Local Client",
      site_address: "7 Walton Road, Macclesfield SK10 2EF",
    };
    const r1 = await fetch(`${API}/jobs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(jobPayload),
    });
    if (!r1.ok) throw new Error(`Create job failed: ${r1.status} ${await r1.text()}`);
    const { id: job_id } = await r1.json();

    // 2) Add a phase for today 08:00–12:00
    const start = new Date();
    start.setHours(8, 0, 0, 0);
    const end = new Date(start.getTime() + 4 * 60 * 60 * 1000);

    const phasePayload = {
      type: "ERECT",
      status: "SCHEDULED",
      start_dt: iso(start),
      end_dt: iso(end),
      crew_name: "Crew A",
    };
    const r2 = await fetch(`${API}/jobs/${job_id}/phases`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(phasePayload),
    });
    if (!r2.ok) throw new Error(`Add phase failed: ${r2.status} ${await r2.text()}`);

    // 3) Tell the map to reload markers
    window.dispatchEvent(new Event("map:reload"));
    setMsg("Job + phase created ✓");
  } catch (e: any) {
    console.error(e);
    setMsg(e.message || "Create job error");
  }
}

  const [health, setHealth] = useState("checking…");
  const [jobs, setJobs] = useState<Job[]>([]);
  const [phases, setPhases] = useState<Phase[]>([]);
  const [photo, setPhoto] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string>("");

  async function refreshAll() {
    setMsg("");
    try { const r = await fetch(`${API}/healthz`); setHealth(r.ok ? "ok" : "error"); } catch { setHealth("error"); }
    try { const r = await fetch(`${API}/jobs`); setJobs(r.ok ? await r.json() : []); } catch { setJobs([]); }
    try {
      const now = new Date();
      const from = new Date(now); from.setHours(0,0,0,0);
      const to = new Date(now);   to.setHours(23,59,0,0);
      const url = `${API}/phases?from_dt=${encodeURIComponent(isoLocal(from))}&to_dt=${encodeURIComponent(isoLocal(to))}`;
      const r = await fetch(url);
      setPhases(r.ok ? await r.json() : []);
    } catch { setPhases([]); }
  }

  useEffect(() => { refreshAll(); }, []);

  async function createJob() {
    setBusy(true); setMsg("");
    try {
      const body = { title: "High St.", customer_name: "Acme", site_address: "12 High St" };
      const r = await fetch(`${API}/jobs`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (!r.ok) throw new Error(await r.text());
      setMsg("Job created ✅");
      await refreshAll();
    } catch (e: any) { setMsg(`Create job failed: ${e.message || e}`); }
    finally { setBusy(false); }
  }

  async function addPhaseToLastJob() {
    if (!jobs.length) { setMsg("No jobs yet"); return; }
    const lastId = Math.max(...jobs.map(j => j.id));
    setBusy(true); setMsg("");
    try {
      const body = { type: "ERECT", status: "SCHEDULED", crew_name: "Crew A" };
      const r = await fetch(`${API}/jobs/${lastId}/phases`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (!r.ok) throw new Error(await r.text());
      setMsg(`Phase created for job ${lastId} ✅`);
      await refreshAll();
    } catch (e: any) { setMsg(`Add phase failed: ${e.message || e}`); }
    finally { setBusy(false); }
  }

  async function uploadPhotoToLastPhase() {
    if (!photo) { setMsg("Pick a file first"); return; }
    if (!jobs.length) { setMsg("No jobs yet"); return; }
    const lastId = Math.max(...jobs.map(j => j.id));
    const todaysForLastJob = phases.filter(p => p.job_id === lastId);
    if (!todaysForLastJob.length) { setMsg("No phase today for last job"); return; }
    const phase = todaysForLastJob.sort((a, b) => b.id - a.id)[0];

    setBusy(true); setMsg("");
    try {
      const fd = new FormData();
      fd.append("file", photo);
      fd.append("kind", "SITE");
      const r = await fetch(`${API}/phases/${phase.id}/photos`, { method: "POST", body: fd });
      if (!r.ok) throw new Error(await r.text());
      setPhoto(null);
      setMsg(`Photo uploaded to phase ${phase.id} ✅`);
      await refreshAll();
    } catch (e: any) { setMsg(`Upload failed: ${e.message || e}`); }
    finally { setBusy(false); }
  }

  return (
    <div style={{ padding: 16 }}>
      <h1>Scaffold Scheduler — Dev Panel</h1>
      <div style={{ marginBottom: 8 }}>API: {health}</div>

      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
        <button onClick={refreshAll} disabled={busy}>Refresh</button>
        <button onClick={createJob}>Create Job</button>
        <button onClick={addPhaseToLastJob} disabled={busy || jobs.length === 0}>Add Phase to Last Job</button>
        <label style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
          <input type="file" accept="image/*" onChange={e => setPhoto(e.target.files?.[0] ?? null)} />
          <button type="button" onClick={uploadPhotoToLastPhase} disabled={busy || !photo}>Upload Photo → Last Job’s Phase</button>
        </label>
      </div>

      {msg && <div style={{ marginTop: 8, color: msg.includes("failed") ? "crimson" : "green" }}>{msg}</div>}

      <div style={{ marginTop: 16 }}>
        <div style={{ display: "flex", gap: 8, margin: "8px 0" }}>
  <button onClick={() => window.dispatchEvent(new Event("map:reload"))}>Refresh</button>
  <button onClick={createJob}>Create Job</button>
  {msg && <span style={{ opacity: 0.7 }}>{msg}</span>}
</div>

	<MapJobs />
      </div>
    </div>
  );
}
