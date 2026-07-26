import { config } from "../config";

export interface AuthenticatedUser {
  id: string;
  email: string;
  display_name: string;
  role: "super_admin";
}

interface AuthenticatedUserEnvelope {
  data: AuthenticatedUser;
}

interface ErrorEnvelope {
  error?: {
    code?: string;
    message?: string;
  };
}

export class AuthApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly code: string,
  ) {
    super(message);
    this.name = "AuthApiError";
  }
}

async function readUser(response: Response): Promise<AuthenticatedUser> {
  if (!response.ok) {
    let body: ErrorEnvelope = {};
    try {
      body = (await response.json()) as ErrorEnvelope;
    } catch {
      // Use a stable client-side fallback for non-JSON upstream failures.
    }
    throw new AuthApiError(
      body.error?.message ?? "Authentication request failed.",
      response.status,
      body.error?.code ?? "request_failed",
    );
  }

  const body = (await response.json()) as AuthenticatedUserEnvelope;
  return body.data;
}

export async function login(
  email: string,
  password: string,
): Promise<AuthenticatedUser> {
  const response = await fetch(`${config.apiBaseUrl}/auth/login`, {
    method: "POST",
    credentials: "include",
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  });
  return readUser(response);
}

export async function getCurrentUser(): Promise<AuthenticatedUser> {
  const response = await fetch(`${config.apiBaseUrl}/auth/me`, {
    method: "GET",
    credentials: "include",
    headers: { Accept: "application/json" },
  });
  return readUser(response);
}

export async function logout(): Promise<void> {
  const response = await fetch(`${config.apiBaseUrl}/auth/logout`, {
    method: "POST",
    credentials: "include",
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    let body: ErrorEnvelope = {};
    try {
      body = (await response.json()) as ErrorEnvelope;
    } catch {
      // Use a stable client-side fallback for non-JSON upstream failures.
    }
    throw new AuthApiError(
      body.error?.message ?? "Logout failed.",
      response.status,
      body.error?.code ?? "request_failed",
    );
  }
}
