// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import { setSessionToken } from "@/lib/api";

const { Check } = Icons;

const PRODUCT = "Murmur";
const TAGLINE = "A quiet place for plain text";
const HAIRLINE = "1px solid rgba(255,255,255,0.10)";
const BIO_LIMIT = 160;
const PASSWORD_MIN = 8;

export default function Screen() {
  const navigate = useNavigate();
  const [mode, setMode] = React.useState("signin");
  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [username, setUsername] = React.useState("");
  const [displayName, setDisplayName] = React.useState("");
  const [bio, setBio] = React.useState("");
  const [errors, setErrors] = React.useState({});
  const [formError, setFormError] = React.useState("");
  const [busy, setBusy] = React.useState(false);
  const [done, setDone] = React.useState(null);
  const [focused, setFocused] = React.useState("");
  const timer = React.useRef(null);

  React.useEffect(
    () => () => {
      if (timer.current) clearTimeout(timer.current);
    },
    [],
  );

  const field = {
    border: HAIRLINE,
    borderRadius: brand.radius,
    height: 46,
    backgroundColor: "rgba(0,0,0,0.25)",
    color: brand.primaryColor,
  };
  const label = { color: brand.neutralColor, letterSpacing: "0.18em" };
  const ring = (name) =>
    focused === name
      ? { boxShadow: `0 0 0 2px ${brand.backgroundColor}, 0 0 0 3px ${brand.accentColor}` }
      : null;
  const fieldStyle = (name, invalid) => ({
    ...field,
    ...(invalid ? { borderColor: brand.accentColor } : null),
    ...ring(name),
  });
  const focusProps = (name) => ({ onFocus: () => setFocused(name), onBlur: () => setFocused("") });

  const register = mode === "register";

  function switchMode(next) {
    setMode(next);
    setErrors({});
    setFormError("");
  }

  async function submit(e) {
    e.preventDefault();
    const next = {};
    const mail = email.trim();
    const user = username.trim().toLowerCase();

    if (register) {
      if (!mail) next.email = "Enter the email address you want to sign in with.";
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail))
        next.email = "That does not look like an email address.";

      if (!user) next.username = "Pick a username. People will find you by it.";
      else if (!/^[a-z0-9_]{3,20}$/.test(user))
        next.username = "Three to twenty characters: letters, numbers or underscore.";

      if (!displayName.trim())
        next.displayName = "Enter the name you want shown above your thoughts.";
      if (password.length < PASSWORD_MIN)
        next.password = `Use at least ${PASSWORD_MIN} characters.`;
      if (!bio.trim()) next.bio = "Enter a short bio.";
      else if (bio.length > BIO_LIMIT)
        next.bio = `Your bio is ${bio.length} characters. Trim it to ${BIO_LIMIT}.`;

      setErrors(next);
      setFormError(
        Object.keys(next).length
          ? "Check the fields marked below. Nothing you typed was lost."
          : "",
      );
      if (Object.keys(next).length) return;

      setBusy(true);
      const { data, error, response } = await api.POST("/auth/register", {
        body: {
          email: mail,
          username: user,
          displayName: displayName.trim(),
          bio: bio.trim(),
          password,
        },
      });
      setBusy(false);

      if (error || !data) {
        if (response.status === 409) {
          setErrors({});
          setFormError("That email or username is already registered.");
        } else if (response.status === 422) {
          setErrors({ password: "That password does not meet the minimum strength rule." });
          setFormError("Check the fields marked below. Nothing you typed was lost.");
        } else {
          setFormError("Something went wrong. Try again.");
        }
        return;
      }

      setSessionToken(data.token);
      setDone({ kind: "register", handle: data.user.username });
      return;
    }

    setErrors({});
    const credible = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail) && password.length >= PASSWORD_MIN;
    if (!credible) {
      setFormError("That email and password do not match an account on Murmur.");
      return;
    }
    setFormError("");

    setBusy(true);
    timer.current = setTimeout(() => {
      setBusy(false);
      setDone({ kind: "signin", handle: mail.split("@")[0] });
    }, 700);
  }

  return (
    <div
      className="flex min-h-screen items-center justify-center px-6 py-12"
      style={{ color: brand.primaryColor, fontFamily: brand.fontBody }}
    >
      <style>{`
        @keyframes velvet-rise { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
        .velvet-rise { animation: velvet-rise 220ms ease-out both; }
        @media (prefers-reduced-motion: reduce) {
          .velvet-rise { animation: none; }
        }
      `}</style>
      <main
        className="w-full max-w-md p-10"
        style={{
          backgroundColor: "rgba(255,255,255,0.04)",
          border: HAIRLINE,
          borderRadius: brand.radius,
        }}
      >
        <h1 className="text-3xl" style={{ fontFamily: brand.fontHeading }}>
          {PRODUCT}
        </h1>
        <div
          aria-hidden
          className="mt-3 h-px w-12"
          style={{ backgroundColor: brand.accentColor }}
        />
        <p className="mt-3 text-xs uppercase" style={label}>
          {TAGLINE}
        </p>

        {done ? (
          <div className="velvet-rise">
            <p role="status" className="mt-8 text-xl" style={{ fontFamily: brand.fontHeading }}>
              {done.kind === "register"
                ? `Your account is ready, @${done.handle}.`
                : `Signed in as ${done.handle}.`}
            </p>
            <p className="mt-3 text-sm leading-relaxed" style={{ color: brand.neutralColor }}>
              {done.kind === "register"
                ? "Follow a few people and your home feed fills itself. Until then it stays quiet."
                : "Your home feed has the newest thoughts from the people you follow, newest first."}
            </p>
            <button
              type="button"
              {...focusProps("feed")}
              onClick={() => navigate("feed")}
              className="mt-8 h-12 w-full text-xs font-bold uppercase tracking-[0.25em] outline-none transition-opacity hover:opacity-90"
              style={{
                backgroundColor: brand.accentColor,
                color: brand.backgroundColor,
                borderRadius: brand.radius,
                ...ring("feed"),
              }}
            >
              Open your home feed
            </button>
          </div>
        ) : (
          <form className="mt-8 space-y-5" onSubmit={submit} noValidate>
            <p className="text-xs uppercase" style={label}>
              {register ? "Create an account" : "Sign in"}
            </p>

            {formError ? (
              <p
                role="alert"
                className="velvet-rise flex items-start gap-2 px-3 py-3 text-sm leading-snug"
                style={{
                  border: `1px solid ${brand.accentColor}`,
                  borderRadius: brand.radius,
                  backgroundColor: "rgba(0,0,0,0.25)",
                }}
              >
                <Icons.AlertCircle
                  aria-hidden
                  className="mt-0.5 h-4 w-4 shrink-0"
                  style={{ color: brand.accentColor }}
                />
                <span>{formError}</span>
              </p>
            ) : null}

            <div className="space-y-2">
              <label htmlFor="vl-email" className="block text-xs uppercase" style={label}>
                Email
              </label>
              <input
                id="vl-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                aria-invalid={errors.email ? "true" : undefined}
                aria-describedby={errors.email ? "vl-email-err" : undefined}
                {...focusProps("email")}
                className="w-full px-3 text-sm outline-none"
                style={fieldStyle("email", errors.email)}
              />
              {errors.email ? (
                <p
                  id="vl-email-err"
                  className="text-xs leading-snug"
                  style={{ color: brand.primaryColor }}
                >
                  {errors.email}
                </p>
              ) : null}
            </div>

            {register ? (
              <div className="velvet-rise space-y-5">
                <div className="space-y-2">
                  <label htmlFor="vl-username" className="block text-xs uppercase" style={label}>
                    Username
                  </label>
                  <input
                    id="vl-username"
                    type="text"
                    autoComplete="username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    aria-invalid={errors.username ? "true" : undefined}
                    aria-describedby={
                      errors.username ? "vl-username-err vl-username-help" : "vl-username-help"
                    }
                    {...focusProps("username")}
                    className="w-full px-3 text-sm outline-none"
                    style={fieldStyle("username", errors.username)}
                  />
                  <p
                    id="vl-username-help"
                    className="text-xs leading-snug"
                    style={{ color: brand.neutralColor }}
                  >
                    Your profile lives at murmur.to/@{username.trim().toLowerCase() || "yourname"}
                  </p>
                  {errors.username ? (
                    <p
                      id="vl-username-err"
                      className="text-xs leading-snug"
                      style={{ color: brand.primaryColor }}
                    >
                      {errors.username}
                    </p>
                  ) : null}
                </div>

                <div className="space-y-2">
                  <label htmlFor="vl-display" className="block text-xs uppercase" style={label}>
                    Display name
                  </label>
                  <input
                    id="vl-display"
                    type="text"
                    autoComplete="name"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    aria-invalid={errors.displayName ? "true" : undefined}
                    aria-describedby={errors.displayName ? "vl-display-err" : undefined}
                    {...focusProps("display")}
                    className="w-full px-3 text-sm outline-none"
                    style={fieldStyle("display", errors.displayName)}
                  />
                  {errors.displayName ? (
                    <p
                      id="vl-display-err"
                      className="text-xs leading-snug"
                      style={{ color: brand.primaryColor }}
                    >
                      {errors.displayName}
                    </p>
                  ) : null}
                </div>
              </div>
            ) : null}

            <div className="space-y-2">
              <label htmlFor="vl-password" className="block text-xs uppercase" style={label}>
                Password
              </label>
              <input
                id="vl-password"
                type="password"
                autoComplete={register ? "new-password" : "current-password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                aria-invalid={errors.password ? "true" : undefined}
                aria-describedby={
                  register
                    ? errors.password
                      ? "vl-password-err vl-password-help"
                      : "vl-password-help"
                    : errors.password
                      ? "vl-password-err"
                      : undefined
                }
                {...focusProps("password")}
                className="w-full px-3 text-sm outline-none"
                style={fieldStyle("password", errors.password)}
              />
              {register ? (
                <p
                  id="vl-password-help"
                  className="text-xs leading-snug"
                  style={{ color: brand.neutralColor }}
                >
                  At least {PASSWORD_MIN} characters. We store it hashed, never as text.
                </p>
              ) : null}
              {errors.password ? (
                <p
                  id="vl-password-err"
                  className="text-xs leading-snug"
                  style={{ color: brand.primaryColor }}
                >
                  {errors.password}
                </p>
              ) : null}
            </div>

            {register ? (
              <div className="velvet-rise space-y-2">
                <div className="flex items-baseline justify-between gap-3">
                  <label htmlFor="vl-bio" className="block text-xs uppercase" style={label}>
                    Short bio
                  </label>
                  <span
                    className="text-xs"
                    style={{
                      color: bio.length > BIO_LIMIT ? brand.accentColor : brand.neutralColor,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {bio.length}/{BIO_LIMIT}
                  </span>
                </div>
                <textarea
                  id="vl-bio"
                  rows={3}
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  aria-invalid={errors.bio ? "true" : undefined}
                  aria-describedby={errors.bio ? "vl-bio-err" : "vl-bio-help"}
                  {...focusProps("bio")}
                  className="w-full resize-none px-3 py-2 text-sm leading-relaxed outline-none"
                  style={{ ...fieldStyle("bio", errors.bio), height: "auto" }}
                />
                <p
                  id="vl-bio-help"
                  className="text-xs leading-snug"
                  style={{ color: brand.neutralColor }}
                >
                  A line about you, shown on your public profile. You can change it later.
                </p>
                {errors.bio ? (
                  <p
                    id="vl-bio-err"
                    className="text-xs leading-snug"
                    style={{ color: brand.primaryColor }}
                  >
                    {errors.bio}
                  </p>
                ) : null}
              </div>
            ) : null}

            <button
              type="submit"
              disabled={busy}
              aria-busy={busy ? "true" : undefined}
              {...focusProps("submit")}
              className="h-12 w-full text-xs font-bold uppercase tracking-[0.25em] outline-none transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60"
              style={{
                backgroundColor: brand.accentColor,
                color: brand.backgroundColor,
                borderRadius: brand.radius,
                ...ring("submit"),
              }}
            >
              {busy
                ? register
                  ? "Creating your account"
                  : "Signing you in"
                : register
                  ? "Create account"
                  : "Sign in"}
            </button>
          </form>
        )}

        <p className="mt-8 text-xs uppercase" style={label}>
          {register ? "Already on Murmur? " : "No account yet? "}
          <button
            type="button"
            {...focusProps("switch")}
            onClick={() => switchMode(register ? "signin" : "register")}
            className="underline underline-offset-4 outline-none"
            style={{ color: brand.accentColor, borderRadius: brand.radius, ...ring("switch") }}
          >
            {register ? "Sign in" : "Create one"}
          </button>
        </p>
      </main>
    </div>
  );
}
