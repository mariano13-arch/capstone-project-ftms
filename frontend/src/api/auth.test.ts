import {
  AuthApiError,
  getCurrentUser,
  login,
  logout,
} from "./auth";

const userEnvelope = {
  data: {
    id: "3a58a462-02b8-43aa-bbc4-edcb31cbd18c",
    email: "admin@example.com",
    display_name: "Development Super Admin",
    role: "super_admin",
  },
};

function response(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: vi.fn().mockResolvedValue(body),
  } as unknown as Response;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

it("sends login credentials with the cookie-enabled request", async () => {
  const fetchMock = vi.fn().mockResolvedValue(response(userEnvelope));
  vi.stubGlobal("fetch", fetchMock);

  const user = await login("admin@example.com", "development-password");

  expect(user).toEqual(userEnvelope.data);
  expect(fetchMock).toHaveBeenCalledWith("/api/v1/auth/login", {
    method: "POST",
    credentials: "include",
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email: "admin@example.com",
      password: "development-password",
    }),
  });
});

it("loads the current user with credentials included", async () => {
  const fetchMock = vi.fn().mockResolvedValue(response(userEnvelope));
  vi.stubGlobal("fetch", fetchMock);

  await getCurrentUser();

  expect(fetchMock).toHaveBeenCalledWith("/api/v1/auth/me", {
    method: "GET",
    credentials: "include",
    headers: { Accept: "application/json" },
  });
});

it("surfaces the backend error envelope", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      response(
        {
          error: {
            code: "account_disabled",
            message: "This account is disabled.",
          },
        },
        403,
      ),
    ),
  );

  await expect(getCurrentUser()).rejects.toEqual(
    new AuthApiError("This account is disabled.", 403, "account_disabled"),
  );
});

it("logs out with the session cookie", async () => {
  const fetchMock = vi.fn().mockResolvedValue(response(undefined, 204));
  vi.stubGlobal("fetch", fetchMock);

  await logout();

  expect(fetchMock).toHaveBeenCalledWith("/api/v1/auth/logout", {
    method: "POST",
    credentials: "include",
    headers: { Accept: "application/json" },
  });
});
