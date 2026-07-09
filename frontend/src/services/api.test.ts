import { beforeEach, describe, expect, it, vi } from "vitest";

import {
  api,
  clearToken,
  getToken,
  isAuthenticated,
  setToken,
} from "./api";

describe("authentication storage", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it("stores and clears the access token", () => {
    setToken("test-token");

    expect(getToken()).toBe("test-token");
    expect(isAuthenticated()).toBe(true);

    clearToken();

    expect(getToken()).toBeNull();
    expect(isAuthenticated()).toBe(false);
  });

  it("adds the bearer token to API requests", async () => {
    setToken("test-token");
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: "ok" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await api<{ status: string }>("/health");

    const request = fetchMock.mock.calls[0][1] as RequestInit;
    expect(new Headers(request.headers).get("Authorization")).toBe(
      "Bearer test-token",
    );
  });

  it("clears an expired token after an unauthorized response", async () => {
    setToken("expired-token");
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Unauthorized" }), {
          status: 401,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );

    await expect(api("/auth/me")).rejects.toThrow("Unauthorized");
    expect(getToken()).toBeNull();
  });
});
