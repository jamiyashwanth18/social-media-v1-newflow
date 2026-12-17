import React from "react";
import { useParams } from "react-router-dom";

import { Avatar, Button, Empty, Input, Label, Textarea } from "@/lib/ui";
import { brand } from "@/lib/brand";
import { api } from "@/api/client";
import { clearSessionToken, getSessionToken } from "@/lib/api";
import { useNavigate } from "@/lib/navigate";
import type { components } from "@/api/schema";

type ProfileResponse = components["schemas"]["ProfileResponse"];
type PostSummary = components["schemas"]["PostSummary"];

const HAIR = "rgba(255,255,255,0.10)";
const SURFACE = "rgba(255,255,255,0.035)";

// AC-017: a published post shows the time it was created, not only its date.
function formatPostDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

// US-004: a member's public profile, with their posts. Nothing here requires sign-in
// (AC-012): the screen calls only the two public endpoints, with no auth-only data.
//
// US-006: when the route carries no :username (the "Profile" link in the side menu),
// this is the signed-in member's own profile settings (AC-015, AC-016): the display
// name and bio become editable, and saving calls PATCH /account/profile.
export default function Screen() {
  const { username: routeUsername } = useParams<{ username: string }>();
  const isOwnProfile = !routeUsername;
  const navigate = useNavigate();

  const [username, setUsername] = React.useState<string | undefined>(routeUsername);

  const [profile, setProfile] = React.useState<ProfileResponse | null>(null);
  const [profileLoading, setProfileLoading] = React.useState(true);
  const [profileError, setProfileError] = React.useState("");

  const [posts, setPosts] = React.useState<PostSummary[]>([]);
  const [page, setPage] = React.useState(1);
  const [hasMore, setHasMore] = React.useState(false);
  const [postsLoading, setPostsLoading] = React.useState(true);
  const [postsLoadingMore, setPostsLoadingMore] = React.useState(false);
  const [postsError, setPostsError] = React.useState("");

  const [editing, setEditing] = React.useState(false);
  const [displayNameInput, setDisplayNameInput] = React.useState("");
  const [bioInput, setBioInput] = React.useState("");
  const [saving, setSaving] = React.useState(false);
  const [saveError, setSaveError] = React.useState("");

  // AC-027: the follow control is hidden on the signed-in member's own profile, so we
  // need to know who is signed in. A signed-out visitor (AC-012) has no session token,
  // so `currentUsername` stays null and the control never shows.
  const [currentUsername, setCurrentUsername] = React.useState<string | null>(null);
  const [following, setFollowing] = React.useState(false);
  const [followPending, setFollowPending] = React.useState(false);
  const [followError, setFollowError] = React.useState("");

  // AC-022 / AC-023: only the signed-in owner's own profile offers a delete control
  // for a post, and only after a confirm step.
  const [confirmDeleteId, setConfirmDeleteId] = React.useState<string | null>(null);
  const [deletingId, setDeletingId] = React.useState<string | null>(null);
  const [deleteError, setDeleteError] = React.useState("");

  // US-003: a signed-in member permanently deletes their own account and data.
  // AC-010: deletion asks for confirmation first; cancelling leaves everything unchanged.
  const [confirmingDelete, setConfirmingDelete] = React.useState(false);
  const [deletingAccount, setDeletingAccount] = React.useState(false);
  const [accountDeleteError, setAccountDeleteError] = React.useState("");

  const loadProfile = React.useCallback(async (name: string) => {
    setProfileLoading(true);
    setProfileError("");
    const { data, error, response } = await api.GET("/users/{username}", {
      params: { path: { username: name } },
    });
    setProfileLoading(false);
    if (error || !data) {
      setProfile(null);
      setProfileError(
        response.status === 404
          ? "No member exists with this username."
          : "Something went wrong. Try again.",
      );
      return;
    }
    setProfile(data);
    setDisplayNameInput(data.displayName);
    setBioInput(data.bio);
  }, []);

  const loadPosts = React.useCallback(async (name: string, pageNumber: number) => {
    if (pageNumber === 1) setPostsLoading(true);
    else setPostsLoadingMore(true);
    setPostsError("");
    const { data, error, response } = await api.GET("/users/{username}/posts", {
      params: { path: { username: name }, query: { page: pageNumber } },
    });
    setPostsLoading(false);
    setPostsLoadingMore(false);
    if (error || !data) {
      if (pageNumber === 1) setPosts([]);
      setPostsError(
        response.status === 404
          ? "No member exists with this username."
          : "Something went wrong. Try again.",
      );
      return;
    }
    setPosts((current) => (pageNumber === 1 ? data.items : [...current, ...data.items]));
    setPage(data.page);
    setHasMore(data.hasMore);
  }, []);

  React.useEffect(() => {
    let cancelled = false;

    async function run() {
      if (routeUsername) {
        setUsername(routeUsername);
        setPage(1);
        setFollowing(false);
        setFollowError("");
        void loadProfile(routeUsername);
        void loadPosts(routeUsername, 1);

        if (!getSessionToken()) {
          setCurrentUsername(null);
          return;
        }
        const { data: me } = await api.GET("/auth/me");
        if (!cancelled) setCurrentUsername(me?.username ?? null);
        return;
      }

      setProfileLoading(true);
      setPostsLoading(true);
      const { data, error } = await api.GET("/auth/me");
      if (cancelled) return;
      if (error || !data || !data.username) {
        setProfileLoading(false);
        setPostsLoading(false);
        setProfileError("Something went wrong. Try again.");
        return;
      }
      setUsername(data.username);
      setCurrentUsername(data.username);
      setPage(1);
      void loadProfile(data.username);
      void loadPosts(data.username, 1);
    }

    void run();
    return () => {
      cancelled = true;
    };
  }, [routeUsername, loadProfile, loadPosts]);

  function startEditing() {
    if (!profile) return;
    setDisplayNameInput(profile.displayName);
    setBioInput(profile.bio);
    setSaveError("");
    setEditing(true);
  }

  function cancelEditing() {
    if (profile) {
      setDisplayNameInput(profile.displayName);
      setBioInput(profile.bio);
    }
    setSaveError("");
    setEditing(false);
  }

  async function handleSave(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setSaveError("");
    const { data, error, response } = await api.PATCH("/account/profile", {
      body: { displayName: displayNameInput, bio: bioInput },
    });
    setSaving(false);
    if (error || !data) {
      setSaveError(
        response.status === 422 ? "That bio is too long." : "Something went wrong. Try again.",
      );
      return;
    }
    setProfile(data);
    setDisplayNameInput(data.displayName);
    setBioInput(data.bio);
    setEditing(false);
  }

  const handleFollow = React.useCallback(async () => {
    if (!profile) return;
    setFollowPending(true);
    setFollowError("");
    const { data, error } = await api.POST("/users/{id}/follow", {
      params: { path: { id: profile.username } },
    });
    setFollowPending(false);
    if (error || !data) {
      setFollowError("Something went wrong. Try again.");
      return;
    }
    setFollowing(true);
    setProfile((current) =>
      current ? { ...current, followersCount: current.followersCount + 1 } : current,
    );
  }, [profile]);

  // AC-028: unfollow a member currently followed. Their follower count decreases by
  // one and the control goes back to showing "Follow".
  const handleUnfollow = React.useCallback(async () => {
    if (!profile) return;
    setFollowPending(true);
    setFollowError("");
    const { error } = await api.DELETE("/users/{id}/follow", {
      params: { path: { id: profile.username } },
    });
    setFollowPending(false);
    if (error) {
      setFollowError("Something went wrong. Try again.");
      return;
    }
    setFollowing(false);
    setProfile((current) =>
      current ? { ...current, followersCount: current.followersCount - 1 } : current,
    );
  }, [profile]);

  // AC-022: the owner deletes their own post and confirms, removing it from the
  // displayed list. AC-023: this is only ever reachable from the owner's own
  // profile (see `isOwnProfile` below), so another member's post cannot be deleted
  // from here.
  async function handleDeletePost(postId: string) {
    setDeletingId(postId);
    setDeleteError("");
    const { error } = await api.DELETE("/posts/{post_id}", {
      params: { path: { post_id: postId } },
    });
    setDeletingId(null);
    if (error) {
      setDeleteError("Something went wrong deleting your post. Try again.");
      return;
    }
    setPosts((current) => current.filter((post) => post.id !== postId));
    setConfirmDeleteId(null);
  }

  // AC-008: confirming deletion calls the endpoint, ends the member's session and sends
  // them back to sign in. AC-010: cancelling only closes the confirmation step.
  async function handleConfirmDeleteAccount() {
    setDeletingAccount(true);
    setAccountDeleteError("");
    const { error } = await api.DELETE("/account", { body: { confirm: true } });
    setDeletingAccount(false);
    if (error) {
      setAccountDeleteError("Something went wrong. Try again.");
      return;
    }
    clearSessionToken();
    navigate("sign-in");
  }

  function handleCancelDeleteAccount() {
    setConfirmingDelete(false);
    setAccountDeleteError("");
  }

  const panel = {
    backgroundColor: SURFACE,
    border: "1px solid " + HAIR,
    borderRadius: brand.radius,
  };

  return (
    <div className="p-6 lg:p-8" style={{ fontFamily: brand.fontBody, color: brand.primaryColor }}>
      {profileLoading ? (
        <p role="status" aria-busy="true">
          Loading profile…
        </p>
      ) : profileError ? (
        <div className="mx-auto max-w-xl p-8" style={panel}>
          <p role="alert" className="text-base leading-relaxed">
            {profileError}
          </p>
          {username ? (
            <Button className="mt-4" onClick={() => void loadProfile(username)}>
              Try again
            </Button>
          ) : null}
        </div>
      ) : profile ? (
        <div className="mx-auto max-w-2xl">
          <header className="flex items-start gap-4">
            <Avatar name={profile.displayName} className="h-14 w-14" />
            <div className="flex-1">
              <h1 className="text-[34px] leading-tight" style={{ fontFamily: brand.fontHeading }}>
                {profile.displayName}
              </h1>
              <p className="mt-1 text-sm" style={{ color: brand.accentColor }}>
                @{profile.username}
              </p>
              <p data-testid="followers-count" className="mt-1 text-sm">
                {profile.followersCount} followers
              </p>
              <p data-testid="following-count" className="mt-1 text-sm">
                {profile.followingCount} following
              </p>
            </div>
            {isOwnProfile && !editing ? (
              <Button variant="secondary" data-testid="edit-profile-btn" onClick={startEditing}>
                Edit profile
              </Button>
            ) : null}
            {!isOwnProfile && currentUsername && currentUsername !== profile.username ? (
              <Button
                data-testid="follow-btn"
                className="ml-auto"
                disabled={followPending}
                onClick={() => void (following ? handleUnfollow() : handleFollow())}
              >
                {following ? "Following" : "Follow"}
              </Button>
            ) : null}
          </header>

          {followError ? (
            <p role="alert" className="mt-2 text-sm">
              {followError}
            </p>
          ) : null}

          {isOwnProfile && !editing ? (
            <div className="mt-3">
              {!confirmingDelete ? (
                <Button
                  variant="secondary"
                  data-testid="delete-account-btn"
                  onClick={() => setConfirmingDelete(true)}
                >
                  Delete account
                </Button>
              ) : (
                <div className="p-6" style={panel}>
                  <p className="text-base leading-relaxed">
                    This permanently deletes your account, profile, posts, replies, likes and follow
                    relationships, and ends your sessions. This cannot be undone.
                  </p>
                  {accountDeleteError ? (
                    <p role="alert" data-testid="delete-account-error" className="mt-3 text-sm">
                      {accountDeleteError}
                    </p>
                  ) : null}
                  <div className="mt-4 flex gap-2">
                    <Button
                      data-testid="confirm-delete-btn"
                      disabled={deletingAccount}
                      onClick={() => void handleConfirmDeleteAccount()}
                    >
                      {deletingAccount ? "Deleting…" : "Delete my account"}
                    </Button>
                    <Button
                      variant="secondary"
                      data-testid="cancel-delete-btn"
                      disabled={deletingAccount}
                      onClick={handleCancelDeleteAccount}
                    >
                      Cancel
                    </Button>
                  </div>
                </div>
              )}
            </div>
          ) : null}

          {isOwnProfile && editing ? (
            <form
              className="mt-5 max-w-2xl"
              style={panel}
              onSubmit={(event) => void handleSave(event)}
            >
              <div className="p-6">
                <div>
                  <Label htmlFor="display-name-input">Display name</Label>
                  <Input
                    id="display-name-input"
                    data-testid="display-name-input"
                    value={displayNameInput}
                    onChange={(event) => setDisplayNameInput(event.target.value)}
                    className="mt-1"
                  />
                </div>
                <div className="mt-4">
                  <Label htmlFor="bio-input">Bio</Label>
                  <Textarea
                    id="bio-input"
                    data-testid="bio-input"
                    value={bioInput}
                    onChange={(event) => setBioInput(event.target.value)}
                    className="mt-1"
                  />
                </div>
                {saveError ? (
                  <p role="alert" data-testid="profile-save-error" className="mt-3 text-sm">
                    {saveError}
                  </p>
                ) : null}
                <div className="mt-4 flex gap-2">
                  <Button type="submit" data-testid="save-profile-btn" disabled={saving}>
                    {saving ? "Saving…" : "Save"}
                  </Button>
                  <Button
                    type="button"
                    variant="secondary"
                    onClick={cancelEditing}
                    disabled={saving}
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            </form>
          ) : (
            <p className="mt-5 max-w-2xl text-base leading-relaxed">{profile.bio}</p>
          )}

          <section className="mt-8" aria-labelledby="posts-h">
            <h2 id="posts-h" className="text-xl" style={{ fontFamily: brand.fontHeading }}>
              Posts
            </h2>

            {postsLoading ? (
              <p role="status" aria-busy="true" className="mt-4">
                Loading posts…
              </p>
            ) : postsError ? (
              <div className="mt-4 p-6" style={panel}>
                <p role="alert" className="text-sm leading-relaxed">
                  {postsError}
                </p>
                <Button className="mt-4" onClick={() => void loadPosts(username as string, 1)}>
                  Try again
                </Button>
              </div>
            ) : posts.length === 0 ? (
              <div className="mt-4">
                <Empty
                  title={profile.displayName + " has not posted yet"}
                  description="When they share a thought it will show up here."
                />
              </div>
            ) : (
              <>
                <ul className="mt-2">
                  {posts.map((post) => (
                    <li key={post.id} className="border-t py-6" style={{ borderColor: HAIR }}>
                      <p className="text-[15px] leading-relaxed">{post.text}</p>
                      <p className="mt-3 text-xs" style={{ color: brand.neutralColor }}>
                        {formatPostDate(post.publishedAt)}
                      </p>
                      {isOwnProfile ? (
                        confirmDeleteId === post.id ? (
                          <div
                            className="mt-3"
                            role="alertdialog"
                            aria-label="Confirm deleting this post"
                          >
                            <p className="text-sm">Delete this post?</p>
                            {deleteError ? (
                              <p role="alert" className="mt-2 text-sm">
                                {deleteError}
                              </p>
                            ) : null}
                            <div className="mt-2 flex gap-2">
                              <Button
                                type="button"
                                data-testid={`confirm-delete-post-${post.id}`}
                                disabled={deletingId === post.id}
                                onClick={() => void handleDeletePost(post.id)}
                              >
                                {deletingId === post.id ? "Deleting…" : "Yes, delete it"}
                              </Button>
                              <Button
                                type="button"
                                variant="secondary"
                                onClick={() => {
                                  setConfirmDeleteId(null);
                                  setDeleteError("");
                                }}
                              >
                                Keep it
                              </Button>
                            </div>
                          </div>
                        ) : (
                          <Button
                            type="button"
                            variant="secondary"
                            className="mt-3"
                            data-testid={`delete-post-${post.id}`}
                            onClick={() => {
                              setConfirmDeleteId(post.id);
                              setDeleteError("");
                            }}
                          >
                            Delete post
                          </Button>
                        )
                      ) : null}
                    </li>
                  ))}
                </ul>
                {hasMore ? (
                  <Button
                    variant="secondary"
                    className="mt-4"
                    disabled={postsLoadingMore}
                    onClick={() => void loadPosts(username as string, page + 1)}
                  >
                    {postsLoadingMore ? "Loading…" : "Load more"}
                  </Button>
                ) : null}
              </>
            )}
          </section>
        </div>
      ) : null}
    </div>
  );
}
