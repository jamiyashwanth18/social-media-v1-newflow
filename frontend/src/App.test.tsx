import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiOk } from "@/api/test-responses";
import { clearSessionToken, getSessionToken, setSessionToken } from "@/lib/api";
import App from "./App";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));

describe("App", () => {
  beforeEach(() => {
    clearSessionToken();
  });

  afterEach(() => {
    vi.clearAllMocks();
    clearSessionToken();
  });

  it("opens on Sign in or register, with no menu around it", () => {
    const { container } = render(
      <MemoryRouter>
        <App />
      </MemoryRouter>,
    );
    expect(container.firstChild).not.toBeNull();
    // The menu belongs to the screens behind sign-in, so none of its links is here.
    expect(screen.queryByRole("link", { name: "Feed" })).toBeNull();
  });

  it("[AC-006] without a session, a member-only page is not reachable and sign-in shows instead", () => {
    render(
      <MemoryRouter initialEntries={["/feed"]}>
        <App />
      </MemoryRouter>,
    );
    expect(screen.queryByRole("link", { name: "Feed" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Sign in" })).not.toBeNull();
  });

  it("[AC-006] signing out ends the session and sends the member back to sign in", async () => {
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk(undefined, 204));

    render(
      <MemoryRouter initialEntries={["/feed"]}>
        <App />
      </MemoryRouter>,
    );
    expect(screen.getByRole("link", { name: "Feed" })).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Sign out" }));

    expect(api.POST).toHaveBeenCalledWith("/auth/logout");
    expect(getSessionToken()).toBeNull();
    expect(await screen.findByRole("button", { name: "Sign in" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Feed" })).toBeNull();
  });
});
