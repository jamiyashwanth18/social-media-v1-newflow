import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import Screen from "./Notifications";

vi.mock("@/api/client", () => ({
  api: { GET: vi.fn(), POST: vi.fn() },
}));

const mockNavigate = vi.hoisted(() => vi.fn());
vi.mock("@/lib/navigate", () => ({ useNavigate: () => mockNavigate }));

function renderScreen() {
  return render(
    <MemoryRouter>
      <Screen />
    </MemoryRouter>,
  );
}

describe("Notifications screen", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-042] shows a notification that a member started following the caller", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({
        items: [
          {
            id: "n-1",
            type: "follow",
            actorUsername: "heddalind",
            postId: null,
            createdAt: "2026-12-17T10:00:00Z",
            isRead: false,
          },
        ],
        unreadCount: 1,
        page: 1,
        hasMore: false,
      }),
    );
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk({ unreadCount: 0 }));

    renderScreen();

    expect(await screen.findByText("@heddalind started following you")).toBeInTheDocument();
  });

  it("[AC-043] shows a notification identifying the member, the action and the relevant post", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({
        items: [
          {
            id: "n-2",
            type: "like",
            actorUsername: "ousdiallo",
            postId: "post-55",
            createdAt: "2026-12-17T11:00:00Z",
            isRead: false,
          },
        ],
        unreadCount: 1,
        page: 1,
        hasMore: false,
      }),
    );
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk({ unreadCount: 0 }));

    renderScreen();

    expect(await screen.findByText("@ousdiallo liked your post")).toBeInTheDocument();
    expect(screen.getByText("On your post post-55")).toBeInTheDocument();
  });

  it("[AC-044] marks unread notifications as read on view and updates the unread indicator", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({
        items: [
          {
            id: "n-3",
            type: "reply",
            actorUsername: "teovasquez",
            postId: "post-9",
            createdAt: "2026-12-17T09:00:00Z",
            isRead: false,
          },
        ],
        unreadCount: 1,
        page: 1,
        hasMore: false,
      }),
    );
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk({ unreadCount: 0 }));

    renderScreen();

    await screen.findByText("@teovasquez replied to your post");
    expect(api.POST).toHaveBeenCalledWith("/notifications/read", { body: { ids: ["n-3"] } });
    expect(await screen.findByTestId("unread-count")).toHaveTextContent("0");
    expect(screen.queryByText("Unread", { selector: "span.shrink-0" })).not.toBeInTheDocument();
  });

  it("[AC-044] does not call mark-as-read when there are no unread notifications", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({
        items: [
          {
            id: "n-4",
            type: "follow",
            actorUsername: "jonasweiss",
            postId: null,
            createdAt: "2026-12-15T09:00:00Z",
            isRead: true,
          },
        ],
        unreadCount: 0,
        page: 1,
        hasMore: false,
      }),
    );

    renderScreen();

    await screen.findByText("@jonasweiss started following you");
    expect(api.POST).not.toHaveBeenCalled();
    expect(screen.getByTestId("unread-count")).toHaveTextContent("0");
  });

  it("shows the empty state when there are no notifications", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({ items: [], unreadCount: 0, page: 1, hasMore: false }),
    );

    renderScreen();

    expect(await screen.findByText("No one has reached you yet")).toBeInTheDocument();
  });

  it("shows an error state and can retry when the notifications fail to load", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();

    expect(await screen.findByText("Your notifications did not load")).toBeInTheDocument();

    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({ items: [], unreadCount: 0, page: 1, hasMore: false }),
    );
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));

    expect(await screen.findByText("No one has reached you yet")).toBeInTheDocument();
  });

  it("navigates to the profile when a follow notification is opened", async () => {
    vi.mocked(api.GET).mockResolvedValueOnce(
      apiOk({
        items: [
          {
            id: "n-5",
            type: "follow",
            actorUsername: "heddalind",
            postId: null,
            createdAt: "2026-12-17T10:00:00Z",
            isRead: true,
          },
        ],
        unreadCount: 0,
        page: 1,
        hasMore: false,
      }),
    );

    renderScreen();
    const entry = await screen.findByText("@heddalind started following you");
    await userEvent.click(within(entry.closest("li") as HTMLElement).getByRole("button"));

    expect(mockNavigate).toHaveBeenCalledWith("profile");
  });
});
