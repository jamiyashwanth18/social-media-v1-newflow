import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import Screen from "./Feed";

vi.mock("@/api/client", () => ({
  api: { GET: vi.fn(), POST: vi.fn(), PATCH: vi.fn(), DELETE: vi.fn() },
}));

type FeedItem = { id: string; text: string; publishedAt: string };

// Routes each GET by path, so a test that only cares about one feed does not have to
// predict how many times the other feed is called, or in what order.
function mockFeeds(responses: {
  home?: { items: FeedItem[]; nextPage: number | null };
  explore?: { items: FeedItem[]; nextPage: number | null };
}) {
  vi.mocked(api.GET).mockImplementation(async (path: string) => {
    if (path === "/feed/home") return apiOk(responses.home ?? { items: [], nextPage: null });
    if (path === "/feed/explore") return apiOk(responses.explore ?? { items: [], nextPage: null });
    return apiOk({ items: [], nextPage: null });
  });
}

function mockHomeFeed(items: FeedItem[], nextPage: number | null = null) {
  mockFeeds({ home: { items, nextPage } });
}

function mockExploreFeed(items: FeedItem[], nextPage: number | null = null) {
  mockFeeds({ explore: { items, nextPage } });
}

const mockNavigate = vi.hoisted(() => vi.fn());
vi.mock("@/lib/navigate", () => ({ useNavigate: () => mockNavigate }));

function renderScreen() {
  return render(
    <MemoryRouter>
      <Screen />
    </MemoryRouter>,
  );
}

function composer() {
  return screen.getByLabelText("Plain text, up to 500 characters");
}

describe("Feed compose box", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-017] publishes the post and shows the time it was created", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(
      apiOk(
        {
          id: "post-1",
          text: "A short thought for today.",
          publishedAt: "2026-12-17T15:36:00Z",
        },
        201,
      ),
    );

    renderScreen();
    await userEvent.type(composer(), "A short thought for today.");
    await userEvent.click(screen.getByRole("button", { name: "Post thought" }));

    expect(api.POST).toHaveBeenCalledWith("/posts", {
      body: { text: "A short thought for today." },
    });
    const notice = await screen.findByRole("status");
    expect(notice).toHaveTextContent(
      "It is on your profile and in the feeds of everyone who follows you.",
    );
    expect(composer()).toHaveValue("");
  });

  it("[AC-018] prevents submitting text over the character limit and shows that it was exceeded", async () => {
    renderScreen();
    await userEvent.type(composer(), "a".repeat(501));
    await userEvent.click(screen.getByRole("button", { name: "Post thought" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "1 characters over the 500 limit. Trim it and post again.",
    );
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-019] rejects submitting an empty post and prompts for text", async () => {
    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Post thought" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Write something first. An empty thought cannot be posted.",
    );
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-017] shows an error and keeps the draft when publishing fails", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiError({}, 422));

    renderScreen();
    await userEvent.type(composer(), "A thought that the server rejects.");
    await userEvent.click(screen.getByRole("button", { name: "Post thought" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong publishing your post. Try again.",
    );
    expect(composer()).toHaveValue("A thought that the server rejects.");
  });
});

describe("Feed post delete", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  const MINE_TEXT =
    "Three years of notebooks in a box under the desk. Keeping two, recycling the rest, and I already feel lighter.";
  const OTHERS_TEXT =
    "Spent the morning rewriting the first paragraph of the report eleven times. The twelfth one was the first draft again.";

  it("[AC-022] deletes the owner's post after confirming and removes it from the feed", async () => {
    vi.mocked(api.DELETE).mockResolvedValueOnce(apiOk(undefined, 204));

    renderScreen();
    const item = screen.getByText(MINE_TEXT).closest("li");
    expect(item).not.toBeNull();

    await userEvent.click(within(item as HTMLElement).getByRole("button", { name: /Delete/ }));
    await userEvent.click(screen.getByRole("button", { name: "Delete post" }));

    expect(api.DELETE).toHaveBeenCalledWith("/posts/{post_id}", {
      params: { path: { post_id: "p-306" } },
    });
    await waitFor(() => {
      expect(screen.queryByText(MINE_TEXT)).not.toBeInTheDocument();
    });
    expect(await screen.findByRole("status")).toHaveTextContent("Post deleted.");
  });

  it("[AC-022] shows an error and keeps the post when deleting fails", async () => {
    vi.mocked(api.DELETE).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();
    const item = screen.getByText(MINE_TEXT).closest("li");

    await userEvent.click(within(item as HTMLElement).getByRole("button", { name: /Delete/ }));
    await userEvent.click(screen.getByRole("button", { name: "Delete post" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong deleting your post. Try again.",
    );
    expect(screen.getByText(MINE_TEXT)).toBeInTheDocument();
  });

  it("[AC-023] shows no delete control on another member's post", async () => {
    renderScreen();
    const item = screen.getByText(OTHERS_TEXT).closest("li");
    expect(item).not.toBeNull();
    expect(
      within(item as HTMLElement).queryByRole("button", { name: /Delete/ }),
    ).not.toBeInTheDocument();
  });
});

describe("Feed post edit", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-020] edits an owned post within the character limit and marks it as edited", async () => {
    vi.mocked(api.PATCH).mockResolvedValueOnce(
      apiOk({
        id: "p-306",
        text: "Two years of notebooks, actually. I recounted.",
        publishedAt: "2026-12-17T16:00:00Z",
        isEdited: true,
      }),
    );

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Edit" }));
    const editBox = screen.getByLabelText("Edit your post");
    await userEvent.clear(editBox);
    await userEvent.type(editBox, "Two years of notebooks, actually. I recounted.");
    await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect(api.PATCH).toHaveBeenCalledWith("/posts/{post_id}", {
      params: { path: { post_id: "p-306" } },
      body: { text: "Two years of notebooks, actually. I recounted." },
    });
    expect(
      await screen.findByText("Two years of notebooks, actually. I recounted."),
    ).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Post updated. It now shows as edited.");
  });

  it("[AC-020] shows an error and keeps editing open when saving the edit fails", async () => {
    vi.mocked(api.PATCH).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Edit" }));
    const editBox = screen.getByLabelText("Edit your post");
    await userEvent.clear(editBox);
    await userEvent.type(editBox, "A replacement thought.");
    await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong updating your post. Try again.",
    );
    expect(editBox).toHaveValue("A replacement thought.");
  });

  it("[AC-021] hides the edit action on posts owned by another member", async () => {
    renderScreen();
    expect(screen.getAllByRole("button", { name: "Edit" })).toHaveLength(1);
  });
});

describe("Feed home feed", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-029] shows the posts from GET /feed/home in the order the feed returns them", async () => {
    mockHomeFeed([
      { id: "h-2", text: "Second most recent thought.", publishedAt: "2026-12-17T15:00:00Z" },
      { id: "h-1", text: "An older thought.", publishedAt: "2026-12-16T10:00:00Z" },
    ]);

    renderScreen();

    const list = await screen.findByTestId("home-feed-list");
    const items = within(list).getAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(items[0]).toHaveTextContent("Second most recent thought.");
    expect(items[1]).toHaveTextContent("An older thought.");
    expect(api.GET).toHaveBeenCalledWith("/feed/home", { params: { query: { page: 1 } } });
  });

  it("[AC-030] shows the empty-state message suggesting to explore or follow people", async () => {
    mockHomeFeed([]);

    renderScreen();

    expect(await screen.findByText("Your home feed is quiet")).toBeInTheDocument();
    expect(
      screen.getByText(
        "You are not following anyone who has posted yet, or they have not posted. Explore recent thoughts from across the service, or follow people from their profile to see their posts here.",
      ),
    ).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Browse explore" }));
    expect(await screen.findByText("Explore is quiet right now")).toBeInTheDocument();
  });

  it("[AC-031] shows a control to load the next page and appends the posts it returns", async () => {
    vi.mocked(api.GET)
      .mockResolvedValueOnce(
        apiOk({
          items: [{ id: "h-1", text: "First page post.", publishedAt: "2026-12-17T15:00:00Z" }],
          nextPage: 2,
        }),
      )
      .mockResolvedValueOnce(
        apiOk({
          items: [{ id: "h-2", text: "Second page post.", publishedAt: "2026-12-16T15:00:00Z" }],
          nextPage: null,
        }),
      );

    renderScreen();

    expect(await screen.findByText("First page post.")).toBeInTheDocument();
    const loadMore = screen.getByRole("button", { name: "Load more" });

    await userEvent.click(loadMore);

    expect(await screen.findByText("Second page post.")).toBeInTheDocument();
    expect(screen.getByText("First page post.")).toBeInTheDocument();
    expect(api.GET).toHaveBeenNthCalledWith(2, "/feed/home", {
      params: { query: { page: 2 } },
    });
    expect(screen.queryByRole("button", { name: "Load more" })).not.toBeInTheDocument();
  });
});

describe("Feed explore timeline", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-032] shows recent public posts in the order GET /feed/explore returns them", async () => {
    mockExploreFeed([
      {
        id: "e-2",
        text: "Second most recent public thought.",
        publishedAt: "2026-12-17T15:00:00Z",
      },
      { id: "e-1", text: "An older public thought.", publishedAt: "2026-12-16T10:00:00Z" },
    ]);

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Explore" }));

    const list = await screen.findByTestId("explore-feed-list");
    const items = within(list).getAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(items[0]).toHaveTextContent("Second most recent public thought.");
    expect(items[1]).toHaveTextContent("An older public thought.");
    expect(api.GET).toHaveBeenCalledWith("/feed/explore", { params: { query: { page: 1 } } });
  });

  it("[AC-033] a signed-out visitor lands on explore and can browse it without signing in", async () => {
    mockExploreFeed([
      { id: "e-1", text: "Public for everyone.", publishedAt: "2026-12-17T15:00:00Z" },
    ]);

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Visitor view" }));

    expect(await screen.findByText("Public for everyone.")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Post thought" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Home" })).not.toBeInTheDocument();
  });

  it("[AC-034] shows a control to load the next page and appends the posts it returns", async () => {
    vi.mocked(api.GET).mockImplementation(async (path: string, options?: unknown) => {
      if (path === "/feed/home") return apiOk({ items: [], nextPage: null });
      const page =
        (options as { params?: { query?: { page?: number } } } | undefined)?.params?.query?.page ??
        1;
      if (page === 1) {
        return apiOk({
          items: [{ id: "e-1", text: "First page post.", publishedAt: "2026-12-17T15:00:00Z" }],
          nextPage: 2,
        });
      }
      return apiOk({
        items: [{ id: "e-2", text: "Second page post.", publishedAt: "2026-12-16T15:00:00Z" }],
        nextPage: null,
      });
    });

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Explore" }));

    expect(await screen.findByText("First page post.")).toBeInTheDocument();
    const loadMore = screen.getByRole("button", { name: "Load more" });

    await userEvent.click(loadMore);

    expect(await screen.findByText("Second page post.")).toBeInTheDocument();
    expect(screen.getByText("First page post.")).toBeInTheDocument();
    expect(api.GET).toHaveBeenCalledWith("/feed/explore", { params: { query: { page: 2 } } });
    expect(screen.queryByRole("button", { name: "Load more" })).not.toBeInTheDocument();
  });
});

describe("Feed like controls", () => {
  beforeEach(() => {
    // A previous describe block's `mockResolvedValue` on api.GET outlives
    // `clearAllMocks`; reset it so the home feed falls back to its seeded posts.
    vi.mocked(api.GET).mockReset();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  const MINE_TEXT =
    "Three years of notebooks in a box under the desk. Keeping two, recycling the rest, and I already feel lighter.";
  const LIKED_EXPLORE_TEXT =
    "Finished the thesis draft at 2am and the only one awake to tell was the cat. She was unmoved.";

  it("[AC-035] increases the like count and marks the post as liked", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk({ likeCount: 22, likedByViewer: true }, 201));

    renderScreen();
    const item = screen.getByText(MINE_TEXT).closest("li") as HTMLElement;
    await userEvent.click(within(item).getByRole("button", { name: /Like/ }));

    expect(api.POST).toHaveBeenCalledWith("/posts/{post_id}/like", {
      params: { path: { post_id: "p-306" } },
    });
    expect(await within(item).findByRole("button", { name: "Liked 22" })).toBeInTheDocument();
  });

  it("[AC-036] decreases the like count and removes the liked marker when removing a like", async () => {
    vi.mocked(api.DELETE).mockResolvedValueOnce(apiOk({ likeCount: 210, likedByViewer: false }));

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Explore" }));
    const item = screen.getByText(LIKED_EXPLORE_TEXT).closest("li") as HTMLElement;
    await userEvent.click(within(item).getByRole("button", { name: "Liked 211" }));

    expect(api.DELETE).toHaveBeenCalledWith("/posts/{post_id}/like", {
      params: { path: { post_id: "e-896" } },
    });
    expect(await within(item).findByRole("button", { name: "Like 210" })).toBeInTheDocument();
  });

  it("[AC-037] only counts the like once when clicked twice before the first request resolves", async () => {
    let resolveLike: (value: unknown) => void = () => {};
    vi.mocked(api.POST).mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          resolveLike = resolve;
        }) as never,
    );

    renderScreen();
    const item = screen.getByText(MINE_TEXT).closest("li") as HTMLElement;
    const likeBtn = within(item).getByRole("button", { name: /Like/ });
    await userEvent.click(likeBtn);
    await userEvent.click(likeBtn);

    resolveLike(apiOk({ likeCount: 22, likedByViewer: true }, 201));

    expect(await within(item).findByRole("button", { name: "Liked 22" })).toBeInTheDocument();
    expect(api.POST).toHaveBeenCalledTimes(1);
  });
});

describe("Feed guest gating", () => {
  beforeEach(() => {
    vi.mocked(api.GET).mockReset();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-025] prompts a signed-out visitor to sign in instead of liking a post", async () => {
    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Visitor view" }));

    const likeBtn = await screen.findByRole("button", { name: /Like/ });
    await userEvent.click(likeBtn);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Sign in to like posts. Reading stays open to everyone.",
    );
    expect(api.POST).not.toHaveBeenCalled();
    expect(api.DELETE).not.toHaveBeenCalled();
  });

  it("[AC-025] sends a signed-out visitor to sign in from the prompt, with reading still available", async () => {
    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Visitor view" }));

    expect(
      await screen.findByText(
        "Finished the thesis draft at 2am and the only one awake to tell was the cat. She was unmoved.",
      ),
    ).toBeInTheDocument();

    const likeBtn = screen.getByRole("button", { name: /Like/ });
    await userEvent.click(likeBtn);

    const prompt = await screen.findByRole("alert");
    await userEvent.click(within(prompt).getByRole("button", { name: "Sign in" }));
    expect(mockNavigate).toHaveBeenCalledWith("sign-in");
  });
});
