import type { ReactNode } from "react";

export type NavigationIconName =
  | "dashboard"
  | "vehicles"
  | "tracking"
  | "dispatching"
  | "drivers"
  | "fuel"
  | "maintenance"
  | "reports"
  | "settings";

export interface NavigationItem {
  label: string;
  path: string;
  icon: NavigationIconName;
}

export const navigationItems: NavigationItem[] = [
  { label: "Dashboard", path: "/", icon: "dashboard" },
  { label: "Vehicles", path: "/vehicles", icon: "vehicles" },
  { label: "Live Tracking", path: "/tracking", icon: "tracking" },
  { label: "Dispatching", path: "/dispatching", icon: "dispatching" },
  { label: "Drivers", path: "/drivers", icon: "drivers" },
  { label: "Fuel Analytics", path: "/fuel-analytics", icon: "fuel" },
  { label: "Maintenance", path: "/maintenance", icon: "maintenance" },
  { label: "Reports", path: "/reports", icon: "reports" },
  { label: "System Settings", path: "/settings", icon: "settings" },
];

export function getPageTitle(pathname: string): string {
  return (
    navigationItems.find((item) => item.path === pathname)?.label ?? "Dashboard"
  );
}

function IconFrame({ children }: { children: ReactNode }) {
  return (
    <svg
      className="navigation-icon"
      viewBox="0 0 24 24"
      aria-hidden="true"
      focusable="false"
    >
      {children}
    </svg>
  );
}

export function NavigationIcon({ name }: { name: NavigationIconName }) {
  switch (name) {
    case "dashboard":
      return (
        <IconFrame>
          <rect x="3" y="3" width="7" height="7" rx="1" />
          <rect x="14" y="3" width="7" height="7" rx="1" />
          <rect x="3" y="14" width="7" height="7" rx="1" />
          <rect x="14" y="14" width="7" height="7" rx="1" />
        </IconFrame>
      );
    case "vehicles":
      return (
        <IconFrame>
          <path d="M4 16V9.8L6.1 5h11.8L20 9.8V16" />
          <path d="M4 11h16M7 16v2M17 16v2" />
          <circle cx="7" cy="14" r="1" />
          <circle cx="17" cy="14" r="1" />
        </IconFrame>
      );
    case "tracking":
      return (
        <IconFrame>
          <path d="M12 21s6-5.5 6-11a6 6 0 10-12 0c0 5.5 6 11 6 11z" />
          <circle cx="12" cy="10" r="2.2" />
        </IconFrame>
      );
    case "dispatching":
      return (
        <IconFrame>
          <path d="M4 6h10M4 12h7M4 18h5" />
          <path d="M14 15l3-3 3 3M17 12v7" />
        </IconFrame>
      );
    case "drivers":
      return (
        <IconFrame>
          <circle cx="12" cy="8" r="3.5" />
          <path d="M5 20a7 7 0 0114 0" />
        </IconFrame>
      );
    case "fuel":
      return (
        <IconFrame>
          <path d="M5 21V4h10v17M5 9h10M3 21h14" />
          <path d="M15 7h2l3 3v7a2 2 0 01-4 0v-4" />
        </IconFrame>
      );
    case "maintenance":
      return (
        <IconFrame>
          <path d="M14.5 6.5a4.5 4.5 0 01-5.8 5.8L4 17l3 3 4.7-4.7a4.5 4.5 0 005.8-5.8l-3 3-3-3 3-3z" />
        </IconFrame>
      );
    case "reports":
      return (
        <IconFrame>
          <path d="M5 21V3h10l4 4v14H5zM15 3v5h4" />
          <path d="M8 12h8M8 16h8" />
        </IconFrame>
      );
    case "settings":
      return (
        <IconFrame>
          <circle cx="12" cy="12" r="3" />
          <path d="M19 13.5l1.5 1.2-2 3.4-1.9-.8a7.5 7.5 0 01-2.1 1.2l-.3 2h-4l-.3-2a7.5 7.5 0 01-2.1-1.2l-1.9.8-2-3.4L5.5 13a7.4 7.4 0 010-2L4 9.8l2-3.4 1.9.8a7.5 7.5 0 012.1-1.2l.3-2h4l.3 2a7.5 7.5 0 012.1 1.2l1.9-.8 2 3.4-1.5 1.2a7.4 7.4 0 010 2.5z" />
        </IconFrame>
      );
  }
}
