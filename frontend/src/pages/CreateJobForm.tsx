import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { API } from "../lib/api";

type ISODateTime = string; // e.g. "2025-10-25T08:00"

function todayAt(h: number, m = 0) {
  const d = new Date();
  d.setHours(h, m, 0, 0);
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const dd = String(d.getDate()).padStart(2, "0");
  const HH = String(d.getHours()).padStart(2, "0");
  const MM = String(d.getMinutes()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}T${HH}:${MM}`;
}

export default function CreateJobForm() {
  const nav = useNavigate();

  // Customer
  const [customer_name, setCustomerName] = useState("Local Client");
  const [customer_phone, setCustomerPhone] = useState("");
  const [customer_email, setCustomerEmail] = useState("");

  // Job
  const [title, setTitle] = useState("Walton Rd – Facade");
  const [site_address, setAddress] = useState("7 Walton Road, Macclesfield SK10 2EF");
  const [notes, setNotes] = useState("");

  // Location (optional but helps markers show immediately)
  const [latitude, setLat] = useState<string>("53.2707");
  const [longitude, setLng] = useState<string>("-2.1296");

  // Phase (optional)
  const [createPhase, setCreatePhase] = useState(true);
  const [phaseType, setPhaseType] = useState<"ERECT" | "STRIKE" | "INSPECT">("ERECT");
  const [phaseStatus, setPhaseStatus] = useState<"SCHEDULED" | "UP" | "DOWN">("SCHEDULED");
  const [phaseStart, setPhaseStart] = useState<ISODateTime>(todayAt(8));
  const [phaseEnd, setPhaseEnd] = useState<ISODateTime>(todayAt(12));
  const [crew_name, setCrew] = useState("Crew A");

  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      // Build job payload
      const payload: any = {
        title,
        customer_name,
        site_address,
      };
      if (customer_phone) payload.customer_phone = customer_phone;
      if (customer_email) payload.customer_email = customer_email;
      if (notes) payload.notes = notes;
      if (latitude) payload.latitude = Number(latitude);
      if (longitude) payload.longitude = Number(longitude);

      // Create job
      const res = await fetch(`${API}/jobs`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        throw new Error(`Create job failed: ${await res.text()}`);
      }
      const created = await res.json();
      const jobId: number = created?.id ?? created?.job_id ?? created;

      // Optionally create phase
      if (createPhase && jobId) {
        const pBody = {
          type: phaseType,
          status: phaseStatus,
          start_dt: new Date(phaseStart).toISOString(),
          end_dt: new Date(phaseEnd).toISOString(),
          crew_name,
        };
        const pr = await fetch(`${API}/jobs/${jobId}/phases`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(pBody),
        });
        if (!pr.ok) {
          // Don’t block job creation if phase fails — show a message
          const txt = await pr.text();
          alert(`Job created (#${jobId}) but phase failed: ${txt}`);
        }
      }

      // Back to dashboard (map will refetch markers)
      nav("/");
    } catch (err: any) {
      alert(err?.message || String(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={{ padding: 20, maxWidth: 920, margin: "0 auto" }}>
      <h2 style={{ marginBottom: 16 }}>Create Job</h2>

      <form onSubmit={onSubmit} style={{ display: "grid", gap: 18 }}>
        {/* Customer */}
        <section style={cardStyle}>
          <h3 style={h3Style}>Customer</h3>
          <div style={grid2}>
            <label style={labelCol}>
              <span style={lbl}>Name</span>
              <input
                value={customer_name}
                onChange={(e) => setCustomerName(e.target.value)}
                required
                style={input}
              />
            </label>
            <label style={labelCol}>
              <span style={lbl}>Phone</span>
              <input
                value={customer_phone}
                onChange={(e) => setCustomerPhone(e.target.value)}
                placeholder="+44…"
                style={input}
              />
            </label>
            <label style={labelCol}>
              <span style={lbl}>Email</span>
              <input
                type="email"
                value={customer_email}
                onChange={(e) => setCustomerEmail(e.target.value)}
                placeholder="name@example.com"
                style={input}
              />
            </label>
          </div>
        </section>

        {/* Job */}
        <section style={cardStyle}>
          <h3 style={h3Style}>Job</h3>
          <div style={grid1}>
            <label style={labelCol}>
              <span style={lbl}>Title</span>
              <input
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
                style={{ ...input, fontSize: 16 }}
              />
            </label>
            <label style={labelCol}>
              <span style={lbl}>Site address</span>
              <textarea
                value={site_address}
                onChange={(e) => setAddress(e.target.value)}
                rows={3}
                style={{ ...input, minHeight: 92, resize: "vertical" }}
              />
            </label>
            <label style={labelCol}>
              <span style={lbl}>Notes</span>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={3}
                placeholder="Access, parking, special instructions…"
                style={{ ...input, minHeight: 92, resize: "vertical" }}
              />
            </label>
          </div>
        </section>

        {/* Location */}
        <section style={cardStyle}>
          <h3 style={h3Style}>Location (optional but recommended)</h3>
          <div style={grid2}>
            <label style={labelCol}>
              <span style={lbl}>Latitude</span>
              <input value={latitude} onChange={(e) => setLat(e.target.value)} style={input} />
            </label>
            <label style={labelCol}>
              <span style={lbl}>Longitude</span>
              <input value={longitude} onChange={(e) => setLng(e.target.value)} style={input} />
            </label>
          </div>
          <div style={{ fontSize: 12, opacity: 0.8, marginTop: 8 }}>
            If provided, the job marker appears instantly on the map (no geocoding needed).
          </div>
        </section>

        {/* Phase */}
        <section style={cardStyle}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <input
              id="create-phase"
              type="checkbox"
              checked={createPhase}
              onChange={(e) => setCreatePhase(e.target.checked)}
            />
            <label htmlFor="create-phase" style={{ fontWeight: 600 }}>Create an initial phase</label>
          </div>

          <fieldset disabled={!createPhase} style={{ border: 0, padding: 0, marginTop: 12 }}>
            <div style={grid3}>
              <label style={labelCol}>
                <span style={lbl}>Type</span>
                <select
                  value={phaseType}
                  onChange={(e) => setPhaseType(e.target.value as any)}
                  style={input}
                >
                  <option value="ERECT">ERECT</option>
                  <option value="STRIKE">STRIKE</option>
                  <option value="INSPECT">INSPECT</option>
                </select>
              </label>

              <label style={labelCol}>
                <span style={lbl}>Status</span>
                <select
                  value={phaseStatus}
                  onChange={(e) => setPhaseStatus(e.target.value as any)}
                  style={input}
                >
                  <option value="SCHEDULED">SCHEDULED</option>
                  <option value="UP">UP</option>
                  <option value="DOWN">DOWN</option>
                </select>
              </label>

              <label style={labelCol}>
                <span style={lbl}>Crew</span>
                <input value={crew_name} onChange={(e) => setCrew(e.target.value)} style={input} />
              </label>
            </div>

            <div style={grid2}>
              <label style={labelCol}>
                <span style={lbl}>Start</span>
                <input
                  type="datetime-local"
                  value={phaseStart}
                  onChange={(e) => setPhaseStart(e.target.value)}
                  style={input}
                />
              </label>
              <label style={labelCol}>
                <span style={lbl}>End</span>
                <input
                  type="datetime-local"
                  value={phaseEnd}
                  onChange={(e) => setPhaseEnd(e.target.value)}
                  style={input}
                />
              </label>
            </div>
          </fieldset>
        </section>

        <div style={{ display: "flex", gap: 10 }}>
          <button type="submit" disabled={busy}>
            {busy ? "Creating…" : "Create Job"}
          </button>
          <button type="button" onClick={() => nav("/")}>Cancel</button>
        </div>
      </form>
    </div>
  );
}

/* ————— tiny inline style helpers ————— */
const cardStyle: React.CSSProperties = {
  border: "1px solid #e5e7eb",
  borderRadius: 10,
  padding: 14,
  background: "#fff",
};
const h3Style: React.CSSProperties = { margin: 0, marginBottom: 10, fontSize: 16 };
const grid1: React.CSSProperties = { display: "grid", gap: 12 };
const grid2: React.CSSProperties = { display: "grid", gap: 12, gridTemplateColumns: "1fr 1fr" };
const grid3: React.CSSProperties = { display: "grid", gap: 12, gridTemplateColumns: "1fr 1fr 1fr" };
const labelCol: React.CSSProperties = { display: "grid", gap: 6 };
const lbl: React.CSSProperties = { fontWeight: 600 };
const input: React.CSSProperties = {
  padding: "10px 12px",
  border: "1px solid #d1d5db",
  borderRadius: 8,
  fontSize: 14,
  outline: "none",
};

