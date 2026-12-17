import { NavLink, Navigate, Outlet, Route, Routes } from "react-router-dom";

import SignIn from "@/screens/SignIn";
import Feed from "@/screens/Feed";
import Profile from "@/screens/Profile";
import PostDetail from "@/screens/PostDetail";
import Notifications from "@/screens/Notifications";
import ModerationQueue from "@/screens/ModerationQueue";
import { api } from "@/api/client";
import { clearSessionToken, getSessionToken } from "@/lib/api";
import { useNavigate } from "@/lib/navigate";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    "block rounded-[var(--brand-radius)] px-3 py-2 text-sm font-medium transition-colors",
    isActive ? "bg-[var(--brand-hover)] text-[var(--brand-fg)]" : "text-[var(--brand-fg-muted)]",
  ].join(" ");

// The screens behind sign-in render inside the side menu. Login and the other
// screens shown before sign-in render on their own, with no menu around them.
function Shell() {
  const navigate = useNavigate();

  // AC-006 / NFR-004: without a session token, a member-only page is not reachable;
  // the member is sent back to sign in instead.
  if (!getSessionToken()) {
    return <Navigate to="/sign-in" replace />;
  }

  async function handleSignOut() {
    await api.POST("/auth/logout");
    clearSessionToken();
    navigate("sign-in");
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
          <NavLink to="/profile" className={navLinkClass}>
            {"Profile"}
          </NavLink>
          <NavLink to="/post-detail" className={navLinkClass}>
            {"Post"}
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
          onClick={handleSignOut}
          className="mt-4 block w-full rounded-[var(--brand-radius)] px-3 py-2 text-left text-sm font-medium text-[var(--brand-fg-muted)]"
        >
          {"Sign out"}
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
      <Route element={<Shell />}>
        <Route path="/feed" element={<Feed />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/profile/:username" element={<Profile />} />
        <Route path="/post-detail" element={<PostDetail />} />
        <Route path="/notifications" element={<Notifications />} />
        <Route path="/moderation-queue" element={<ModerationQueue />} />
      </Route>
      <Route path="*" element={<Navigate to="/sign-in" replace />} />
    </Routes>
  );
}
