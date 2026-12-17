import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";
import { clearSessionToken, getSessionToken } from "@/lib/api";
import Screen from "./SignIn";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));

function renderScreen() {
  return render(
    <MemoryRouter>
      <Screen />
    </MemoryRouter>,
  );
}

async function openRegisterForm() {
  await userEvent.click(screen.getByRole("button", { name: "Create one" }));
}

async function fillValidRegisterForm() {
  await userEvent.type(screen.getByLabelText("Email"), "new.member@example.com");
  await userEvent.type(screen.getByLabelText("Username"), "newmember");
  await userEvent.type(screen.getByLabelText("Display name"), "New Member");
  await userEvent.type(screen.getByLabelText("Short bio"), "Just here to read.");
  await userEvent.type(screen.getByLabelText("Password"), "a-strong-password");
}

describe("SignIn registration form", () => {
  beforeEach(() => {
    clearSessionToken();
  });

  afterEach(() => {
    vi.clearAllMocks();
    clearSessionToken();
  });

  it("[AC-001] creates the account, signs the member in and stores the session token", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(
      apiOk(
        {
          user: {
            id: "member-1",
            email: "new.member@example.com",
            username: "newmember",
            displayName: "New Member",
            bio: "Just here to read.",
          },
          token: crypto.randomUUID(),
        },
        201,
      ),
    );

    renderScreen();
    await openRegisterForm();
    await fillValidRegisterForm();
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Your account is ready, @newmember.",
    );
    expect(api.POST).toHaveBeenCalledWith("/auth/register", {
      body: {
        email: "new.member@example.com",
        username: "newmember",
        displayName: "New Member",
        bio: "Just here to read.",
        password: "a-strong-password",
      },
    });
    expect(getSessionToken()).not.toBeNull();
  });

  it("[AC-002] shows a message that the email or username is already in use", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiError({}, 409));

    renderScreen();
    await openRegisterForm();
    await fillValidRegisterForm();
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "That email or username is already registered.",
    );
    expect(getSessionToken()).toBeNull();
  });

  it("[AC-003] shows which field needs correcting when a required field is blank", async () => {
    renderScreen();
    await openRegisterForm();
    await userEvent.type(screen.getByLabelText("Email"), "new.member@example.com");
    await userEvent.type(screen.getByLabelText("Username"), "newmember");
    await userEvent.type(screen.getByLabelText("Password"), "a-strong-password");
    // Display name left blank.
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(
      await screen.findByText("Enter the name you want shown above your thoughts."),
    ).toBeInTheDocument();
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-003] shows the password-strength message when the server rejects the password", async () => {
    vi.mocked(api.POST).mockResolvedValueOnce(apiError({}, 422));

    renderScreen();
    await openRegisterForm();
    await fillValidRegisterForm();
    await userEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(
      await screen.findByText("That password does not meet the minimum strength rule."),
    ).toBeInTheDocument();
    expect(getSessionToken()).toBeNull();
  });
});
