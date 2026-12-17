import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import Screen from "./Feed";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));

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
