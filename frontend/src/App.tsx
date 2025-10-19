import { useState } from 'react';
import SendWhatsAppButton from './components/SendWhatsAppButton';
import RoutePlanner from './pages/RoutePlanner';

export default function App() {
  // default to 'planner' so you see the new page immediately
  const [view, setView] = useState<'planner' | 'jobs'>('planner');

  return (
    <div className="container" style={{ maxWidth: 1200 }}>
      <header style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 16, flexWrap: 'wrap' }}>
        <h1 className="h1" style={{ margin: 0 }}>Scaffolding Scheduler</h1>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: 8 }}>
          <button className="btn" onClick={() => setView('planner')} disabled={view === 'planner'}>
            Route Planner
          </button>
          <button className="btn" onClick={() => setView('jobs')} disabled={view === 'jobs'}>
            Jobs (WhatsApp demo)
          </button>
        </div>
      </header>

      {view === 'planner' && <RoutePlanner />}

      {view === 'jobs' && (
        <div>
          <h2>Jobs</h2>

          {/* While using hello_world (no vars) */}
          <div style={{ marginBottom: 12 }}>
            <div>Job: Demo (no variable)</div>
            <SendWhatsAppButton toMsisdn="447850044844" />
          </div>

          {/* Example for later when 1-var template is approved */}
          <div style={{ marginBottom: 12 }}>
            <div>Job: JOB-2025-001</div>
            <SendWhatsAppButton toMsisdn="447850044844" jobRef="JOB-2025-001" />
          </div>
        </div>
      )}
    </div>
  );
}

