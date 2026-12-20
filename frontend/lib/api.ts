export async function api<T = any>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`/api/backend/${path.replace(/^\//, '')}`, { ...init, cache: 'no-store' });
  const text = await response.text();
  let data: any = {};
  try { data = text ? JSON.parse(text) : {}; } catch { data = { message: text }; }
  if (!response.ok) throw new Error(data.error || data.message || `Request failed (${response.status})`);
  return data as T;
}
export function numberFrom(obj: any, keys: string[], fallback = 0): number {
  for (const key of keys) { const value = key.split('.').reduce((a, k) => a?.[k], obj); if (value !== undefined && value !== null && Number.isFinite(Number(value))) return Number(value); }
  return fallback;
}
