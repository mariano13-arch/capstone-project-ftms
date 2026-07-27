import { useState, type RefObject } from "react";
import { useNavigate } from "react-router-dom";

import type { AuthenticatedUser } from "../../api/auth";
import { useAuth } from "../../auth/useAuth";

interface TopbarProps {
  pageTitle: string;
  user: AuthenticatedUser;
  menuButtonRef: RefObject<HTMLButtonElement | null>;
  navigationOpen: boolean;
  onOpenNavigation: () => void;
}

function formatRole(role: AuthenticatedUser["role"]): string {
  return role
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function getInitials(displayName: string): string {
  return displayName
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part.charAt(0).toUpperCase())
    .join("");
}

export function Topbar({
  pageTitle,
  user,
  menuButtonRef,
  navigationOpen,
  onOpenNavigation,
}: TopbarProps) {
  const navigate = useNavigate();
  const { logout } = useAuth();
  const [loggingOut, setLoggingOut] = useState(false);
  const [logoutError, setLogoutError] = useState("");

  async function handleLogout() {
    setLoggingOut(true);
    setLogoutError("");
    try {
      await logout();
      navigate("/login", { replace: true });
    } catch {
      setLogoutError("Logout failed. Please try again.");
    } finally {
      setLoggingOut(false);
    }
  }

  return (
    <header className="app-topbar">
      <div className="app-topbar__title-area">
        <button
          ref={menuButtonRef}
          type="button"
          className="app-topbar__menu"
          aria-label="Open navigation"
          aria-controls="app-sidebar"
          aria-expanded={navigationOpen}
          onClick={onOpenNavigation}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 7h16M4 12h16M4 17h16" />
          </svg>
        </button>
        <div>
          <p className="app-topbar__eyebrow">Fleet Operations</p>
          <p className="app-topbar__title">{pageTitle}</p>
        </div>
      </div>

      <div className="app-topbar__account">
        {logoutError ? (
          <p className="app-topbar__error" role="alert">
            {logoutError}
          </p>
        ) : null}
        <div
          className="app-topbar__profile"
          role="group"
          aria-label={`Signed in as ${user.display_name}, ${formatRole(user.role)}`}
        >
          <span className="app-topbar__avatar" aria-hidden="true">
            {getInitials(user.display_name)}
          </span>
          <span className="app-topbar__identity">
            <strong>{user.display_name}</strong>
            <small>{formatRole(user.role)}</small>
          </span>
        </div>
        <button
          type="button"
          className="app-topbar__logout"
          onClick={handleLogout}
          disabled={loggingOut}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M10 5H5v14h5M14 8l4 4-4 4M9 12h9" />
          </svg>
          <span>{loggingOut ? "Logging out…" : "Logout"}</span>
        </button>
      </div>
    </header>
  );
}
