// src/pages/Dashboard.tsx
import { Link } from "react-router-dom";
import MapJobs from "../components/MapJobs";
import "../index.css"; // correct relative path

export default function Dashboard() {
  return (
    <div style={{ padding: 16 }}>
      <h1>Scaffold Scheduler — Dashboard</h1>

      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
        <Link to="/create">
          <button>Create Job</button>
        </Link>
        {/* Add more buttons later if needed */}
      </div>

      <MapJobs />
    </div>
  );
}

