import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../auth/useAuth";

export function ProtectedPage() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [loggingOut, setLoggingOut] = useState(false);

  if (!user) {
    return null;
  }

  async function handleLogout() {
    setLoggingOut(true);
    try {
      await logout();
      navigate("/login", { replace: true });
    } finally {
      setLoggingOut(false);
    }
  }

  return (
    <main
      style={{
        color: "#172033",
        fontFamily:
          'Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif',
        margin: "0 auto",
        maxWidth: "640px",
        padding: "64px 24px",
      }}
    >
      <h1>{user.display_name}</h1>
      <p>{user.role}</p>
      <button type="button" onClick={handleLogout} disabled={loggingOut}>
        {loggingOut ? "Logging out…" : "Logout"}
      </button>
    </main>
  );
}
