import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import Screen from "./PostDetail";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn(), PATCH: vi.fn() } }));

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
