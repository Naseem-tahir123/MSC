import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiFetch, apiRequest, flattenErrors } from "./client";

function jsonResponse(status: number, body: unknown, contentType = "application/json") {
  return new Response(body === undefined ? null : JSON.stringify(body), {
    status,
    headers: { "Content-Type": contentType },
  });
}

const fetchMock = vi.fn();

/** Run a request expected to fail and return its ApiError. */
async function failure(promise: Promise<unknown>): Promise<ApiError> {
  try {
    await promise;
  } catch (error) {
    if (error instanceof ApiError) return error;
    throw error;
  }
  throw new Error("expected the request to fail");
}

beforeEach(() => {
  vi.stubGlobal("fetch", fetchMock);
  vi.stubGlobal("window", {});
  vi.stubGlobal("document", { cookie: "csrftoken=abc123" });
});

afterEach(() => {
  vi.unstubAllGlobals();
  fetchMock.mockReset();
});

describe("envelope", () => {
  it("unwraps data and keeps meta", async () => {
    fetchMock.mockImplementation(async () => jsonResponse(200, { data: [1, 2], meta: { total: 2 } }));
    await expect(apiRequest("/things")).resolves.toEqual({ data: [1, 2], meta: { total: 2 } });
    await expect(apiFetch("/things")).resolves.toEqual([1, 2]);
    expect(fetchMock.mock.calls[0][0]).toBe("/api/v1/things");
  });

  it("returns undefined for an empty 204", async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 204 }));
    await expect(apiFetch("/auth/logout", { method: "POST" })).resolves.toBeUndefined();
  });
});

describe("errors", () => {
  it("parses problem details with field errors", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(
        422,
        {
          type: "/problems/validation",
          title: "Validation failed",
          status: 422,
          detail: "One or more fields are invalid.",
          errors: { password: ["Too short.", "Too common."], email: ["Enter a valid email."] },
          request_id: "01JREQ",
        },
        "application/problem+json",
      ),
    );
    const error = await failure(apiFetch("/auth/register", { json: {} }));
    expect(error).toBeInstanceOf(ApiError);
    expect(error.status).toBe(422);
    expect(error.type).toBe("validation");
    expect(error.isValidation).toBe(true);
    expect(error.fieldError("password")).toBe("Too short.");
    expect(error.fieldErrors.email).toEqual(["Enter a valid email."]);
    expect(error.requestId).toBe("01JREQ");
  });

  it("keeps problem extension members", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(422, {
        type: "/problems/token-expired",
        status: 422,
        detail: "Expired.",
        resend: "/api/v1/auth/verify-email/resend",
      }),
    );
    const error = await failure(apiFetch("/auth/verify-email", { json: {} }));
    expect(error.type).toBe("token-expired");
    expect(error.message).toBe("Expired.");
    expect(error.problem.resend).toBe("/api/v1/auth/verify-email/resend");
  });

  it("handles a non-JSON error body", async () => {
    fetchMock.mockResolvedValue(new Response("<html>Bad gateway</html>", { status: 502 }));
    const error = await failure(apiFetch("/me"));
    expect(error.status).toBe(502);
    expect(error.fieldErrors).toEqual({});
  });

  it("turns a network failure into status 0", async () => {
    fetchMock.mockRejectedValue(new TypeError("Failed to fetch"));
    const error = await failure(apiFetch("/me"));
    expect(error.status).toBe(0);
    expect(error.type).toBe("network");
  });

  it("flattens nested DRF errors", () => {
    expect(
      flattenErrors({ non_field_errors: ["Bad."], address: { city: ["Required."] }, x: [{ y: ["Z."] }] }),
    ).toEqual({ non_field_errors: ["Bad."], "address.city": ["Required."], "x.0.y": ["Z."] });
    expect(flattenErrors(["Top level."])).toEqual({ non_field_errors: ["Top level."] });
  });
});

describe("CSRF", () => {
  it("sends the token on unsafe methods only", async () => {
    fetchMock.mockImplementation(async () => jsonResponse(200, { data: null, meta: {} }));
    await apiFetch("/me");
    await apiFetch("/auth/login", { json: { email: "a@b.c" } });
    const [, getInit] = fetchMock.mock.calls[0];
    const [, postInit] = fetchMock.mock.calls[1];
    expect(new Headers(getInit.headers).get("X-CSRFToken")).toBeNull();
    expect(postInit.method).toBe("POST");
    expect(new Headers(postInit.headers).get("X-CSRFToken")).toBe("abc123");
    expect(new Headers(postInit.headers).get("Content-Type")).toBe("application/json");
    expect(postInit.body).toBe(JSON.stringify({ email: "a@b.c" }));
    expect(postInit.credentials).toBe("include");
  });

  it("bootstraps the CSRF cookie once before the first unsafe request", async () => {
    const doc = { cookie: "" };
    vi.stubGlobal("document", doc);
    fetchMock.mockImplementation(async (url: string) => {
      if (url === "/api/v1/auth/csrf") {
        doc.cookie = "csrftoken=fresh";
        return jsonResponse(200, { data: { csrf_token: "fresh" }, meta: {} });
      }
      return jsonResponse(200, { data: null, meta: {} });
    });
    await apiFetch("/auth/login", { json: {} });
    await apiFetch("/auth/logout", { method: "POST" });
    const urls = fetchMock.mock.calls.map(([url]) => url);
    expect(urls).toEqual(["/api/v1/auth/csrf", "/api/v1/auth/login", "/api/v1/auth/logout"]);
    expect(new Headers(fetchMock.mock.calls[1][1].headers).get("X-CSRFToken")).toBe("fresh");
  });
});
