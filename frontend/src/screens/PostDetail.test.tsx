import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import Screen from "./PostDetail";

vi.mock("@/api/client", () => ({
  api: { GET: vi.fn(), POST: vi.fn(), PATCH: vi.fn(), DELETE: vi.fn() },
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

async function viewAsAuthor() {
  await userEvent.selectOptions(screen.getByLabelText("Reading as"), "author");
}

async function viewAsVisitor() {
  await userEvent.selectOptions(screen.getByLabelText("Reading as"), "visitor");
}

describe("PostDetail post edit", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-020] edits the post within the character limit and shows the updated text and edited marker", async () => {
    vi.mocked(api.PATCH).mockResolvedValueOnce(
      apiOk({
        id: "p_4821",
        text: "A rewritten paragraph, finally settled.",
        publishedAt: "2026-12-17T16:00:00Z",
        isEdited: true,
      }),
    );

    renderScreen();
    await viewAsAuthor();
    await userEvent.click(screen.getByRole("button", { name: /Edit post/ }));
    const editBox = screen.getByLabelText("Post text");
    await userEvent.clear(editBox);
    await userEvent.type(editBox, "A rewritten paragraph, finally settled.");
    await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect(api.PATCH).toHaveBeenCalledWith("/posts/{post_id}", {
      params: { path: { post_id: "p_4821" } },
      body: { text: "A rewritten paragraph, finally settled." },
    });
    expect(await screen.findByText("A rewritten paragraph, finally settled.")).toBeInTheDocument();
    expect(screen.getByText("Edited")).toBeInTheDocument();
  });

  it("[AC-020] shows an error and keeps the draft when saving the edit fails", async () => {
    vi.mocked(api.PATCH).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();
    await viewAsAuthor();
    await userEvent.click(screen.getByRole("button", { name: /Edit post/ }));
    const editBox = screen.getByLabelText("Post text");
    await userEvent.clear(editBox);
    await userEvent.type(editBox, "A replacement paragraph.");
    await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong updating your post. Try again.",
    );
    expect(editBox).toHaveValue("A replacement paragraph.");
  });

  it("[AC-021] hides the edit action when viewing a post written by another member", async () => {
    renderScreen();
    expect(screen.queryByRole("button", { name: /Edit post/ })).not.toBeInTheDocument();
  });
});

describe("PostDetail like controls", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-035] increases the like count and marks the post as liked", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk({ likeCount: 143, likedByViewer: true }, 201));

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Like 142" }));

    expect(api.POST).toHaveBeenCalledWith("/posts/{post_id}/like", {
      params: { path: { post_id: "p_4821" } },
    });
    expect(await screen.findByRole("button", { name: "Liked 143" })).toBeInTheDocument();
  });

  it("[AC-036] decreases the like count and removes the liked marker when removing a like", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiOk({ likeCount: 143, likedByViewer: true }, 201));
    vi.mocked(api.DELETE).mockResolvedValueOnce(apiOk({ likeCount: 142, likedByViewer: false }));

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Like 142" }));
    await screen.findByRole("button", { name: "Liked 143" });

    await userEvent.click(screen.getByRole("button", { name: "Liked 143" }));

    expect(api.DELETE).toHaveBeenCalledWith("/posts/{post_id}/like", {
      params: { path: { post_id: "p_4821" } },
    });
    expect(await screen.findByRole("button", { name: "Like 142" })).toBeInTheDocument();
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
    const likeBtn = screen.getByRole("button", { name: "Like 142" });
    await userEvent.click(likeBtn);
    await userEvent.click(likeBtn);

    resolveLike(apiOk({ likeCount: 143, likedByViewer: true }, 201));

    expect(await screen.findByRole("button", { name: "Liked 143" })).toBeInTheDocument();
    expect(api.POST).toHaveBeenCalledTimes(1);
  });
});

describe("PostDetail replies", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-038] posts a reply within the limit and shows it with the replier's username and time", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(
      apiOk(
        {
          id: "r_9999",
          text: "Glad someone else does this too.",
          authorUsername: "rhea.k",
          publishedAt: "2026-12-17T12:06:00Z",
        },
        201,
      ),
    );

    renderScreen();
    const box = screen.getByLabelText("Replying as @rhea.k");
    await userEvent.type(box, "Glad someone else does this too.");
    await userEvent.click(screen.getByRole("button", { name: "Post reply" }));

    expect(api.POST).toHaveBeenCalledWith("/posts/{post_id}/replies", {
      params: { path: { post_id: "p_4821" } },
      body: { text: "Glad someone else does this too." },
    });
    expect(await screen.findByText("Glad someone else does this too.")).toBeInTheDocument();
    expect(screen.getAllByText("@rhea.k").length).toBeGreaterThan(0);
    expect(screen.getByText("Reply posted.")).toBeInTheDocument();
  });

  it("[AC-039] rejects an empty reply and tells the member to write something", async () => {
    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Post reply" }));

    expect(api.POST).not.toHaveBeenCalled();
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Write something first. A reply cannot be empty.",
    );
  });

  it("[AC-039] rejects a reply over the character limit and tells the member to trim it", async () => {
    renderScreen();
    const box = screen.getByLabelText("Replying as @rhea.k");
    await userEvent.type(box, "a".repeat(281));
    await userEvent.click(screen.getByRole("button", { name: "Post reply" }));

    expect(api.POST).not.toHaveBeenCalled();
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Your reply is 1 characters over the 280 limit. Trim it and try again.",
    );
  });

  it("[AC-038] shows an error when the server rejects the reply", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();
    const box = screen.getByLabelText("Replying as @rhea.k");
    await userEvent.type(box, "Something worth saying.");
    await userEvent.click(screen.getByRole("button", { name: "Post reply" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong posting your reply. Try again.",
    );
  });
});

describe("PostDetail report post", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-045] reports the post with an optional reason and shows confirmation it was submitted", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(
      apiOk(
        {
          id: "rep_1",
          postId: "p_4821",
          reason: "Spam or a scam",
          createdAt: "2026-12-17T11:52:00Z",
        },
        201,
      ),
    );

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Report" }));
    await userEvent.selectOptions(screen.getByLabelText("Reason"), "Spam or a scam");
    await userEvent.click(screen.getByRole("button", { name: "Send report" }));

    expect(api.POST).toHaveBeenCalledWith("/posts/{post_id}/report", {
      params: { path: { post_id: "p_4821" } },
      body: { reason: "Spam or a scam" },
    });
    expect(await screen.findByText(/You reported this post/)).toBeInTheDocument();
  });

  it("[AC-046] does not send a second report once this post has already been reported", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(
      apiOk(
        {
          id: "rep_1",
          postId: "p_4821",
          reason: "Spam or a scam",
          createdAt: "2026-12-17T11:52:00Z",
        },
        201,
      ),
    );

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Report" }));
    await userEvent.selectOptions(screen.getByLabelText("Reason"), "Spam or a scam");
    await userEvent.click(screen.getByRole("button", { name: "Send report" }));
    await screen.findByText(/You reported this post/);

    // Closing and reopening the report action shows the same confirmation, with no
    // second call to the API and no second entry.
    await userEvent.click(screen.getByRole("button", { name: "Close" }));
    await userEvent.click(screen.getByRole("button", { name: "Report" }));

    expect(screen.getByText(/One report per person is enough/)).toBeInTheDocument();
    expect(api.POST).toHaveBeenCalledTimes(1);
  });

  it("[AC-045] shows an error when sending the report fails", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: "Report" }));
    await userEvent.click(screen.getByRole("button", { name: "Send report" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong sending your report. Try again.",
    );
  });
});

describe("PostDetail delete reply", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-040] deletes the signed-in member's own reply after confirming, and it no longer appears", async () => {
    vi.mocked(api.DELETE).mockResolvedValueOnce(apiOk(undefined, 204));

    renderScreen();
    expect(
      screen.getByText(
        "Slower is the whole trick. I wrote three sentences this morning and they took as long as a chapter used to.",
      ),
    ).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: /Delete reply/ }));
    expect(
      screen.getByRole("alertdialog", { name: "Confirm deleting your reply" }),
    ).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Yes, delete" }));

    expect(api.DELETE).toHaveBeenCalledWith("/replies/{reply_id}", {
      params: { path: { reply_id: "r_9131" } },
    });
    expect(await screen.findByText("Reply deleted.")).toBeInTheDocument();
    expect(
      screen.queryByText(
        "Slower is the whole trick. I wrote three sentences this morning and they took as long as a chapter used to.",
      ),
    ).not.toBeInTheDocument();
  });

  it("[AC-040] shows an error and keeps the reply when the delete request fails", async () => {
    vi.mocked(api.DELETE).mockResolvedValueOnce(apiError({}, 500));

    renderScreen();
    await userEvent.click(screen.getByRole("button", { name: /Delete reply/ }));
    await userEvent.click(screen.getByRole("button", { name: "Yes, delete" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong deleting your reply. Try again.",
    );
    expect(
      screen.getByText(
        "Slower is the whole trick. I wrote three sentences this morning and they took as long as a chapter used to.",
      ),
    ).toBeInTheDocument();
  });

  it("[AC-041] offers no delete control on another member's reply", async () => {
    renderScreen();
    expect(
      screen.getByText(
        "The second one is always better. You just spent the first one finding out what you meant.",
      ),
    ).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /Delete reply/ })).toHaveLength(1);
  });
});

describe("PostDetail guest gating", () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it("[AC-025] prompts a signed-out visitor to sign in instead of liking the post", async () => {
    renderScreen();
    await viewAsVisitor();

    await userEvent.click(screen.getByRole("button", { name: "Like 142" }));

    expect(
      await screen.findByText(
        "Reading is open to everyone. To like this post you need a Thoughts account.",
      ),
    ).toBeInTheDocument();
    expect(api.POST).not.toHaveBeenCalled();
    expect(api.DELETE).not.toHaveBeenCalled();
  });

  it("[AC-025] prompts a signed-out visitor to sign in instead of replying", async () => {
    renderScreen();
    await viewAsVisitor();

    await userEvent.click(screen.getByRole("button", { name: "Reply" }));

    expect(
      await screen.findByText("Reading is open to everyone. To reply you need a Thoughts account."),
    ).toBeInTheDocument();
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-025] prompts a signed-out visitor to sign in instead of reporting the post", async () => {
    renderScreen();
    await viewAsVisitor();

    await userEvent.click(screen.getByRole("button", { name: "Report" }));

    expect(
      await screen.findByText(
        "Reading is open to everyone. To report a post you need a Thoughts account.",
      ),
    ).toBeInTheDocument();
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-025] offers sign in or registration from the prompt, and reading stays available", async () => {
    renderScreen();
    await viewAsVisitor();

    expect(
      screen.getByText(
        "Spent the whole morning rewriting one paragraph. Deleted it. Wrote the same paragraph again, slower. I think the second one is better, but I cannot prove it and I have stopped trying to.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "The second one is always better. You just spent the first one finding out what you meant.",
      ),
    ).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Like 142" }));
    const promptArea = await screen.findByRole("status");
    expect(
      within(promptArea).getByRole("button", { name: "Create an account" }),
    ).toBeInTheDocument();

    await userEvent.click(within(promptArea).getByRole("button", { name: "Sign in" }));
    expect(mockNavigate).toHaveBeenCalledWith("sign-in");
  });
});
