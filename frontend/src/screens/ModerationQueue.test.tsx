import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import Screen from "./ModerationQueue";

vi.mock("@/api/client", () => ({
  api: { GET: vi.fn(), POST: vi.fn(), PATCH: vi.fn(), DELETE: vi.fn() },
}));

function renderScreen() {
  return render(
    <MemoryRouter initialEntries={["/moderation-queue"]}>
      <Screen />
    </MemoryRouter>,
  );
}

describe("ModerationQueue screen", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-047] shows reported posts with the reported content, who reported it, and the reason given", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiOk({
        items: [
          {
            id: "rpt-1",
            postId: "p-1",
            postText: "Doubling the first fifty wallets that send to this address.",
            reporterUsername: "tomaszw",
            reason: "Spam or scam",
            createdAt: "2026-12-17T08:41:00Z",
          },
        ],
        page: 1,
        hasMore: false,
      }),
    );

    renderScreen();

    expect(await screen.findByTestId("moderation-report-rpt-1")).toBeInTheDocument();
    expect(
      screen.getByText("Doubling the first fifty wallets that send to this address."),
    ).toBeInTheDocument();
    expect(screen.getByText("Reported by @tomaszw")).toBeInTheDocument();
    expect(screen.getByText("Spam or scam")).toBeInTheDocument();
  });

  it("[AC-047] shows that no reason was given when the report omitted one", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiOk({
        items: [
          {
            id: "rpt-2",
            postId: "p-2",
            postText: "A post reported with no reason.",
            reporterUsername: "ilsemk",
            reason: null,
            createdAt: "2026-12-17T08:41:00Z",
          },
        ],
        page: 1,
        hasMore: false,
      }),
    );

    renderScreen();

    expect(await screen.findByTestId("moderation-report-rpt-2")).toBeInTheDocument();
    expect(screen.getByText("No reason given")).toBeInTheDocument();
  });

  it("[AC-047] shows an empty state when the queue has no reports", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ items: [], page: 1, hasMore: false }));

    renderScreen();

    expect(await screen.findByText("No reports to review")).toBeInTheDocument();
  });

  it("[AC-048] shows the queue is refused to a regular member", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiError({ detail: "Only an admin or moderator can open the moderation queue." }, 403),
    );

    renderScreen();

    expect(await screen.findByTestId("moderation-forbidden")).toHaveTextContent(
      "Only an admin or moderator can open the moderation queue.",
    );
  });

  it("shows a loading state while the queue is being fetched", () => {
    vi.mocked(api.GET).mockReturnValue(new Promise(() => {}) as never);

    renderScreen();

    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  it("shows an error with a retry when the request fails for another reason", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiError({ detail: "Server error" }, 500));

    renderScreen();

    await waitFor(() => expect(screen.getByTestId("moderation-error")).toBeInTheDocument());
  });
});
