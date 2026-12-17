import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import { clearSessionToken, getSessionToken, setSessionToken } from "@/lib/api";
import Screen from "./Profile";

vi.mock("@/api/client", () => ({
  api: { GET: vi.fn(), POST: vi.fn(), PATCH: vi.fn(), DELETE: vi.fn() },
}));

function renderScreen(username = "elinore") {
  return render(
    <MemoryRouter initialEntries={[`/profile/${username}`]}>
      <Routes>
        <Route path="/profile/:username" element={<Screen />} />
      </Routes>
    </MemoryRouter>,
  );
}

function renderOwnProfile() {
  return render(
    <MemoryRouter initialEntries={["/profile"]}>
      <Routes>
        <Route path="/profile" element={<Screen />} />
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

  it("[AC-013] shows the follower and following counts from the profile endpoint", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}")
        return Promise.resolve(apiOk({ ...PROFILE, followersCount: 3, followingCount: 2 }));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    renderScreen();

    expect(await screen.findByTestId("followers-count")).toHaveTextContent("3 followers");
    expect(screen.getByTestId("following-count")).toHaveTextContent("2 following");
  });

  it("[AC-014] reflects updated follower and following counts after a reload", async () => {
    let counts = { followersCount: 3, followingCount: 2 };
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk({ ...PROFILE, ...counts }));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    const { unmount } = renderScreen();
    expect(await screen.findByTestId("followers-count")).toHaveTextContent("3 followers");
    expect(screen.getByTestId("following-count")).toHaveTextContent("2 following");
    unmount();

    counts = { followersCount: 4, followingCount: 1 };
    renderScreen();
    expect(await screen.findByTestId("followers-count")).toHaveTextContent("4 followers");
    expect(screen.getByTestId("following-count")).toHaveTextContent("1 following");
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

  it("[AC-015] saves an updated display name and bio and shows the result", async () => {
    const user = userEvent.setup();
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.PATCH).mockResolvedValue(
      apiOk({
        ...PROFILE,
        displayName: "Elinore V.",
        bio: "Sound editor and mixer in Lisbon.",
      }),
    );

    renderOwnProfile();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    await user.click(screen.getByTestId("edit-profile-btn"));

    const nameField = screen.getByTestId("display-name-input");
    const bioField = screen.getByTestId("bio-input");
    await user.clear(nameField);
    await user.type(nameField, "Elinore V.");
    await user.clear(bioField);
    await user.type(bioField, "Sound editor and mixer in Lisbon.");
    await user.click(screen.getByTestId("save-profile-btn"));

    expect(await screen.findByText("Elinore V.")).toBeInTheDocument();
    expect(await screen.findByText("Sound editor and mixer in Lisbon.")).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.queryByTestId("bio-input")).not.toBeInTheDocument();
    });
  });

  it("[AC-016] shows the too-long-bio message and keeps the form open", async () => {
    const user = userEvent.setup();
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.PATCH).mockResolvedValue(apiError({}, 422));

    renderOwnProfile();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    await user.click(screen.getByTestId("edit-profile-btn"));
    await user.type(screen.getByTestId("bio-input"), " ".repeat(1) + "x".repeat(300));
    await user.click(screen.getByTestId("save-profile-btn"));

    expect(await screen.findByText("That bio is too long.")).toBeInTheDocument();
    expect(screen.getByTestId("bio-input")).toBeInTheDocument();
  });

  it("[AC-026] follows the member, increases the follower count and shows Following", async () => {
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-2", email: "viewer@example.com", username: "viewer", role: "member" }),
        );
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.POST).mockResolvedValue(apiOk({ followedUserId: "elinore" }, 201));

    renderScreen();

    const followBtn = await screen.findByTestId("follow-btn");
    expect(screen.getByTestId("followers-count")).toHaveTextContent("1284 followers");

    await userEvent.click(followBtn);

    expect(await screen.findByText("Following")).toBeInTheDocument();
    expect(screen.getByTestId("followers-count")).toHaveTextContent("1285 followers");
    expect(vi.mocked(api.POST)).toHaveBeenCalledWith(
      "/users/{id}/follow",
      expect.objectContaining({ params: { path: { id: "elinore" } } }),
    );
  });

  it("[AC-028] unfollows the member and decreases the follower count", async () => {
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-2", email: "viewer@example.com", username: "viewer", role: "member" }),
        );
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.POST).mockResolvedValue(apiOk({ followedUserId: "elinore" }, 201));
    vi.mocked(api.DELETE).mockResolvedValue(apiOk(undefined, 204));

    renderScreen();

    const followBtn = await screen.findByTestId("follow-btn");
    await userEvent.click(followBtn);
    expect(await screen.findByText("Following")).toBeInTheDocument();
    expect(screen.getByTestId("followers-count")).toHaveTextContent("1285 followers");

    await userEvent.click(screen.getByTestId("follow-btn"));

    await waitFor(() => {
      expect(screen.getByTestId("follow-btn")).toHaveTextContent("Follow");
    });
    expect(screen.getByTestId("followers-count")).toHaveTextContent("1284 followers");
    expect(vi.mocked(api.DELETE)).toHaveBeenCalledWith(
      "/users/{id}/follow",
      expect.objectContaining({ params: { path: { id: "elinore" } } }),
    );
  });

  it("[AC-028] shows an error and leaves the follow state unchanged when unfollow fails", async () => {
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-2", email: "viewer@example.com", username: "viewer", role: "member" }),
        );
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.POST).mockResolvedValue(apiOk({ followedUserId: "elinore" }, 201));
    vi.mocked(api.DELETE).mockResolvedValue(apiError({}, 500));

    renderScreen();

    const followBtn = await screen.findByTestId("follow-btn");
    await userEvent.click(followBtn);
    expect(await screen.findByText("Following")).toBeInTheDocument();

    await userEvent.click(screen.getByTestId("follow-btn"));

    expect(await screen.findByText("Something went wrong. Try again.")).toBeInTheDocument();
    expect(screen.getByTestId("follow-btn")).toHaveTextContent("Following");
    expect(screen.getByTestId("followers-count")).toHaveTextContent("1285 followers");
  });

  it("[AC-027] hides the follow control on the signed-in member's own profile", async () => {
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    renderScreen();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    expect(screen.queryByTestId("follow-btn")).not.toBeInTheDocument();
  });

  it("[AC-027] hides the follow control when the visitor is signed out", async () => {
    clearSessionToken();
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    renderScreen();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    expect(screen.queryByTestId("follow-btn")).not.toBeInTheDocument();
  });

  it("[AC-022] deletes the owner's post after confirming and removes it from the profile", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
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
    vi.mocked(api.DELETE).mockResolvedValue(apiOk(undefined, 204));

    renderOwnProfile();

    expect(
      await screen.findByText("Cut four seconds of silence out of a documentary."),
    ).toBeInTheDocument();

    await userEvent.click(screen.getByTestId("delete-post-p-1"));
    await userEvent.click(screen.getByTestId("confirm-delete-post-p-1"));

    expect(api.DELETE).toHaveBeenCalledWith("/posts/{post_id}", {
      params: { path: { post_id: "p-1" } },
    });
    await waitFor(() => {
      expect(
        screen.queryByText("Cut four seconds of silence out of a documentary."),
      ).not.toBeInTheDocument();
    });
  });

  it("[AC-022] shows an error and keeps the post when deleting fails", async () => {
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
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
    vi.mocked(api.DELETE).mockResolvedValue(apiError({}, 500));

    renderOwnProfile();

    expect(
      await screen.findByText("Cut four seconds of silence out of a documentary."),
    ).toBeInTheDocument();

    await userEvent.click(screen.getByTestId("delete-post-p-1"));
    await userEvent.click(screen.getByTestId("confirm-delete-post-p-1"));

    expect(
      await screen.findByText("Something went wrong deleting your post. Try again."),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Cut four seconds of silence out of a documentary."),
    ).toBeInTheDocument();
  });

  it("[AC-023] shows no delete control on another member's post", async () => {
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

    expect(
      await screen.findByText("Cut four seconds of silence out of a documentary."),
    ).toBeInTheDocument();
    expect(screen.queryByTestId("delete-post-p-1")).not.toBeInTheDocument();
  });

  it("[AC-008] confirming deletion calls the endpoint, ends the session and signs the member out", async () => {
    const user = userEvent.setup();
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.DELETE).mockResolvedValue(apiOk(undefined, 204));

    renderOwnProfile();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    await user.click(screen.getByTestId("delete-account-btn"));
    await user.click(screen.getByTestId("confirm-delete-btn"));

    await waitFor(() => {
      expect(vi.mocked(api.DELETE)).toHaveBeenCalledWith(
        "/account",
        expect.objectContaining({ body: { confirm: true } }),
      );
    });
    await waitFor(() => {
      expect(getSessionToken()).toBeNull();
    });
  });

  it("[AC-010] cancelling the confirmation leaves the account unchanged", async () => {
    const user = userEvent.setup();
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });

    renderOwnProfile();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    await user.click(screen.getByTestId("delete-account-btn"));
    expect(screen.getByTestId("confirm-delete-btn")).toBeInTheDocument();

    await user.click(screen.getByTestId("cancel-delete-btn"));

    expect(screen.queryByTestId("confirm-delete-btn")).not.toBeInTheDocument();
    expect(vi.mocked(api.DELETE)).not.toHaveBeenCalled();
    expect(getSessionToken()).not.toBeNull();
    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
  });

  it("[AC-008] shows an error and keeps the account when deletion fails", async () => {
    const user = userEvent.setup();
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.GET).mockImplementation((path) => {
      if (path === "/auth/me")
        return Promise.resolve(
          apiOk({ id: "u-1", email: "elinore@example.com", username: "elinore", role: "member" }),
        );
      if (path === "/users/{username}") return Promise.resolve(apiOk(PROFILE));
      return Promise.resolve(apiOk({ items: [], page: 1, hasMore: false }));
    });
    vi.mocked(api.DELETE).mockResolvedValue(apiError({}, 400));

    renderOwnProfile();

    expect(await screen.findByText("Elinore Vance")).toBeInTheDocument();
    await user.click(screen.getByTestId("delete-account-btn"));
    await user.click(screen.getByTestId("confirm-delete-btn"));

    expect(await screen.findByText("Something went wrong. Try again.")).toBeInTheDocument();
    expect(getSessionToken()).not.toBeNull();
  });
});
