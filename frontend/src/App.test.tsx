import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import App from "./App";

vi.mock("@/api/client", () => ({
  api: { GET: vi.fn(), POST: vi.fn() },
}));

describe("App", () => {
  it("opens on Sign in / Register, with no menu around it", () => {
    const { container } = render(
      <MemoryRouter>
        <App />
      </MemoryRouter>,
    );
    expect(container.firstChild).not.toBeNull();
    // The menu belongs to the screens behind sign-in, so none of its links is here.
    expect(screen.queryByRole("link", { name: "Feed" })).toBeNull();
  });
});

describe("App member-only routes", () => {
  beforeEach(() => {
    vi.mocked(api.GET).mockReset();
    vi.mocked(api.POST).mockReset();
    window.localStorage.clear();
  });

  it("[AC-007] sends a visitor with no session straight to sign in", () => {
    render(
      <MemoryRouter initialEntries={["/profile"]}>
        <App />
      </MemoryRouter>,
    );

    expect(api.GET).not.toHaveBeenCalled();
    expect(screen.queryByRole("link", { name: "Feed" })).toBeNull();
  });

  it("[AC-007] sends a member whose session has expired back to sign in", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    vi.mocked(api.GET).mockResolvedValue({ data: undefined, error: { detail: "Sign in first." } });

    render(
      <MemoryRouter initialEntries={["/profile"]}>
        <App />
      </MemoryRouter>,
    );

    await vi.waitFor(() => expect(window.localStorage.getItem("session_token")).toBeNull());
    expect(screen.queryByRole("link", { name: "Feed" })).toBeNull();
  });

  it("[AC-006] signing out ends the session and returns member-only pages to requiring sign-in", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path: string) => {
      if (path === "/auth/me") return Promise.resolve({ data: {}, error: undefined });
      return Promise.resolve({
        data: { posts: [], page: 1, pageSize: 20, total: 0 },
        error: undefined,
      });
    });
    vi.mocked(api.POST).mockResolvedValue({ data: undefined, error: undefined });

    render(
      <MemoryRouter initialEntries={["/feed"]}>
        <App />
      </MemoryRouter>,
    );

    await screen.findByRole("link", { name: "Feed" });
    fireEvent.click(screen.getByRole("button", { name: "Sign out" }));

    expect(api.POST).toHaveBeenCalledWith("/auth/logout");
    await vi.waitFor(() => expect(window.localStorage.getItem("session_token")).toBeNull());
    await vi.waitFor(() => expect(screen.queryByRole("link", { name: "Feed" })).toBeNull());
  });
});
