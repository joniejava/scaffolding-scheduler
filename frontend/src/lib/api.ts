const API = (import.meta.env.VITE_API_BASE as string) || "http://127.0.0.1:8001";

export async function api<T = any>(path: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    headers: { "content-type": "application/json", ...(opts.headers || {}) },
    ...opts,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const endpoints = {
  health: () => api<{ ok: boolean }>("/healthz"),
  listJobs: () => api<any[]>("/jobs"),
  createJob: (payload: any) =>
    api<{ id: number }>("/jobs", { method: "POST", body: JSON.stringify(payload) }),
  addPhase: (jobId: number, payload: any) =>
    api<{ id: number }>(`/jobs/${jobId}/phases`, { method: "POST", body: JSON.stringify(payload) }),
  listPhases: (fromDt: string, toDt: string) =>
    api<any[]>(`/phases?from_dt=${encodeURIComponent(fromDt)}&to_dt=${encodeURIComponent(toDt)}`),
};
