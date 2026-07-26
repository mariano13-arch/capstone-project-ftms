# Authentication API v1

The first authentication contract supports local email/password login and
database-backed browser sessions. It does not include user administration,
password recovery, email verification, social login, or 2FA.

## Session cookie

Successful login sets the configured `ftms_session` cookie with `HttpOnly`,
`SameSite=Lax`, `Path=/`, and a bounded lifetime. `Secure` is disabled only for
local HTTP and must be enabled for HTTPS. The cookie contains an opaque random
token; only its SHA-256 hash is stored in `auth.sessions`.

## `POST /api/v1/auth/login`

Request:

```json
{"email":"admin@example.com","password":"local-development-password"}
```

Email is trimmed, case-folded, validated, and matched against the normalized
unique address. A `200` response sets the cookie and returns:

```json
{"data":{"id":"<uuid>","email":"admin@example.com","display_name":"Development Super Admin","role":"super_admin"}}
```

Stable failures are `401 invalid_credentials`, `403 account_disabled`, and
`422 validation_error`. Invalid credentials do not reveal whether an email
exists.

## `GET /api/v1/auth/me`

Returns the same user envelope for a valid, unexpired session. Missing, invalid,
or expired sessions return `401 unauthenticated`; a disabled account returns
`403 account_disabled`.

## `POST /api/v1/auth/logout`

Deletes the server-side session and expires the cookie, returning `204`.
Requests without a valid session return `401 unauthenticated`.
