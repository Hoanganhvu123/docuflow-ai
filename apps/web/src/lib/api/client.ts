const BASE = "/api/v1";

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${BASE}${path}`, init);
  if (!resp.ok) {
    let msg = `HTTP ${resp.status}`;
    try {
      const data = await resp.json();
      msg = data.detail || data.message || msg;
    } catch {
      // keep fallback
    }
    throw new Error(msg);
  }
  return resp.json() as Promise<T>;
}

export function apiFileUrl(key: string): string {
  return `${BASE}/documents/files/${encodeURIComponent(key)}`;
}
