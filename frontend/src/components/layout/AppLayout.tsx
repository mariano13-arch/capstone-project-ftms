import { useEffect, useRef, useState } from "react";
import { Outlet, useLocation } from "react-router-dom";

import { useAuth } from "../../auth/useAuth";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";
import { getPageTitle } from "./navigation";
import "./layout.css";

export function AppLayout() {
  const { user } = useAuth();
  const location = useLocation();
  const [navigationOpen, setNavigationOpen] = useState(false);
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const previousPathnameRef = useRef(location.pathname);

  useEffect(() => {
    if (previousPathnameRef.current !== location.pathname) {
      previousPathnameRef.current = location.pathname;
      setNavigationOpen(false);
    }
  }, [location.pathname]);

  useEffect(() => {
    // CSS uses max-width: 900px for drawer mode, so 901px begins desktop mode.
    const desktopViewport = window.matchMedia("(min-width: 901px)");

    function handleViewportChange(event: MediaQueryListEvent) {
      if (event.matches) {
        setNavigationOpen(false);
      }
    }

    desktopViewport.addEventListener("change", handleViewportChange);
    return () => {
      desktopViewport.removeEventListener("change", handleViewportChange);
    };
  }, []);

  useEffect(() => {
    if (!navigationOpen) {
      return;
    }

    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const focusTimer = window.setTimeout(() => {
      closeButtonRef.current?.focus();
    }, 180);

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setNavigationOpen(false);
        menuButtonRef.current?.focus();
      }
    }

    document.addEventListener("keydown", handleKeyDown);
    return () => {
      window.clearTimeout(focusTimer);
      document.body.style.overflow = previousOverflow;
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [navigationOpen]);

  if (!user) {
    return null;
  }

  function closeNavigation() {
    setNavigationOpen(false);
    menuButtonRef.current?.focus();
  }

  return (
    <div className="app-shell">
      <a className="app-shell__skip-link" href="#main-content">
        Skip to main content
      </a>
      <Sidebar
        open={navigationOpen}
        closeButtonRef={closeButtonRef}
        onClose={closeNavigation}
      />
      <div className="app-shell__workspace">
        <Topbar
          pageTitle={getPageTitle(location.pathname)}
          user={user}
          menuButtonRef={menuButtonRef}
          navigationOpen={navigationOpen}
          onOpenNavigation={() => setNavigationOpen(true)}
        />
        <main id="main-content" className="app-main" tabIndex={-1}>
          <Outlet />
        </main>
      </div>
    </div>
  );
}
