// src/api.ts
// Default to same host on port 8000 if VITE_API_URL isn't set
const DEFAULT_API = `${window.location.protocol}//${window.location.hostname}:8000`;
export const API_URL = import.meta.env.VITE_API_URL || DEFAULT_API;

export async function apiGet<T>(path: string): Promise<T> {
  const r = await fetch(`${API_URL}${path}`);
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  return r.json();
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

