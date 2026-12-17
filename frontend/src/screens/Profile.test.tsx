import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import { clearSessionToken } from "@/lib/api";
import Screen from "./Profile";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));

function renderScreen(username = "elinore") {
  return render(
    <MemoryRouter initialEntries={[`/profile/${username}`]}>
      <Routes>
        <Route path="/profile/:username" element={<Screen />} />
      </Routes>
    </MemoryRouter>,
  );
}

const PROFILE = {
  username: "elinore",
  displayName: "Elinore Vance",
  bio: "Sound editor in Lisbon.",
  followersCount: 1284,
  followingCount: 212,
};

describe("Profile screen", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-011] shows the member's username, display name, bio and posts", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(
        apiOk({
          items: [
            {
              id: "p-1",
              text: "Cut four seconds of silence out of a documentary.",
              publishedAt: "2026-12-16T08:40:00Z",
            },
          ],
          page: 1,
          hasMore: false,
        }),
      );
    });

    renderScreen();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    expect(screen.getByText("@elinore")).toBeInTheDocument();
    expect(screen.getByText("Sound editor in Lisbon.")).toBeInTheDocument();
    expect(
      await screen.findByText("Cut four seconds of silence out of a documentary."),
    ).toBeInTheDocument();
  });

  it("[AC-012] shows the same public profile when the visitor is signed out", async () => {
    clearSessionToken();
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    renderScreen();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    expect(screen.getByText("@elinore")).toBeInTheDocument();
  });

  it("[AC-011] shows the empty-posts message when the member has not posted", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    renderScreen();

    expect(await screen.findByText("Elinore Vance has not posted yet")).toBeInTheDocument();
  });

  it("[AC-011] shows the not-found message for a username no account has", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiError({}, 404));
      return Promise.resolve(apiError({}, 404));
    });

    renderScreen("nobody");

    expect(await screen.findByText("No member exists with this username.")).toBeInTheDocument();
  });

  it("[AC-011] shows a message when the posts fail to load but keeps the profile visible", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiError({}, 500));
    });

    renderScreen();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    expect(await screen.findByText("Something went wrong. Try again.")).toBeInTheDocument();
  });
});
