import type { RefObject } from "react";
import { NavLink } from "react-router-dom";

import { BrandMark } from "../brand/BrandMark";
import { NavigationIcon, navigationItems } from "./navigation";

interface SidebarProps {
  open: boolean;
  closeButtonRef: RefObject<HTMLButtonElement | null>;
  onClose: () => void;
}

export function Sidebar({
  open,
  closeButtonRef,
  onClose,
}: SidebarProps) {
  return (
    <>
      <button
        type="button"
        className={`app-shell__scrim ${open ? "app-shell__scrim--visible" : ""}`}
        aria-label="Close navigation"
        onClick={onClose}
        tabIndex={open ? 0 : -1}
      />
      <aside
        id="app-sidebar"
        className={`app-sidebar ${open ? "app-sidebar--open" : ""}`}
      >
        <div className="app-sidebar__brand">
          <BrandMark tone="light" compact />
          <button
            ref={closeButtonRef}
            type="button"
            className="app-sidebar__close"
            aria-label="Close navigation"
            onClick={onClose}
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M6 6l12 12M18 6L6 18" />
            </svg>
          </button>
        </div>

        <nav className="app-sidebar__navigation" aria-label="Primary navigation">
          <p className="app-sidebar__section-label">Fleet Operations</p>
          <ul>
            {navigationItems.map((item) => (
              <li key={item.path}>
                <NavLink
                  to={item.path}
                  end={item.path === "/"}
                  onClick={onClose}
                  className={({ isActive }) =>
                    `app-sidebar__link ${
                      isActive ? "app-sidebar__link--active" : ""
                    }`
                  }
                >
                  <NavigationIcon name={item.icon} />
                  <span>{item.label}</span>
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>

        <footer className="app-sidebar__footer">
          <span>FTMS</span>
          <p>Internal Operations Platform</p>
        </footer>
      </aside>
    </>
  );
}
