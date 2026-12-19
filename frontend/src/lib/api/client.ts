// Thin client for the Django REST API (/api/v1).
// Auth is the Django session cookie; unsafe methods send the CSRF token header.
// Success bodies are `{data, meta}` envelopes; errors are RFC 9457 problem details.

export type Meta = Record<string, unknown>;
export type Envelope<T> = { data: T; meta: Meta };
export type FieldErrors = Record<string, string[]>;

type Problem = {
  type?: string;
  title?: string;
  status?: number;
  detail?: string;
  errors?: unknown;
  request_id?: string | null;
  [extension: string]: unknown;
};

/** An API failure. `type` is the problem slug (e.g. "token-expired"), or "network". */
export class ApiError extends Error {
  readonly status: number;
  readonly type: string;
  readonly title: string;
  readonly detail: string;
  readonly fieldErrors: FieldErrors;
  readonly requestId: string | null;
  readonly problem: Problem;

  constructor(status: number, problem: Problem) {
    super(problem.detail || problem.title || `Request failed with status ${status}`);
    this.name = "ApiError";
    this.status = status;
    this.problem = problem;
    this.type = (problem.type ?? "about:blank").replace(/^\/problems\//, "");
    this.title = problem.title ?? "";
    this.detail = problem.detail ?? "";
    this.fieldErrors = flattenErrors(problem.errors);
    this.requestId = problem.request_id ?? null;
  }

  /** First message for a field, e.g. `error.fieldError("password")`. */
  fieldError(field: string): string | undefined {
    return this.fieldErrors[field]?.[0];
  }

  get isValidation(): boolean {
    return this.status === 422 && Object.keys(this.fieldErrors).length > 0;
  }
}

/** Flatten DRF error shapes (nested dicts/lists) into `{ "a.b": ["msg"] }`. */
export function flattenErrors(errors: unknown, prefix = ""): FieldErrors {
  const out: FieldErrors = {};
  const add = (key: string, message: string) => {
    (out[key || "non_field_errors"] ??= []).push(message);
  };
  const walk = (value: unknown, key: string) => {
    if (typeof value === "string") add(key, value);
    else if (Array.isArray(value)) {
      value.forEach((item, i) =>
        typeof item === "string" ? add(key, item) : walk(item, key ? `${key}.${i}` : String(i)),
      );
    } else if (value && typeof value === "object") {
      for (const [k, v] of Object.entries(value)) walk(v, key ? `${key}.${k}` : k);
    }
  };
  walk(errors, prefix);
  return out;
}

const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);

function apiBase(): string {
  return typeof window === "undefined"
    ? `${process.env.API_INTERNAL_URL ?? "http://localhost:8000"}/api/v1`
    : "/api/v1";
}

export function getCsrfToken(): string | undefined {
  if (typeof document === "undefined") return undefined;
  const raw = document.cookie
    .split("; ")
    .find((c) => c.startsWith("csrftoken="))
    ?.slice("csrftoken=".length);
  return raw ? decodeURIComponent(raw) : undefined;
}

let csrfBootstrap: Promise<void> | null = null;

/** Make sure the CSRF cookie exists before the first unsafe request (GET /auth/csrf once). */
export async function ensureCsrf(): Promise<void> {
  if (typeof document === "undefined" || getCsrfToken()) return;
  csrfBootstrap ??= fetch(`${apiBase()}/auth/csrf`, { credentials: "include" })
    .then(() => undefined)
    .finally(() => {
      csrfBootstrap = null;
    });
  await csrfBootstrap;
}

export type ApiRequestInit = Omit<RequestInit, "body"> & { json?: unknown; body?: BodyInit };

/** Call the API and return the whole envelope. Throws ApiError on failure. */
export async function apiRequest<T>(path: string, init: ApiRequestInit = {}): Promise<Envelope<T>> {
  const { json, ...rest } = init;
  const method = (rest.method ?? (json !== undefined ? "POST" : "GET")).toUpperCase();
  const headers = new Headers(rest.headers);
  headers.set("Accept", "application/json");
  if (json !== undefined) headers.set("Content-Type", "application/json");
  if (!SAFE_METHODS.has(method)) {
    await ensureCsrf();
    const token = getCsrfToken();
    if (token) headers.set("X-CSRFToken", token);
  }

  let res: Response;
  try {
    res = await fetch(`${apiBase()}${path}`, {
      ...rest,
      method,
      headers,
      body: json !== undefined ? JSON.stringify(json) : rest.body,
      credentials: "include",
    });
  } catch {
    throw new ApiError(0, { type: "/problems/network", title: "Network error" });
  }

  const text = await res.text();
  let body: unknown = undefined;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = undefined;
    }
  }

  if (!res.ok) {
    const problem: Problem =
      body && typeof body === "object" ? (body as Problem) : { title: res.statusText };
    throw new ApiError(res.status, { status: res.status, ...problem });
  }
  if (body && typeof body === "object" && "data" in body) {
    const envelope = body as Envelope<T>;
    return { data: envelope.data, meta: envelope.meta ?? {} };
  }
  return { data: body as T, meta: {} };
}

/** Call the API and return just `data`. */
export async function apiFetch<T>(path: string, init: ApiRequestInit = {}): Promise<T> {
  return (await apiRequest<T>(path, init)).data;
}
