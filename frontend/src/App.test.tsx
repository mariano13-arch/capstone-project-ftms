import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { App } from "./App";
import {
  AuthApiError,
  getCurrentUser,
  login,
  logout,
  type AuthenticatedUser,
} from "./api/auth";
import { AuthProvider } from "./auth/AuthContext";

vi.mock("./api/auth", async (importOriginal) => {
  const original = await importOriginal<typeof import("./api/auth")>();
  return {
    ...original,
    getCurrentUser: vi.fn(),
    login: vi.fn(),
    logout: vi.fn(),
  };
});

const admin: AuthenticatedUser = {
  id: "3a58a462-02b8-43aa-bbc4-edcb31cbd18c",
  email: "admin@example.com",
  display_name: "Development Super Admin",
  role: "super_admin",
};

type MediaQueryChangeListener = (event: MediaQueryListEvent) => void;

function installDesktopViewportMock() {
  const listeners = new Set<MediaQueryChangeListener>();
  let matches = false;
  const media = "(min-width: 901px)";
  const mediaQueryList = {
    get matches() {
      return matches;
    },
    media,
    onchange: null,
    addEventListener: (
      _type: string,
      listener: EventListenerOrEventListenerObject,
    ) => listeners.add(listener as MediaQueryChangeListener),
    removeEventListener: (
      _type: string,
      listener: EventListenerOrEventListenerObject,
    ) => listeners.delete(listener as MediaQueryChangeListener),
    addListener: (listener: MediaQueryChangeListener) =>
      listeners.add(listener),
    removeListener: (listener: MediaQueryChangeListener) =>
      listeners.delete(listener),
    dispatchEvent: () => true,
  } as MediaQueryList;

  vi.stubGlobal("matchMedia", vi.fn(() => mediaQueryList));

  return {
    listenerCount: () => listeners.size,
    setDesktopViewport(nextMatches: boolean) {
      matches = nextMatches;
      const event = { matches, media } as MediaQueryListEvent;
      listeners.forEach((listener) => listener(event));
    },
  };
}

function renderApp(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

describe("authentication routes", () => {
  let viewport: ReturnType<typeof installDesktopViewportMock>;

  beforeEach(() => {
    viewport = installDesktopViewportMock();
    document.body.style.overflow = "";
    vi.mocked(getCurrentUser).mockReset();
    vi.mocked(login).mockReset();
    vi.mocked(logout).mockReset();
  });

  afterEach(() => {
    document.body.style.overflow = "";
    vi.unstubAllGlobals();
  });

  it("redirects an unauthenticated visitor to login", async () => {
    vi.mocked(getCurrentUser).mockRejectedValue(
      new AuthApiError("Authentication is required.", 401, "unauthenticated"),
    );

    renderApp("/");

    expect(
      await screen.findByRole("heading", {
        name: "Fleet & Transportation Management System",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "Intelligent fleet monitoring, dispatching, and vehicle analytics for hospitality operations.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getAllByRole("img", { name: "Oxford Suites Makati" }),
    ).toHaveLength(2);
  });

  it("shows the branded loader while restoring a session", () => {
    vi.mocked(getCurrentUser).mockReturnValue(new Promise(() => {}));

    renderApp("/login");

    expect(
      screen.getByRole("status", {
        name: "Initializing Fleet Operations",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("img", { name: "Oxford Suites Makati" }),
    ).toBeInTheDocument();
  });

  it("redirects an authenticated visitor away from login", async () => {
    vi.mocked(getCurrentUser).mockResolvedValue(admin);

    renderApp("/login");

    expect(
      await screen.findByRole("heading", {
        name: "Welcome back, Development Super Admin",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("Super Admin")).toBeInTheDocument();
  });

  it("validates fields and toggles password visibility", async () => {
    vi.mocked(getCurrentUser).mockRejectedValue(
      new AuthApiError("Authentication is required.", 401, "unauthenticated"),
    );
    renderApp("/login");
    const submit = await screen.findByRole("button", { name: "Sign In" });

    fireEvent.click(submit);

    expect(screen.getByText("Email is required.")).toBeInTheDocument();
    expect(screen.getByText("Password is required.")).toBeInTheDocument();
    expect(login).not.toHaveBeenCalled();

    const password = screen.getByLabelText("Password");
    expect(password).toHaveAttribute("type", "password");
    fireEvent.click(screen.getByRole("button", { name: "Show password" }));
    expect(password).toHaveAttribute("type", "text");
  });

  it("logs in and renders the protected dashboard shell", async () => {
    vi.mocked(getCurrentUser).mockRejectedValue(
      new AuthApiError("Authentication is required.", 401, "unauthenticated"),
    );
    vi.mocked(login).mockResolvedValue(admin);
    renderApp("/login");

    fireEvent.change(await screen.findByLabelText("Email address"), {
      target: { value: " ADMIN@example.com " },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "development-password" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));

    expect(login).toHaveBeenCalledWith(
      "ADMIN@example.com",
      "development-password",
    );
    expect(
      await screen.findByRole("heading", {
        name: "Welcome back, Development Super Admin",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("Super Admin")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Logout" })).toBeInTheDocument();
  });

  it("renders every protected navigation destination", async () => {
    vi.mocked(getCurrentUser).mockResolvedValue(admin);
    renderApp("/");

    const navigation = await screen.findByRole("navigation", {
      name: "Primary navigation",
    });
    const destinations = [
      ["Dashboard", "Welcome back, Development Super Admin"],
      ["Vehicles", "Vehicles"],
      ["Live Tracking", "Live Tracking"],
      ["Dispatching", "Dispatching"],
      ["Drivers", "Drivers"],
      ["Fuel Analytics", "Fuel Analytics"],
      ["Maintenance", "Maintenance"],
      ["Reports", "Reports"],
      ["System Settings", "System Settings"],
    ] as const;

    expect(navigation).toBeInTheDocument();

    for (const [linkName, headingName] of destinations) {
      const link = screen.getByRole("link", { name: linkName });
      fireEvent.click(link);

      expect(
        await screen.findByRole("heading", { name: headingName }),
      ).toBeInTheDocument();
      expect(link).toHaveAttribute("aria-current", "page");
    }
  });

  it("opens on the first interaction and closes the mobile navigation accessibly", async () => {
    vi.mocked(getCurrentUser).mockResolvedValue(admin);
    renderApp("/");

    const menuButton = await screen.findByRole("button", {
      name: "Open navigation",
    });
    expect(menuButton).toHaveAttribute("aria-expanded", "false");

    fireEvent.click(menuButton);
    expect(menuButton).toHaveAttribute("aria-expanded", "true");
    expect(screen.getAllByRole("button", { name: "Close navigation" })).toHaveLength(
      2,
    );
    await waitFor(() =>
      expect(
        screen.getAllByRole("button", { name: "Close navigation" })[1],
      ).toHaveFocus(),
    );
    expect(menuButton).toHaveAttribute("aria-expanded", "true");

    fireEvent.keyDown(document, { key: "Escape" });
    expect(menuButton).toHaveAttribute("aria-expanded", "false");
    expect(menuButton).toHaveFocus();
  });

  it("closes the mobile drawer and restores scrolling in desktop mode", async () => {
    document.body.style.overflow = "auto";
    vi.mocked(getCurrentUser).mockResolvedValue(admin);
    renderApp("/");

    const menuButton = await screen.findByRole("button", {
      name: "Open navigation",
    });
    const logoutButton = screen.getByRole("button", { name: "Logout" });

    fireEvent.click(menuButton);
    expect(menuButton).toHaveAttribute("aria-expanded", "true");
    await waitFor(() => expect(document.body.style.overflow).toBe("hidden"));

    logoutButton.focus();
    act(() => viewport.setDesktopViewport(true));

    await waitFor(() =>
      expect(menuButton).toHaveAttribute("aria-expanded", "false"),
    );
    expect(document.body.style.overflow).toBe("auto");
    expect(logoutButton).toHaveFocus();
    expect(menuButton).not.toHaveFocus();

    act(() => viewport.setDesktopViewport(false));
    fireEvent.click(menuButton);

    expect(menuButton).toHaveAttribute("aria-expanded", "true");
    await waitFor(() => expect(document.body.style.overflow).toBe("hidden"));

    fireEvent.click(
      screen.getAllByRole("button", { name: "Close navigation" })[1],
    );
    expect(menuButton).toHaveAttribute("aria-expanded", "false");
    expect(document.body.style.overflow).toBe("auto");
    expect(menuButton).toHaveFocus();
  });

  it("cleans up viewport and overflow state when the layout unmounts", async () => {
    document.body.style.overflow = "scroll";
    vi.mocked(getCurrentUser).mockResolvedValue(admin);
    const { unmount } = renderApp("/");

    fireEvent.click(
      await screen.findByRole("button", { name: "Open navigation" }),
    );
    await waitFor(() => expect(document.body.style.overflow).toBe("hidden"));
    expect(viewport.listenerCount()).toBe(1);

    unmount();

    expect(document.body.style.overflow).toBe("scroll");
    expect(viewport.listenerCount()).toBe(0);
  });

  it("shows a stable invalid-credentials error", async () => {
    vi.mocked(getCurrentUser).mockRejectedValue(
      new AuthApiError("Authentication is required.", 401, "unauthenticated"),
    );
    vi.mocked(login).mockRejectedValue(
      new AuthApiError(
        "Email or password is incorrect.",
        401,
        "invalid_credentials",
      ),
    );
    renderApp("/login");

    fireEvent.change(await screen.findByLabelText("Email address"), {
      target: { value: "admin@example.com" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "incorrect" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));

    expect(
      await screen.findByRole("alert", {
        name: "",
      }),
    ).toHaveTextContent("Email or password is incorrect.");
  });

  it("logs out and returns to login", async () => {
    vi.mocked(getCurrentUser).mockResolvedValue(admin);
    vi.mocked(logout).mockResolvedValue();
    renderApp("/");

    fireEvent.click(await screen.findByRole("button", { name: "Logout" }));

    await waitFor(() => expect(logout).toHaveBeenCalledOnce());
    expect(
      await screen.findByRole("heading", {
        name: "Fleet & Transportation Management System",
      }),
    ).toBeInTheDocument();
  });

  it("disables login controls while authentication is pending", async () => {
    vi.mocked(getCurrentUser).mockRejectedValue(
      new AuthApiError("Authentication is required.", 401, "unauthenticated"),
    );
    vi.mocked(login).mockReturnValue(new Promise(() => {}));
    renderApp("/login");

    const email = await screen.findByLabelText("Email address");
    const password = screen.getByLabelText("Password");
    fireEvent.change(email, { target: { value: "admin@example.com" } });
    fireEvent.change(password, {
      target: { value: "development-password" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));

    expect(
      await screen.findByRole("button", { name: "Signing in…" }),
    ).toBeDisabled();
    expect(email).toBeDisabled();
    expect(password).toBeDisabled();
  });
});
