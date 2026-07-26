import { render, screen } from "@testing-library/react";

import { App } from "./App";

describe("App", () => {
  it("identifies the FTMS development environment", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", {
        name: "Fleet and Transportation Management System",
      }),
    ).toBeInTheDocument();
  });
});
