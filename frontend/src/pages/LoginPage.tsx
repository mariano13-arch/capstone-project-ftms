import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { AuthApiError } from "../api/auth";
import { useAuth } from "../auth/useAuth";
import { BrandMark } from "../components/brand/BrandMark";
import "./LoginPage.css";

const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function LoginBrandPanel() {
  return (
    <section className="login-brand-panel" aria-labelledby="brand-panel-title">
      <div className="login-brand-panel__architecture" aria-hidden="true">
        <span />
        <span />
        <span />
      </div>
      <div className="login-brand-panel__content">
        <BrandMark tone="light" />
        <div className="login-brand-panel__message">
          <p className="login-eyebrow login-eyebrow--light">
            Hospitality Operations
          </p>
          <p id="brand-panel-title" className="login-brand-panel__title">
            Fleet &amp; Transportation
            <span>Management System</span>
          </p>
          <p className="login-brand-panel__supporting">
            Intelligent fleet monitoring, dispatching, and vehicle analytics
            for hospitality operations.
          </p>
        </div>
        <div className="login-brand-panel__capabilities" aria-label="Capabilities">
          <span>Fleet visibility</span>
          <span>Dispatch readiness</span>
          <span>Operational insight</span>
        </div>
      </div>
    </section>
  );
}

function VisibilityIcon({ visible }: { visible: boolean }) {
  if (visible) {
    return (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M3 3l18 18M10.6 10.6a2 2 0 002.8 2.8M9.9 4.2A10.9 10.9 0 0112 4c5.5 0 9 5 9 5a15.8 15.8 0 01-2.2 2.6M6.2 6.2C4.1 7.6 3 9 3 9s3.5 5 9 5c1 0 1.9-.2 2.7-.4" />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M3 12s3.5-5 9-5 9 5 9 5-3.5 5-9 5-9-5-9-5z" />
      <circle cx="12" cy="12" r="2.5" />
    </svg>
  );
}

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
    <main className="login-layout">
      <LoginBrandPanel />

      <section className="login-form-panel" aria-labelledby="login-title">
        <div className="login-form-panel__inner">
          <BrandMark compact />

          <header className="login-form-panel__header">
            <p className="login-eyebrow">Operations Portal</p>
            <h1 id="login-title">
              <span>Fleet &amp; Transportation</span>{" "}
              Management System
            </h1>
            <p>Sign in to access the operations dashboard.</p>
          </header>

          <form
            className="login-form"
            noValidate
            onSubmit={handleSubmit}
            aria-busy={loading}
          >
            <div className="login-field">
              <label htmlFor="email">Email address</label>
              <input
                id="email"
                name="email"
                type="email"
                inputMode="email"
                autoComplete="username"
                placeholder="name@company.com"
                value={email}
                aria-invalid={Boolean(emailError)}
                aria-describedby={emailError ? "email-error" : undefined}
                onChange={(event) => {
                  setEmail(event.target.value);
                  setEmailError("");
                  setRequestError("");
                }}
                disabled={loading}
              />
              {emailError ? (
                <p id="email-error" className="login-field__error" role="alert">
                  {emailError}
                </p>
              ) : null}
            </div>

            <div className="login-field">
              <label htmlFor="password">Password</label>
              <div className="login-password-control">
                <input
                  id="password"
                  name="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="current-password"
                  placeholder="Enter your password"
                  value={password}
                  aria-invalid={Boolean(passwordError)}
                  aria-describedby={
                    passwordError ? "password-error" : undefined
                  }
                  onChange={(event) => {
                    setPassword(event.target.value);
                    setPasswordError("");
                    setRequestError("");
                  }}
                  disabled={loading}
                />
                <button
                  type="button"
                  className="login-password-control__toggle"
                  onClick={() => setShowPassword((current) => !current)}
                  disabled={loading}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  aria-pressed={showPassword}
                >
                  <VisibilityIcon visible={showPassword} />
                </button>
              </div>
              {passwordError ? (
                <p
                  id="password-error"
                  className="login-field__error"
                  role="alert"
                >
                  {passwordError}
                </p>
              ) : null}
            </div>

            {requestError ? (
              <div className="login-request-error" role="alert">
                <span aria-hidden="true">!</span>
                <p>{requestError}</p>
              </div>
            ) : null}

            <button
              className="login-submit"
              type="submit"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="login-submit__spinner" aria-hidden="true" />
                  Signing in…
                </>
              ) : (
                "Sign In"
              )}
            </button>
          </form>

          <footer className="login-form-panel__footer">
            <span>Oxford Suites Makati</span>
            <span aria-hidden="true">•</span>
            <span>Internal Operations Platform</span>
          </footer>
        </div>
      </section>
    </main>
  );
}
