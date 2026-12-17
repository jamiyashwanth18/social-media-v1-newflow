import React from "react";
import { useParams } from "react-router-dom";

import { Avatar, Button, Empty } from "@/lib/ui";
import { brand } from "@/lib/brand";
import { api } from "@/api/client";
import type { components } from "@/api/schema";

type ProfileResponse = components["schemas"]["ProfileResponse"];
type PostSummary = components["schemas"]["PostSummary"];

const HAIR = "rgba(255,255,255,0.10)";
const SURFACE = "rgba(255,255,255,0.035)";

function formatPostDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
}

// US-004: a member's public profile, with their posts. Nothing here requires sign-in
// (AC-012): the screen calls only the two public endpoints, with no auth-only data.
export default function Screen() {
  const { username } = useParams<{ username: string }>();

  const [profile, setProfile] = React.useState<ProfileResponse | null>(null);
  const [profileLoading, setProfileLoading] = React.useState(true);
  const [profileError, setProfileError] = React.useState("");

  const [posts, setPosts] = React.useState<PostSummary[]>([]);
  const [page, setPage] = React.useState(1);
  const [hasMore, setHasMore] = React.useState(false);
  const [postsLoading, setPostsLoading] = React.useState(true);
  const [postsLoadingMore, setPostsLoadingMore] = React.useState(false);
  const [postsError, setPostsError] = React.useState("");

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
    if (!username) {
      setProfileLoading(false);
      setPostsLoading(false);
      setProfileError("Open a member's profile from their username.");
      return;
    }
    setPage(1);
    void loadProfile(username);
    void loadPosts(username, 1);
  }, [username, loadProfile, loadPosts]);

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
            <div>
              <h1 className="text-[34px] leading-tight" style={{ fontFamily: brand.fontHeading }}>
                {profile.displayName}
              </h1>
              <p className="mt-1 text-sm" style={{ color: brand.accentColor }}>
                @{profile.username}
              </p>
            </div>
          </header>

          <p className="mt-5 max-w-2xl text-base leading-relaxed">{profile.bio}</p>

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
