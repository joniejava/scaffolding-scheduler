// src/main.tsx
import React from "react";
import ReactDOM from "react-dom/client";
import { createBrowserRouter, RouterProvider, Link } from "react-router-dom";
import "maplibre-gl/dist/maplibre-gl.css";
import "./index.css";

function ErrorPage({ error }: { error?: unknown }) {
  console.error(error);
  return (
    <div style={{ padding: 20 }}>
      <h2>Something went wrong.</h2>
      <pre style={{ whiteSpace: "pre-wrap" }}>{String(error ?? "Unknown error")}</pre>
      <p><Link to="/">Back to Dashboard</Link></p>
    </div>
  );
}

// Lazy-load pages (no other imports of these names in this file!)
const Dashboard = React.lazy(() => import("./pages/Dashboard"));
const CreateJobForm = React.lazy(() => import("./pages/CreateJobForm"));

const router = createBrowserRouter([
  {
    path: "/",
    element: (
      <React.Suspense fallback={<div style={{ padding: 20 }}>Loading…</div>}>
        <Dashboard />
      </React.Suspense>
    ),
    errorElement: <ErrorPage />,
  },
  {
    path: "/create",
    element: (
      <React.Suspense fallback={<div style={{ padding: 20 }}>Loading…</div>}>
        <CreateJobForm />
      </React.Suspense>
    ),
    errorElement: <ErrorPage />,
  },
]);

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
);

