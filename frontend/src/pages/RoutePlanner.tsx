// src/pages/RoutePlanner.tsx
import { useEffect, useMemo, useState } from 'react';
import { apiGet, apiPost } from '../api';
import JourneyMap from '../components/JourneyMap';

// ---------- Types ----------
type Crew = {
  id: number;
  name: string;
  home_postcode?: string | null;
  home_lat?: number | null;
  home_lng?: number | null;
  workday_start?: string | null;
  workday_end?: string | null;
  max_jobs_per_day?: number | null;
};

type PlanStop = {
  phase_id: number;
  job_id: number;
  type: 'ERECT' | 'DISMANTLE' | string;
  travel_min: number;
  service_min: number;
  start_eta: string; // ISO
  end_eta: string;   // ISO
};

type Plan = {
  crew_id: number;
  stops: PlanStop[];
  totals?: { travel_min: number; service_min: number };
  window?: { start: string; end: string }; // optional in some backends
};

type PlanResponse = { date: string; plans?: Plan[] };

// ---------- Helpers ----------
function yyyy_mm_dd(d = new Date()) {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}
function timeStr(iso?: string) {
  if (!iso) return '—';
  const t = new Date(iso); // tolerate non-ISO strings too
  if (isNaN(t.getTime())) return '—';
  return t.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}
function gmapsUrlFromPolyline6(poly?: string | null) {
  if (!poly) return null;
  // tiny decoder inline to avoid extra deps
  const decode = (str: string) => {
    let i = 0, lat = 0, lng = 0;
    const out: [number, number][] = [];
    const step = () => {
      let res = 0, shift = 0, b: number;
      do { b = str.charCodeAt(i++) - 63; res |= (b & 0x1f) << shift; shift += 5; } while (b >= 0x20);
      return (res & 1) ? ~(res >> 1) : (res >> 1);
    };
    while (i < str.length) { lat += step(); lng += step(); out.push([lat / 1e6, lng / 1e6]); }
    return out;
  };
  const pts = decode(poly);
  if (!pts.length) return null;
  const pick = pts.filter((_, i) => i === 0 || i === pts.length - 1 || i % Math.ceil(pts.length / 8) === 0);
  const q = pick.map(([la, ln]) => `${la},${ln}`).join('/');
  return `https://www.google.com/maps/dir/${q}`;
}
function nativeMapsUrl(lat: number, lng: number) {
  const iOS = /iPad|iPhone|iPod/.test(navigator.userAgent);
  return iOS
    ? `http://maps.apple.com/?daddr=${lat},${lng}`
    : `https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`;
}

// ---------- Component ----------
export default function RoutePlanner() {
  const [date, setDate] = useState(yyyy_mm_dd());
  const [crews, setCrews] = useState<Crew[]>([]);
  const [plans, setPlans] = useState<Plan[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [journeys, setJourneys] = useState<Record<number, any>>({}); // crew_id -> journey row

  const totals = useMemo(() => {
    let travel = 0, service = 0;
    for (const p of plans) {
      travel += p.totals?.travel_min ?? 0;
      service += p.totals?.service_min ?? 0;
    }
    return { travel, service };
  }, [plans]);

  // ----- Data loaders -----
  async function loadCrews() {
    try {
      setCrews(await apiGet<Crew[]>('/crews'));
    } catch (e) {
      console.error(e);
    }
  }
  async function loadPlans() {
    setLoading(true);
    setError(null);
    try {
      const res = await apiPost<PlanResponse>('/routing/plan', { date });
      setPlans(res?.plans ?? []);
    } catch (e: any) {
      setError(e?.message || 'Failed to load plans');
    } finally {
      setLoading(false);
    }
  }
  async function loadJourney(crewId: number) {
    try {
      const j = await apiGet<any>(`/journeys/latest?crew_id=${crewId}&date=${date}`);
      setJourneys(prev => ({ ...prev, [crewId]: j }));
    } catch {
      setJourneys(prev => ({ ...prev, [crewId]: null }));
    }
  }

  // ----- Actions -----
  async function acceptPlan(crewId: number, stops: PlanStop[]) {
    if (!stops?.length) return alert('No stops to accept for this crew.');
    try {
      await apiPost('/routing/accept', {
        crew_id: crewId,
        date,
        stops: stops.map(s => s.phase_id),
        start_time: '07:00',
      });
      alert(`Assigned ${stops.length} stop(s) to crew ${crewId}`);
      await loadPlans();
      await loadJourney(crewId); // refresh the journey map/polyline
    } catch (e: any) {
      alert(`Accept failed: ${e.message}`);
    }
  }
  async function geocodeCrewHome(crewId: number, postcode?: string | null) {
    try {
      let pc = (postcode || '').trim();
      if (!pc) {
        pc = (window.prompt('Enter crew home postcode (e.g., OL1 1AA)') || '').trim();
        if (!pc) return;
      }
      const res = await apiPost<{ id: number; home_postcode: string; home_lat: number; home_lng: number }>(
        `/crews/${crewId}/geocode-home`,
        { postcode: pc }
      );
      console.log('Geocode success:', res);
      alert(`Crew ${crewId} home geocoded to ${res.home_postcode}.`);
      await Promise.all([loadCrews(), loadPlans()]);
      await loadJourney(crewId);
    } catch (e: any) {
      console.error('Geocode error:', e);
      alert(`Geocode failed: ${e?.message || String(e)}`);
    }
  }

  // ----- Effects -----
  useEffect(() => { loadCrews(); }, []);
  useEffect(() => { loadPlans(); }, [date]);
  useEffect(() => {
    // when plans change, (re)load the latest journey for each crew
    plans.forEach(p => loadJourney(p.crew_id));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [plans, date]);

  // ---------- UI ----------
  return (
    <div className="container">
      <h1 className="h1">Route Planner</h1>

      <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 12, flexWrap: 'wrap' }}>
        <label>
          Date:&nbsp;
          <input type="date" value={date} onChange={e => setDate(e.target.value)} />
        </label>
        <button className="btn" onClick={loadPlans} disabled={loading}>
          {loading ? 'Planning…' : 'Recalculate'}
        </button>
        <span>Crews: {crews.length}</span>
        <span>Total travel: {totals.travel} min</span>
        <span>Total service: {totals.service} min</span>
      </div>

      {error && <div style={{ border: '1px solid #f66', padding: 8, marginBottom: 12 }}>Error: {error}</div>}

      {plans.length === 0 && !loading && (
        <div style={{ opacity: 0.7 }}>
          No suggestions for this date. Ensure at least one Crew, one geocoded Job, and an unscheduled Phase.
        </div>
      )}

      <div className="grid-two">
        {plans.map(plan => {
          const crew = crews.find(c => c.id === plan.crew_id);
          const winStart = plan.window?.start;
          const winEnd = plan.window?.end;
          const journey = journeys[plan.crew_id];

          const center: [number, number] =
            crew?.home_lat && crew?.home_lng
              ? [crew.home_lat, crew.home_lng]
              : [53.4808, -2.2426]; // Manchester fallback

          const poly = journey?.geometry || null;
          const dayUrl = gmapsUrlFromPolyline6(poly);

          return (
            <div key={plan.crew_id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, marginBottom: 8, flexWrap: 'wrap' }}>
                <strong>{crew?.name ?? `Crew #${plan.crew_id}`}</strong>
                <small>Window: {timeStr(winStart)} – {timeStr(winEnd)}</small>
              </div>

              <div className="small" style={{ display: 'flex', justifyContent: 'space-between', gap: 8, flexWrap: 'wrap' }}>
                <div>
                  Home:&nbsp;
                  {crew?.home_postcode
                    ? `${crew.home_postcode}${crew.home_lat && crew.home_lng ? ' (geo✓)' : ''}`
                    : '(none)'}
                </div>
                <div>
                  Totals — travel: {plan.totals?.travel_min ?? 0}m · service: {plan.totals?.service_min ?? 0}m
                </div>
              </div>

              {/* Map */}
              <div style={{ marginTop: 8, marginBottom: 8 }}>
                <JourneyMap center={center} markers={[]} polyline={poly} />
              </div>

              <div style={{ textAlign: 'right', marginTop: 6 }}>
                <a
                  href={dayUrl ?? '#'}
                  target="_blank"
                  rel="noreferrer"
                  className="small"
                  style={{ opacity: dayUrl ? 1 : 0.5, pointerEvents: dayUrl ? 'auto' : 'none' }}
                >
                  Open whole day in Google Maps
                </a>
              </div>

              {plan.stops.length ? (
                <ol style={{ marginLeft: 18, marginTop: 8 }}>
                  {plan.stops.map(s => (
                    <li key={s.phase_id} style={{ marginBottom: 6 }}>
                      <div>
                        <strong>Phase #{s.phase_id}</strong> — {s.type} · travel {s.travel_min}m · service {s.service_min}m
                      </div>
                      <div className="small">
                        {timeStr(s.start_eta)} – {timeStr(s.end_eta)} &nbsp;
                        <span style={{ opacity: 0.7 }}>(job #{s.job_id})</span>
                        {/* When plan includes job lat/lng, show per-stop native maps link:
                          <a className="small" href={nativeMapsUrl(lat, lng)} target="_blank" rel="noreferrer">Open stop in Maps</a>
                        */}
                      </div>
                    </li>
                  ))}
                </ol>
              ) : (
                <div style={{ opacity: 0.7, marginTop: 6 }}>No stops fit within the day.</div>
              )}

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8, marginTop: 12, flexWrap: 'wrap' }}>
                <button
                  className="btn"
                  onClick={() => geocodeCrewHome(plan.crew_id, crew?.home_postcode)}
                >
                  Geocode Home
                </button>
                <button
                  className="btn"
                  onClick={() => acceptPlan(plan.crew_id, plan.stops)}
                  disabled={plan.stops.length === 0}
                >
                  Accept plan
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}


