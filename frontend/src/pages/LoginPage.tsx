import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { AuthApiError } from "../api/auth";
import { useAuth } from "../auth/useAuth";

const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [emailError, setEmailError] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [requestError, setRequestError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const normalizedEmail = email.trim();
    const nextEmailError = !normalizedEmail
      ? "Email is required."
      : !emailPattern.test(normalizedEmail)
        ? "Enter a valid email address."
        : "";
    const nextPasswordError = password ? "" : "Password is required.";

    setEmailError(nextEmailError);
    setPasswordError(nextPasswordError);
    setRequestError("");
    if (nextEmailError || nextPasswordError) {
      return;
    }

    setLoading(true);
    try {
      await login(normalizedEmail, password);
      navigate("/", { replace: true });
    } catch (error: unknown) {
      setRequestError(
        error instanceof AuthApiError
          ? error.message
          : "Login is temporarily unavailable. Try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={styles.page}>
      <form noValidate onSubmit={handleSubmit} style={styles.card}>
        <h1 style={styles.heading}>Sign in to FTMS</h1>
        <p style={styles.supportingText}>
          Use your development administrator account.
        </p>

        <label htmlFor="email" style={styles.label}>
          Email
        </label>
        <input
          id="email"
          name="email"
          type="email"
          autoComplete="username"
          value={email}
          aria-invalid={Boolean(emailError)}
          aria-describedby={emailError ? "email-error" : undefined}
          onChange={(event) => {
            setEmail(event.target.value);
            setEmailError("");
            setRequestError("");
          }}
          disabled={loading}
          style={styles.input}
        />
        {emailError ? (
          <p id="email-error" role="alert" style={styles.fieldError}>
            {emailError}
          </p>
        ) : null}

        <label htmlFor="password" style={styles.label}>
          Password
        </label>
        <div style={styles.passwordRow}>
          <input
            id="password"
            name="password"
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            value={password}
            aria-invalid={Boolean(passwordError)}
            aria-describedby={passwordError ? "password-error" : undefined}
            onChange={(event) => {
              setPassword(event.target.value);
              setPasswordError("");
              setRequestError("");
            }}
            disabled={loading}
            style={{ ...styles.input, flex: 1 }}
          />
          <button
            type="button"
            onClick={() => setShowPassword((current) => !current)}
            disabled={loading}
            aria-label={showPassword ? "Hide password" : "Show password"}
            style={styles.secondaryButton}
          >
            {showPassword ? "Hide" : "Show"}
          </button>
        </div>
        {passwordError ? (
          <p id="password-error" role="alert" style={styles.fieldError}>
            {passwordError}
          </p>
        ) : null}

        {requestError ? (
          <p role="alert" style={styles.requestError}>
            {requestError}
          </p>
        ) : null}

        <button type="submit" disabled={loading} style={styles.submitButton}>
          {loading ? "Signing in…" : "Sign in"}
        </button>
      </form>
    </main>
  );
}

const styles = {
  page: {
    alignItems: "center",
    background: "#f4f7fb",
    color: "#172033",
    display: "flex",
    fontFamily:
      'Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif',
    justifyContent: "center",
    minHeight: "100vh",
    padding: "24px",
  },
  card: {
    background: "#ffffff",
    border: "1px solid #d9e1ec",
    borderRadius: "12px",
    boxShadow: "0 14px 40px rgba(31, 42, 68, 0.08)",
    display: "flex",
    flexDirection: "column",
    maxWidth: "420px",
    padding: "32px",
    width: "100%",
  },
  heading: { fontSize: "28px", margin: "0 0 8px" },
  supportingText: { color: "#59657a", margin: "0 0 24px" },
  label: { fontWeight: 600, margin: "14px 0 6px" },
  input: {
    border: "1px solid #aab6c8",
    borderRadius: "6px",
    boxSizing: "border-box",
    font: "inherit",
    minWidth: 0,
    padding: "10px 12px",
  },
  passwordRow: { display: "flex", gap: "8px" },
  secondaryButton: {
    background: "#eef2f7",
    border: "1px solid #aab6c8",
    borderRadius: "6px",
    cursor: "pointer",
    font: "inherit",
    padding: "8px 14px",
  },
  fieldError: { color: "#a52121", fontSize: "14px", margin: "5px 0 0" },
  requestError: {
    background: "#fff1f1",
    borderRadius: "6px",
    color: "#8c1d1d",
    margin: "18px 0 0",
    padding: "10px 12px",
  },
  submitButton: {
    background: "#124e8c",
    border: 0,
    borderRadius: "6px",
    color: "#ffffff",
    cursor: "pointer",
    font: "inherit",
    fontWeight: 700,
    marginTop: "22px",
    padding: "11px 16px",
  },
} as const;
