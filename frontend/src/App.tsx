import { useEffect, useState } from "react";
import { NavLink, Navigate, Outlet, Route, Routes, useNavigate } from "react-router-dom";

import SignIn from "@/screens/SignIn";
import Feed from "@/screens/Feed";
import PostDetail from "@/screens/PostDetail";
import Profile from "@/screens/Profile";
import Notifications from "@/screens/Notifications";
import ModerationQueue from "@/screens/ModerationQueue";
import { api } from "@/api/client";
import { clearSessionToken, getSessionToken } from "@/lib/api";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    "block rounded-[var(--brand-radius)] px-3 py-2 text-sm font-medium transition-colors",
    isActive ? "bg-[var(--brand-hover)] text-[var(--brand-fg)]" : "text-[var(--brand-fg-muted)]",
  ].join(" ");

// AC-006, AC-007, NFR-003, NFR-004: a member-only page is reached only while GET
// /auth/me still accepts the stored token. No token, a revoked session (signed out,
// account deleted or suspended) or one idle past the expiry all come back here as the
// same redirect to sign-in.
function RequireAuth() {
  const [state, setState] = useState<"checking" | "ok" | "expired">(
    getSessionToken() ? "checking" : "expired",
  );

  useEffect(() => {
    if (state !== "checking") return undefined;
    let cancelled = false;
    (async () => {
      const { error } = await api.GET("/auth/me");
      if (cancelled) return;
      if (error) clearSessionToken();
      setState(error ? "expired" : "ok");
    })();
    return () => {
      cancelled = true;
    };
  }, [state]);

  if (state === "checking") return null;
  if (state === "expired") return <Navigate to="/sign-in" replace />;
  return <Outlet />;
}

// The screens behind sign-in render inside the side menu. Login and the other
// screens shown before sign-in render on their own, with no menu around them.
function Shell() {
  const navigate = useNavigate();
  const [signingOut, setSigningOut] = useState(false);

  // AC-006, NFR-004: ends the session on the server (so the token can no longer reach
  // a member-only page) before clearing it locally and returning to sign-in. The local
  // session is cleared either way: a failed revoke call must not strand the member
  // signed in on this device.
  async function onSignOut() {
    setSigningOut(true);
    try {
      await api.POST("/auth/logout");
    } finally {
      clearSessionToken();
      navigate("/sign-in");
    }
  }

  return (
    <div className="flex min-h-screen">
      <aside
        className="w-56 shrink-0 border-r p-4"
        style={{
          backgroundColor: "var(--brand-surface)",
          borderColor: "var(--brand-border)",
        }}
      >
        <p
          className="mb-4 px-3 text-sm font-semibold"
          style={{ fontFamily: "var(--brand-font-heading)" }}
        >
          {"Social media - v1"}
        </p>
        <nav className="flex flex-col gap-1">
          <NavLink to="/feed" className={navLinkClass}>
            {"Feed"}
          </NavLink>
          <NavLink to="/post-detail" className={navLinkClass}>
            {"Post detail"}
          </NavLink>
          <NavLink to="/profile" className={navLinkClass}>
            {"Profile"}
          </NavLink>
          <NavLink to="/notifications" className={navLinkClass}>
            {"Notifications"}
          </NavLink>
          <NavLink to="/moderation-queue" className={navLinkClass}>
            {"Moderation queue"}
          </NavLink>
        </nav>
        <button
          type="button"
          onClick={onSignOut}
          disabled={signingOut}
          className="mt-4 block w-full rounded-[var(--brand-radius)] px-3 py-2 text-left text-sm font-medium text-[var(--brand-fg-muted)] transition-colors hover:bg-[var(--brand-hover)] disabled:opacity-60"
        >
          {signingOut ? "Signing out…" : "Sign out"}
        </button>
      </aside>
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/sign-in" element={<SignIn />} />
      <Route element={<RequireAuth />}>
        <Route element={<Shell />}>
          <Route path="/feed" element={<Feed />} />
          <Route path="/post-detail" element={<PostDetail />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/moderation-queue" element={<ModerationQueue />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/sign-in" replace />} />
    </Routes>
  );
}
