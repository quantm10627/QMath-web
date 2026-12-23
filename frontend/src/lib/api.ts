export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

const ACCESS_KEY = "qmath_access_token";
const REFRESH_KEY = "qmath_refresh_token";

// Lightweight in-memory SWR cache for instant Dashboard tab switching (< 10ms)
const responseCache = new Map<string, { data: any; ts: number }>();
const CACHE_TTL_MS = 20_000;

export function getCachedApi<T = any>(path: string): T | null {
  const hit = responseCache.get(path);
  if (!hit) return null;
  if (Date.now() - hit.ts > CACHE_TTL_MS) {
    responseCache.delete(path);
    return null;
  }
  return hit.data as T;
}

export function invalidateApiCache() {
  responseCache.clear();
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(ACCESS_KEY);
}

export function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(REFRESH_KEY);
}

export function saveTokens(access: string, refresh: string) {
  if (typeof window === "undefined") return;
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
  invalidateApiCache();
}

export function clearTokens() {
  if (typeof window === "undefined") return;
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
  invalidateApiCache();
}

export class ApiError extends Error {
  code: string;
  status: number;
  details: unknown;

  constructor(code: string, message: string, status: number, details?: unknown) {
    super(message);
    this.code = code;
    this.status = status;
    this.details = details;
  }
}

async function tryRefreshToken(): Promise<boolean> {
  const refresh = getRefreshToken();
  if (!refresh) return false;
  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!res.ok) {
      clearTokens();
      return false;
    }
    const data = await res.json();
    saveTokens(data.access_token, data.refresh_token);
    return true;
  } catch {
    return false;
  }
}

export async function apiFetch<T = any>(
  path: string,
  options: RequestInit = {},
  retryOn401 = true
): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const token = getAccessToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 401 && retryOn401 && getRefreshToken()) {
    const refreshed = await tryRefreshToken();
    if (refreshed) {
      return apiFetch<T>(path, options, false);
    }
  }

  const contentType = res.headers.get("content-type") || "";
  const isJson = contentType.includes("application/json");
  const body = isJson ? await res.json() : await res.text();

  if (!res.ok) {
    const err = body?.error;
    throw new ApiError(
      err?.code || "API_ERROR",
      err?.message || "Có lỗi xảy ra khi kết nối máy chủ QMath.",
      res.status,
      err?.details
    );
  }

  if (method === "GET") {
    responseCache.set(path, { data: body, ts: Date.now() });
  } else {
    invalidateApiCache();
  }

  return body as T;
}

export interface SSECallbacks {
  onMeta?: (meta: any) => void;
  onToken?: (text: string) => void;
  onDone?: (done: any) => void;
  onError?: (err: { code: string; message: string }) => void;
}

export async function streamTutorChat(payload: Record<string, any>, cb: SSECallbacks) {
  const token = getAccessToken();
  const res = await fetch(`${API_BASE}/tutor/chat/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    cb.onError?.({
      code: body?.error?.code || "TUTOR_ERROR",
      message: body?.error?.message || "Không thể kết nối với Gia sư Pipo lúc này.",
    });
    return;
  }

  const reader = res.body?.getReader();
  if (!reader) return;
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const chunks = buffer.split("\n\n");
    buffer = chunks.pop() || "";

    for (const block of chunks) {
      let eventName = "message";
      let dataStr = "";
      for (const line of block.split("\n")) {
        if (line.startsWith("event:")) {
          eventName = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataStr += line.slice(5).trim();
        }
      }
      if (!dataStr) continue;
      try {
        const parsed = JSON.parse(dataStr);
        if (eventName === "meta") cb.onMeta?.(parsed);
        else if (eventName === "token") cb.onToken?.(parsed.text || "");
        else if (eventName === "done") cb.onDone?.(parsed);
        else if (eventName === "error") cb.onError?.(parsed);
      } catch {
        // ignore partial frame
      }
    }
  }
}
