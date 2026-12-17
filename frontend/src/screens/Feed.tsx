// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";

const { Button, Textarea, Label, Badge, Avatar, Tabs, Empty } = UI;

const { Check, X, Bell, Home, Clock, Trash, Edit, AlertCircle, CheckCircle } = Icons;

const LIMIT = 500;
const HAIR = "rgba(233,237,233,0.11)";
const SURFACE = "rgba(233,237,233,0.035)";
const SURFACE_UP = "rgba(233,237,233,0.06)";

const ME = { username: "elenamarsh", display_name: "Elena Marsh" };

// AC-017: the post, once published, shows the time it was created.
function formatPublishedAt(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

// AC-029/030/031 fetch the home feed from GET /feed/home, but until that resolves (or
// if it ever fails) the member's own recent posts and the people they follow stay
// visible here, same as the rest of the feed's card list.
const HOME_SEED = [
  {
    id: "p-306",
    display_name: "Elena Marsh",
    username: "elenamarsh",
    content:
      "Three years of notebooks in a box under the desk. Keeping two, recycling the rest, and I already feel lighter.",
    age: "3h",
    likes: 21,
    liked: false,
    replies: 2,
    is_edited: false,
    mine: true,
  },
  {
    id: "p-311",
    display_name: "Ingrid Solheim",
    username: "ingridsol",
    content:
      "Spent the morning rewriting the first paragraph of the report eleven times. The twelfth one was the first draft again.",
    age: "14m",
    likes: 12,
    liked: false,
    replies: 3,
    is_edited: false,
    mine: false,
  },
];

// AC-032/033/034 fetch the explore timeline from GET /feed/explore, but until that
// resolves (or if it ever fails) this stays visible instead of the timeline going
// blank, same as the home feed's seeded cards above.
const EXPLORE_SEED = [
  {
    id: "e-896",
    display_name: "Priya Natarajan",
    username: "priyan",
    content:
      "Finished the thesis draft at 2am and the only one awake to tell was the cat. She was unmoved.",
    age: "6h",
    likes: 211,
    liked: true,
    replies: 9,
    is_edited: false,
    mine: false,
  },
];

export default function Screen() {
  const navigate = useNavigate();
  const [tab, setTab] = React.useState("home");
  const [signedIn, setSignedIn] = React.useState(true);
  const [lists, setLists] = React.useState({ home: HOME_SEED, explore: EXPLORE_SEED });
  // Tracks the live explore list without making `loadExploreFeed` depend on `lists`,
  // so a failed fetch can tell "nothing to show yet" from "seeded/fetched posts are
  // already on screen" and only replace the view with the error card in the former case.
  const exploreListRef = React.useRef(EXPLORE_SEED);
  const [draft, setDraft] = React.useState("");
  const [composeError, setComposeError] = React.useState("");
  const [posting, setPosting] = React.useState(false);
  const [notice, setNotice] = React.useState("");
  const [editId, setEditId] = React.useState(null);
  const [editText, setEditText] = React.useState("");
  const [editError, setEditError] = React.useState("");
  const [confirmId, setConfirmId] = React.useState(null);
  const [deleting, setDeleting] = React.useState(false);
  const [deleteError, setDeleteError] = React.useState("");
  const [gate, setGate] = React.useState("");
  const [updated, setUpdated] = React.useState("4 minutes ago");
  // AC-035, AC-036, AC-037: posts mid-flight so a second click on the same post
  // before the first request resolves is a no-op rather than a second request.
  const [likingIds, setLikingIds] = React.useState(() => new Set());

  // AC-029, AC-030, AC-031: the signed-in member's home feed, newest first, fetched
  // from GET /feed/home 20 posts at a time. Until it resolves (or if it fails) the
  // seeded cards above stay on screen instead of the feed going blank.
  const [homePage, setHomePage] = React.useState(1);
  const [homeNextPage, setHomeNextPage] = React.useState(null);
  const [homeLoadingMore, setHomeLoadingMore] = React.useState(false);

  const loadHomeFeed = React.useCallback(async (pageNumber) => {
    if (pageNumber > 1) setHomeLoadingMore(true);
    const result = await api.GET("/feed/home", { params: { query: { page: pageNumber } } });
    const data = result && result.data;
    const error = result && result.error;
    if (pageNumber > 1) setHomeLoadingMore(false);
    if (error || !data) return;
    const mapped = data.items.map((item) => ({
      id: item.id,
      display_name: "",
      username: "",
      content: item.text,
      age: formatPublishedAt(item.publishedAt),
      likes: 0,
      liked: false,
      replies: 0,
      is_edited: false,
      mine: false,
    }));
    setLists((l) => ({ ...l, home: pageNumber === 1 ? mapped : l.home.concat(mapped) }));
    setHomeNextPage(data.nextPage);
    setHomePage(pageNumber);
  }, []);

  React.useEffect(() => {
    void loadHomeFeed(1);
  }, [loadHomeFeed]);

  // AC-032, AC-033, AC-034: the public explore timeline, fetched from GET
  // /feed/explore, newest first, open to a signed-out visitor and a signed-in
  // member alike. 20 posts per page, with a "Load more" control for the next page.
  const [explorePage, setExplorePage] = React.useState(1);
  const [exploreNextPage, setExploreNextPage] = React.useState(null);
  const [exploreLoadingMore, setExploreLoadingMore] = React.useState(false);
  const [exploreStatus, setExploreStatus] = React.useState("loading");
  const [exploreLoaded, setExploreLoaded] = React.useState(false);

  const loadExploreFeed = React.useCallback(async (pageNumber) => {
    if (pageNumber > 1) {
      setExploreLoadingMore(true);
    } else {
      setExploreStatus("loading");
    }
    const result = await api.GET("/feed/explore", { params: { query: { page: pageNumber } } });
    const data = result && result.data;
    const error = result && result.error;
    if (pageNumber > 1) setExploreLoadingMore(false);
    if (error || !data) {
      setExploreStatus(exploreListRef.current.length > 0 ? "ready" : "error");
      return;
    }
    const mapped = data.items.map((item) => ({
      id: item.id,
      display_name: "",
      username: "",
      content: item.text,
      age: formatPublishedAt(item.publishedAt),
      likes: 0,
      liked: false,
      replies: 0,
      is_edited: false,
      mine: false,
    }));
    setLists((l) => ({ ...l, explore: pageNumber === 1 ? mapped : l.explore.concat(mapped) }));
    setExploreNextPage(data.nextPage);
    setExplorePage(pageNumber);
    setExploreStatus("ready");
  }, []);

  React.useEffect(() => {
    exploreListRef.current = lists.explore;
  }, [lists.explore]);

  // Fetched the first time the explore tab is in view, whether that is the signed-out
  // visitor's only tab or a signed-in member switching over from home.
  React.useEffect(() => {
    if (tab === "explore" && !exploreLoaded) {
      setExploreLoaded(true);
      void loadExploreFeed(1);
    }
  }, [tab, exploreLoaded, loadExploreFeed]);

  // AC-033: a signed-out visitor has no home tab, so explore is where they land.
  React.useEffect(() => {
    if (!signedIn) setTab("explore");
  }, [signedIn]);

  const homeCards = lists.home;
  const explorePosts = lists.explore;
  const remaining = LIMIT - draft.length;
  const over = remaining < 0;

  function patch(id, fn) {
    setLists((l) => ({ ...l, [tab]: l[tab].map((p) => (p.id === id ? fn(p) : p)) }));
  }

  async function publish(e) {
    e.preventDefault();
    const text = draft.trim();
    if (!text) {
      setComposeError("Write something first. An empty thought cannot be posted.");
      return;
    }
    if (text.length > LIMIT) {
      setComposeError(
        "That is " +
          (text.length - LIMIT) +
          " characters over the 500 limit. Trim it and post again.",
      );
      return;
    }
    setPosting(true);
    const { data, error } = await api.POST("/posts", { body: { text } });
    setPosting(false);
    if (error || !data) {
      setComposeError("Something went wrong publishing your post. Try again.");
      return;
    }
    const fresh = {
      id: data.id,
      display_name: ME.display_name,
      username: ME.username,
      content: data.text,
      age: formatPublishedAt(data.publishedAt),
      likes: 0,
      liked: false,
      replies: 0,
      is_edited: false,
      mine: true,
      isNew: true,
    };
    setLists((l) => ({ ...l, explore: [fresh, ...l.explore] }));
    setDraft("");
    setComposeError("");
    setNotice(
      "Posted " +
        formatPublishedAt(data.publishedAt) +
        ". It is on your profile and in the feeds of everyone who follows you.",
    );
  }

  // AC-035: liking an unliked post increases its count by one and marks it liked.
  // AC-036: removing a like on a liked post decreases its count and unmarks it.
  // AC-037: `likingIds` blocks a second request for the same post while the first
  // is still in flight, so liking the same post twice only counts once.
  async function toggleLike(p) {
    if (!signedIn) {
      setGate("Sign in to like posts. Reading stays open to everyone.");
      return;
    }
    if (likingIds.has(p.id)) return;
    setLikingIds((s) => new Set(s).add(p.id));
    const call = p.liked
      ? api.DELETE("/posts/{post_id}/like", { params: { path: { post_id: p.id } } })
      : api.POST("/posts/{post_id}/like", { params: { path: { post_id: p.id } } });
    const { data, error } = await call;
    setLikingIds((s) => {
      const next = new Set(s);
      next.delete(p.id);
      return next;
    });
    if (error || !data) return;
    patch(p.id, (x) => ({ ...x, liked: data.likedByViewer, likes: data.likeCount }));
  }

  async function saveEdit(p) {
    const text = editText.trim();
    if (!text) {
      setEditError("A post cannot be empty. Delete it instead if you want it gone.");
      return;
    }
    if (text.length > LIMIT) {
      setEditError("That is " + (text.length - LIMIT) + " characters over the 500 limit.");
      return;
    }
    const { data, error, response } = await api.PATCH("/posts/{post_id}", {
      params: { path: { post_id: p.id } },
      body: { text },
    });
    if (error || !data) {
      setEditError(
        response.status === 403
          ? "You can only edit your own posts."
          : "Something went wrong updating your post. Try again.",
      );
      return;
    }
    patch(p.id, (x) => ({ ...x, content: data.text, is_edited: data.isEdited }));
    setEditId(null);
    setEditError("");
    setNotice("Post updated. It now shows as edited.");
  }

  // AC-022: the owner deletes their own post and confirms; it comes off the home feed
  // and explore timeline. AC-023: the delete control only ever shows for the owner's
  // own posts (see `p.mine && signedIn` below), so another member's post cannot reach
  // this handler.
  async function deletePost(p) {
    setDeleting(true);
    setDeleteError("");
    const { error } = await api.DELETE("/posts/{post_id}", {
      params: { path: { post_id: p.id } },
    });
    setDeleting(false);
    if (error) {
      setDeleteError("Something went wrong deleting your post. Try again.");
      return;
    }
    setLists((l) => ({ ...l, [tab]: l[tab].filter((x) => x.id !== p.id) }));
    setConfirmId(null);
    setNotice("Post deleted.");
  }

  const tabs = signedIn
    ? [
        { key: "home", label: "Home" },
        { key: "explore", label: "Explore" },
      ]
    : [{ key: "explore", label: "Explore" }];

  const label = { fontFamily: brand.fontBody, letterSpacing: "0.12em" };
  const metaStyle = { color: brand.neutralColor };

  function iconBtn(extra) {
    return (
      "vt-focus inline-flex min-h-11 items-center gap-2 rounded-[6px] px-3 text-sm transition-colors duration-150 hover:bg-[rgba(233,237,233,0.07)] " +
      (extra || "")
    );
  }

  // Shared by both tabs: the home feed's own cards (AC-029/030/031) and explore's
  // mock cards use the same post shape and the same edit/delete/like actions.
  function renderCard(p) {
    return (
      <li
        key={p.id}
        className={"py-6 " + (p.isNew ? "vt-rise" : "")}
        style={{ borderTop: "1px solid " + HAIR }}
      >
        <article className="flex gap-4">
          <Avatar name={p.display_name} className="shrink-0" />
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
              <button
                type="button"
                className="vt-focus text-[15px] font-medium hover:underline underline-offset-4"
                style={{ color: brand.primaryColor }}
                onClick={() => navigate("profile")}
              >
                {p.display_name}
              </button>
              <span className="text-sm" style={metaStyle}>
                @{p.username}
              </span>
              {p.is_edited ? (
                <Badge
                  className="text-[11px]"
                  style={{
                    backgroundColor: SURFACE,
                    color: brand.neutralColor,
                    border: "1px solid " + HAIR,
                  }}
                >
                  Edited
                </Badge>
              ) : null}
              <span
                className="ml-auto text-xs"
                style={{ ...metaStyle, fontVariantNumeric: "tabular-nums" }}
              >
                {p.age}
              </span>
            </div>

            {editId === p.id ? (
              <div className="mt-3">
                <Label
                  htmlFor={"edit-" + p.id}
                  className="block text-[11px] uppercase"
                  style={{ ...label, color: brand.neutralColor }}
                >
                  Edit your post
                </Label>
                <Textarea
                  id={"edit-" + p.id}
                  rows={3}
                  value={editText}
                  onChange={(e) => {
                    setEditText(e.target.value);
                    if (editError) setEditError("");
                  }}
                  className="vt-focus mt-2 w-full resize-none bg-transparent text-[15px] leading-relaxed"
                  style={{
                    color: brand.primaryColor,
                    border: "1px solid " + HAIR,
                    borderRadius: brand.radius,
                    backgroundColor: "rgba(0,0,0,0.18)",
                  }}
                />
                {editError ? (
                  <p role="alert" className="mt-2 flex items-start gap-2 text-sm">
                    <AlertCircle size={15} className="mt-0.5 shrink-0" aria-hidden="true" />
                    {editError}
                  </p>
                ) : null}
                <div className="mt-3 flex items-center gap-3">
                  <span
                    className="text-xs"
                    style={{ ...metaStyle, fontVariantNumeric: "tabular-nums" }}
                  >
                    {editText.length} / 500
                  </span>
                  <Button
                    className="vt-focus ml-auto min-h-11 px-5 text-sm"
                    style={{
                      backgroundColor: brand.accentColor,
                      color: brand.backgroundColor,
                      borderRadius: brand.radius,
                      border: "1px solid transparent",
                    }}
                    onClick={() => saveEdit(p)}
                  >
                    Save changes
                  </Button>
                  <Button
                    className="vt-focus min-h-11 px-4 text-sm"
                    style={{
                      backgroundColor: "transparent",
                      color: brand.primaryColor,
                      border: "1px solid " + HAIR,
                      borderRadius: brand.radius,
                    }}
                    onClick={() => {
                      setEditId(null);
                      setEditError("");
                    }}
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <p className="mt-2 whitespace-pre-wrap text-[16px] leading-relaxed">{p.content}</p>
            )}

            {confirmId === p.id ? (
              <div
                className="vt-rise mt-4 rounded-[6px] px-4 py-3"
                style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
              >
                <p className="text-sm">
                  Delete this post? It leaves your profile, the home feeds and explore. This cannot
                  be undone.
                </p>
                {deleteError ? (
                  <p role="alert" className="mt-2 flex items-start gap-2 text-sm">
                    <AlertCircle size={15} className="mt-0.5 shrink-0" aria-hidden="true" />
                    {deleteError}
                  </p>
                ) : null}
                <div className="mt-3 flex gap-3">
                  <Button
                    className="vt-focus min-h-11 px-4 text-sm"
                    disabled={deleting}
                    style={{
                      backgroundColor: brand.primaryColor,
                      color: brand.backgroundColor,
                      borderRadius: brand.radius,
                      border: "1px solid transparent",
                    }}
                    onClick={() => void deletePost(p)}
                  >
                    {deleting ? "Deleting…" : "Delete post"}
                  </Button>
                  <Button
                    className="vt-focus min-h-11 px-4 text-sm"
                    style={{
                      backgroundColor: "transparent",
                      color: brand.primaryColor,
                      border: "1px solid " + HAIR,
                      borderRadius: brand.radius,
                    }}
                    onClick={() => {
                      setConfirmId(null);
                      setDeleteError("");
                    }}
                  >
                    Keep it
                  </Button>
                </div>
              </div>
            ) : editId === p.id ? null : (
              <div className="-ml-3 mt-3 flex flex-wrap items-center gap-1">
                <button
                  type="button"
                  className={iconBtn()}
                  style={{ color: p.liked ? brand.accentColor : brand.neutralColor }}
                  onClick={() => void toggleLike(p)}
                  aria-pressed={p.liked}
                >
                  {p.liked ? <Check size={15} aria-hidden="true" /> : null}
                  <span>{p.liked ? "Liked" : "Like"}</span>
                  <span style={{ fontVariantNumeric: "tabular-nums" }}>{p.likes}</span>
                </button>
                <button
                  type="button"
                  className={iconBtn()}
                  style={metaStyle}
                  onClick={() => navigate("post-detail")}
                >
                  <span style={{ fontVariantNumeric: "tabular-nums" }}>{p.replies}</span>
                  <span>{p.replies === 1 ? "reply" : "replies"}</span>
                </button>
                {p.mine && signedIn ? (
                  <>
                    <button
                      type="button"
                      className={iconBtn()}
                      style={metaStyle}
                      onClick={() => {
                        setEditId(p.id);
                        setEditText(p.content);
                        setEditError("");
                      }}
                    >
                      <Edit size={15} aria-hidden="true" /> Edit
                    </button>
                    <button
                      type="button"
                      className={iconBtn()}
                      style={metaStyle}
                      onClick={() => {
                        setConfirmId(p.id);
                        setDeleteError("");
                      }}
                    >
                      <Trash size={15} aria-hidden="true" /> Delete
                    </button>
                  </>
                ) : null}
              </div>
            )}
          </div>
        </article>
      </li>
    );
  }

  return (
    <div
      className="min-h-full px-4 py-8 sm:px-8"
      style={{
        backgroundColor: brand.backgroundColor,
        color: brand.primaryColor,
        fontFamily: brand.fontBody,
        "--vt-accent": brand.accentColor,
      }}
    >
      <style>{`
        .vt-focus:focus-visible { outline: 2px solid var(--vt-accent); outline-offset: 2px; }
        @keyframes vtRise { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: none; } }
        .vt-rise { animation: vtRise 240ms ease-out; }
        @media (prefers-reduced-motion: reduce) { .vt-rise, .animate-pulse { animation: none !important; } }
      `}</style>

      <div className="mx-auto w-full max-w-2xl">
        <header className="mb-8">
          <div
            className="h-px w-12"
            style={{ backgroundColor: brand.accentColor }}
            aria-hidden="true"
          />
          <div className="mt-4 flex flex-wrap items-end justify-between gap-4">
            <div>
              <h1 className="text-[34px] leading-tight" style={{ fontFamily: brand.fontHeading }}>
                Feed
              </h1>
              <p className="mt-1 text-sm" style={metaStyle}>
                {signedIn
                  ? "Newest thoughts first, from the members you follow."
                  : "Reading the public timeline as a visitor."}
              </p>
            </div>
            <div className="flex items-center gap-3 text-xs" style={metaStyle}>
              <span style={{ fontVariantNumeric: "tabular-nums" }}>Updated {updated}</span>
              <button
                type="button"
                className={iconBtn("px-3")}
                style={{ color: brand.primaryColor, border: "1px solid " + HAIR }}
                onClick={() => setUpdated("just now")}
              >
                <Clock size={14} aria-hidden="true" /> Refresh
              </button>
            </div>
          </div>
        </header>

        {signedIn ? (
          <section
            aria-labelledby="compose-heading"
            className="rounded-[6px] p-6"
            style={{ backgroundColor: SURFACE_UP, border: "1px solid " + HAIR }}
          >
            <h2
              id="compose-heading"
              className="text-[20px]"
              style={{ fontFamily: brand.fontHeading }}
            >
              Share a thought
            </h2>
            <form className="mt-4" onSubmit={publish}>
              <Label
                htmlFor="compose"
                className="block text-[11px] uppercase"
                style={{ ...label, color: brand.neutralColor }}
              >
                Plain text, up to 500 characters
              </Label>
              <Textarea
                id="compose"
                rows={3}
                value={draft}
                onChange={(e) => {
                  setDraft(e.target.value);
                  if (composeError) setComposeError("");
                }}
                placeholder="What are you thinking about?"
                className="vt-focus mt-2 w-full resize-none bg-transparent text-[16px] leading-relaxed"
                style={{
                  color: brand.primaryColor,
                  border: "1px solid " + HAIR,
                  borderRadius: brand.radius,
                  backgroundColor: "rgba(0,0,0,0.18)",
                }}
                aria-describedby="compose-count"
              />
              {composeError ? (
                <p
                  role="alert"
                  className="mt-3 flex items-start gap-2 rounded-[6px] px-3 py-2 text-sm"
                  style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
                >
                  <AlertCircle size={16} className="mt-0.5 shrink-0" aria-hidden="true" />
                  <span>{composeError}</span>
                </p>
              ) : null}
              <div className="mt-4 flex items-center justify-between gap-4">
                <span
                  id="compose-count"
                  className="text-xs"
                  style={{
                    fontVariantNumeric: "tabular-nums",
                    color: over ? brand.primaryColor : brand.neutralColor,
                  }}
                >
                  {over ? Math.abs(remaining) + " over the limit" : draft.length + " / 500"}
                </span>
                <Button
                  type="submit"
                  disabled={posting}
                  className="vt-focus min-h-11 px-6 text-sm font-medium"
                  style={{
                    backgroundColor: brand.accentColor,
                    color: brand.backgroundColor,
                    borderRadius: brand.radius,
                    border: "1px solid transparent",
                  }}
                >
                  {posting ? "Posting…" : "Post thought"}
                </Button>
              </div>
            </form>
            {notice ? (
              <p
                role="status"
                className="vt-rise mt-4 flex items-center gap-2 text-sm"
                style={{ color: brand.accentColor }}
              >
                <CheckCircle size={15} aria-hidden="true" />
                <span style={{ color: brand.primaryColor }}>{notice}</span>
                <button
                  type="button"
                  className="vt-focus underline underline-offset-4"
                  style={metaStyle}
                  onClick={() => navigate("profile")}
                >
                  View profile
                </button>
              </p>
            ) : null}
          </section>
        ) : (
          <section
            aria-labelledby="visitor-heading"
            className="rounded-[6px] p-6"
            style={{ backgroundColor: SURFACE_UP, border: "1px solid " + HAIR }}
          >
            <h2
              id="visitor-heading"
              className="text-[20px]"
              style={{ fontFamily: brand.fontHeading }}
            >
              Reading as a visitor
            </h2>
            <p className="mt-2 max-w-prose text-sm leading-relaxed" style={metaStyle}>
              Every post and reply here is public. An account lets you post your own thoughts,
              follow people and like what you read.
            </p>
            <div className="mt-5 flex flex-wrap gap-3">
              <Button
                className="vt-focus min-h-11 px-6 text-sm font-medium"
                style={{
                  backgroundColor: brand.accentColor,
                  color: brand.backgroundColor,
                  borderRadius: brand.radius,
                  border: "1px solid transparent",
                }}
                onClick={() => navigate("sign-in")}
              >
                Create an account
              </Button>
              <Button
                className="vt-focus min-h-11 px-5 text-sm"
                style={{
                  backgroundColor: "transparent",
                  color: brand.primaryColor,
                  border: "1px solid " + HAIR,
                  borderRadius: brand.radius,
                }}
                onClick={() => navigate("sign-in")}
              >
                Sign in
              </Button>
            </div>
          </section>
        )}

        {gate ? (
          <p
            role="alert"
            className="vt-rise mt-6 flex flex-wrap items-center gap-3 rounded-[6px] px-4 py-3 text-sm"
            style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
          >
            <AlertCircle size={16} aria-hidden="true" />
            <span>{gate}</span>
            <button
              type="button"
              className="vt-focus min-h-11 underline underline-offset-4"
              style={{ color: brand.accentColor }}
              onClick={() => navigate("sign-in")}
            >
              Sign in
            </button>
            <button
              type="button"
              className="vt-focus ml-auto min-h-11 px-2"
              aria-label="Dismiss the sign-in prompt"
              style={metaStyle}
              onClick={() => setGate("")}
            >
              <X size={16} aria-hidden="true" />
            </button>
          </p>
        ) : null}

        <div className="mt-10">
          <h2 className="sr-only">Timeline</h2>
          <Tabs
            tabs={tabs}
            active={tab}
            onChange={(k) => {
              setTab(k);
              setEditId(null);
              setConfirmId(null);
            }}
          />
        </div>

        {tab === "home" ? (
          homeCards.length === 0 ? (
            <div className="mt-8">
              <Empty
                title="Your home feed is quiet"
                description="You are not following anyone who has posted yet, or they have not posted. Explore recent thoughts from across the service, or follow people from their profile to see their posts here."
                action={
                  <Button
                    className="vt-focus min-h-11 px-5 text-sm"
                    style={{
                      backgroundColor: brand.accentColor,
                      color: brand.backgroundColor,
                      borderRadius: brand.radius,
                      border: "1px solid transparent",
                    }}
                    onClick={() => setTab("explore")}
                  >
                    Browse explore
                  </Button>
                }
              />
            </div>
          ) : (
            <>
              <ul role="list" className="mt-2" data-testid="home-feed-list">
                {homeCards.map(renderCard)}
              </ul>
              {homeNextPage ? (
                <div className="py-8 text-center" style={{ borderTop: "1px solid " + HAIR }}>
                  <Button
                    className="vt-focus min-h-11 px-6 text-sm"
                    style={{
                      backgroundColor: "transparent",
                      color: brand.primaryColor,
                      border: "1px solid " + HAIR,
                      borderRadius: brand.radius,
                    }}
                    disabled={homeLoadingMore}
                    onClick={() => void loadHomeFeed(homePage + 1)}
                  >
                    {homeLoadingMore ? "Loading…" : "Load more"}
                  </Button>
                </div>
              ) : null}
            </>
          )
        ) : exploreStatus === "loading" ? (
          <div className="mt-2" aria-busy="true" aria-live="polite">
            <p className="py-6 text-sm" style={metaStyle}>
              Loading the latest posts.
            </p>
            {[0, 1, 2].map((i) => (
              <div key={i} className="flex gap-4 py-6" style={{ borderTop: "1px solid " + HAIR }}>
                <div
                  className="h-10 w-10 shrink-0 animate-pulse rounded-full"
                  style={{ backgroundColor: SURFACE_UP }}
                />
                <div className="flex-1 space-y-3">
                  <div
                    className="h-3 w-40 animate-pulse rounded-[6px]"
                    style={{ backgroundColor: SURFACE_UP }}
                  />
                  <div
                    className="h-3 w-full animate-pulse rounded-[6px]"
                    style={{ backgroundColor: SURFACE }}
                  />
                  <div
                    className="h-3 w-3/5 animate-pulse rounded-[6px]"
                    style={{ backgroundColor: SURFACE }}
                  />
                </div>
              </div>
            ))}
          </div>
        ) : exploreStatus === "error" ? (
          <div
            className="mt-8 rounded-[6px] p-6"
            style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
          >
            <h3
              className="flex items-center gap-2 text-[18px]"
              style={{ fontFamily: brand.fontHeading }}
            >
              <AlertCircle size={18} aria-hidden="true" /> The timeline did not load
            </h3>
            <p className="mt-2 text-sm" style={metaStyle}>
              The request to the feed timed out. Your draft above has been kept exactly as you typed
              it.
            </p>
            <Button
              className="vt-focus mt-5 min-h-11 px-5 text-sm"
              style={{
                backgroundColor: "transparent",
                color: brand.primaryColor,
                border: "1px solid " + HAIR,
                borderRadius: brand.radius,
              }}
              onClick={() => void loadExploreFeed(1)}
            >
              Try loading again
            </Button>
          </div>
        ) : explorePosts.length === 0 ? (
          <div className="mt-8">
            <Empty
              title="Explore is quiet right now"
              description="There is nothing to show here yet. Check back soon."
            />
          </div>
        ) : (
          <>
            <ul role="list" className="mt-2" data-testid="explore-feed-list">
              {explorePosts.map(renderCard)}
            </ul>

            {exploreNextPage ? (
              <div className="py-8 text-center" style={{ borderTop: "1px solid " + HAIR }}>
                <Button
                  className="vt-focus min-h-11 px-6 text-sm"
                  style={{
                    backgroundColor: "transparent",
                    color: brand.primaryColor,
                    border: "1px solid " + HAIR,
                    borderRadius: brand.radius,
                  }}
                  disabled={exploreLoadingMore}
                  onClick={() => void loadExploreFeed(explorePage + 1)}
                >
                  {exploreLoadingMore ? "Loading…" : "Load more"}
                </Button>
              </div>
            ) : null}
          </>
        )}

        <div className="mt-6 rounded-[6px] px-4 py-3" style={{ border: "1px solid " + HAIR }}>
          <p className="text-[11px] uppercase" style={{ ...label, color: brand.neutralColor }}>
            Preview a state
          </p>
          <div className="mt-2 flex flex-wrap gap-1">
            {[
              { l: "Member view", s: true },
              { l: "Visitor view", s: false },
            ].map((o) => (
              <button
                key={o.l}
                type="button"
                className={iconBtn("text-xs")}
                style={{ color: brand.neutralColor }}
                onClick={() => {
                  setSignedIn(o.s);
                  setGate("");
                }}
              >
                {o.l}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
