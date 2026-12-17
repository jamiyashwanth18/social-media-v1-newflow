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

const EXPLORE_POSTS = [
  {
    id: "e-902",
    display_name: "Hana Kimura",
    username: "hanakimura",
    content:
      "Watched a stranger teach another stranger to parallel park outside the market for ten minutes. Faith restored.",
    age: "6m",
    likes: 102,
    liked: false,
    replies: 14,
    is_edited: false,
    mine: false,
  },
  {
    id: "e-899",
    display_name: "Oliver Brandt",
    username: "obrandt",
    content: "Every recipe that says rest for 20 minutes really means go and do the dishes.",
    age: "22m",
    likes: 58,
    liked: false,
    replies: 6,
    is_edited: false,
    mine: false,
  },
  {
    id: "e-896",
    display_name: "Fatima El Idrissi",
    username: "fatimazel",
    content:
      "Finished the thesis draft at 2am and the only one awake to tell was the cat. She was unmoved.",
    age: "40m",
    likes: 211,
    liked: true,
    replies: 23,
    is_edited: true,
    mine: false,
  },
  {
    id: "e-893",
    display_name: "Jonas Weill",
    username: "jonasweill",
    content: "The city put a bench where the bus shelter used to be. Same wait, worse weather.",
    age: "1h",
    likes: 17,
    liked: false,
    replies: 2,
    is_edited: false,
    mine: false,
  },
  {
    id: "e-888",
    display_name: "Clara Mendes",
    username: "claramendes",
    content:
      "I keep a list of sentences I wish I had written. It is longer than anything I have written.",
    age: "2h",
    likes: 88,
    liked: false,
    replies: 11,
    is_edited: false,
    mine: false,
  },
  {
    id: "e-881",
    display_name: "Samuel Adeyemi",
    username: "sadeyemi",
    content: "Six months of bad sketches before one good one. Nobody posts the six months.",
    age: "3h",
    likes: 140,
    liked: false,
    replies: 19,
    is_edited: false,
    mine: false,
  },
];

const EXPLORE_OLDER = [
  {
    id: "e-874",
    display_name: "Rosa Lindqvist",
    username: "rosalind",
    content:
      "Put the phone in a drawer for a day. Found out I check the weather eleven times out of pure habit.",
    age: "Tue",
    likes: 45,
    liked: false,
    replies: 7,
    is_edited: false,
    mine: false,
  },
  {
    id: "e-870",
    display_name: "Kwame Mensah",
    username: "kwamem",
    content:
      "My grandmother answers every question with a story. It takes longer and it is always the right answer.",
    age: "Tue",
    likes: 167,
    liked: false,
    replies: 21,
    is_edited: false,
    mine: false,
  },
];

export default function Screen() {
  const navigate = useNavigate();
  const [tab, setTab] = React.useState("home");
  const [state, setState] = React.useState("ready");
  const [signedIn, setSignedIn] = React.useState(true);
  const [lists, setLists] = React.useState({ explore: EXPLORE_POSTS });
  const [loadedOlder, setLoadedOlder] = React.useState({ explore: false });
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

  // AC-029, AC-030, AC-031: the signed-in member's home feed, newest first, fetched
  // from GET /feed/home 20 posts at a time.
  const [homeStatus, setHomeStatus] = React.useState("loading");
  const [homeItems, setHomeItems] = React.useState([]);
  const [homePage, setHomePage] = React.useState(1);
  const [homeNextPage, setHomeNextPage] = React.useState(null);
  const [homeLoadingMore, setHomeLoadingMore] = React.useState(false);

  const loadHomeFeed = React.useCallback(async (pageNumber) => {
    if (pageNumber === 1) setHomeStatus("loading");
    else setHomeLoadingMore(true);
    const result = await api.GET("/feed/home", { params: { query: { page: pageNumber } } });
    const data = result && result.data;
    const error = result && result.error;
    if (pageNumber === 1) setHomeStatus(error || !data ? "error" : "ready");
    else setHomeLoadingMore(false);
    if (!error && data) {
      setHomeItems((current) => (pageNumber === 1 ? data.items : current.concat(data.items)));
      setHomeNextPage(data.nextPage);
      setHomePage(pageNumber);
    }
  }, []);

  React.useEffect(() => {
    void loadHomeFeed(1);
  }, [loadHomeFeed]);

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
    setLists((l) => ({ explore: [fresh, ...l.explore] }));
    setDraft("");
    setComposeError("");
    setNotice(
      "Posted " +
        formatPublishedAt(data.publishedAt) +
        ". It is on your profile and in the feeds of everyone who follows you.",
    );
  }

  function toggleLike(p) {
    if (!signedIn) {
      setGate("Sign in to like posts. Reading stays open to everyone.");
      return;
    }
    patch(p.id, (x) => ({ ...x, liked: !x.liked, likes: x.likes + (x.liked ? -1 : 1) }));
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
          homeStatus === "loading" ? (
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
          ) : homeStatus === "error" ? (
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
                Something went wrong loading your home feed. Try again.
              </p>
              <Button
                className="vt-focus mt-5 min-h-11 px-5 text-sm"
                style={{
                  backgroundColor: "transparent",
                  color: brand.primaryColor,
                  border: "1px solid " + HAIR,
                  borderRadius: brand.radius,
                }}
                onClick={() => void loadHomeFeed(1)}
              >
                Try loading again
              </Button>
            </div>
          ) : homeItems.length === 0 ? (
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
                {homeItems.map((p) => (
                  <li key={p.id} className="py-6" style={{ borderTop: "1px solid " + HAIR }}>
                    <article>
                      <p className="whitespace-pre-wrap text-[16px] leading-relaxed">{p.text}</p>
                      <p
                        className="mt-2 text-xs"
                        style={{ ...metaStyle, fontVariantNumeric: "tabular-nums" }}
                      >
                        {formatPublishedAt(p.publishedAt)}
                      </p>
                    </article>
                  </li>
                ))}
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
        ) : state === "loading" ? (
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
        ) : state === "error" ? (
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
              onClick={() => setState("ready")}
            >
              Try loading again
            </Button>
          </div>
        ) : state === "empty" || explorePosts.length === 0 ? (
          <div className="mt-8">
            <Empty
              title="Explore is quiet right now"
              description="There is nothing to show here yet. Check back soon."
            />
          </div>
        ) : (
          <>
            <ul role="list" className="mt-2">
              {explorePosts.map((p) => (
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
                              <AlertCircle
                                size={15}
                                className="mt-0.5 shrink-0"
                                aria-hidden="true"
                              />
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
                        <p className="mt-2 whitespace-pre-wrap text-[16px] leading-relaxed">
                          {p.content}
                        </p>
                      )}

                      {confirmId === p.id ? (
                        <div
                          className="vt-rise mt-4 rounded-[6px] px-4 py-3"
                          style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
                        >
                          <p className="text-sm">
                            Delete this post? It leaves your profile, the home feeds and explore.
                            This cannot be undone.
                          </p>
                          {deleteError ? (
                            <p role="alert" className="mt-2 flex items-start gap-2 text-sm">
                              <AlertCircle
                                size={15}
                                className="mt-0.5 shrink-0"
                                aria-hidden="true"
                              />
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
                            onClick={() => toggleLike(p)}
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
              ))}
            </ul>

            <div className="py-8 text-center" style={{ borderTop: "1px solid " + HAIR }}>
              {loadedOlder.explore ? (
                <p className="text-sm" style={metaStyle}>
                  That is everything from the past week.
                </p>
              ) : (
                <Button
                  className="vt-focus min-h-11 px-6 text-sm"
                  style={{
                    backgroundColor: "transparent",
                    color: brand.primaryColor,
                    border: "1px solid " + HAIR,
                    borderRadius: brand.radius,
                  }}
                  onClick={() => {
                    setLists((l) => ({ ...l, explore: l.explore.concat(EXPLORE_OLDER) }));
                    setLoadedOlder((o) => ({ ...o, explore: true }));
                  }}
                >
                  Load older posts
                </Button>
              )}
            </div>
          </>
        )}

        <div className="mt-6 rounded-[6px] px-4 py-3" style={{ border: "1px solid " + HAIR }}>
          <p className="text-[11px] uppercase" style={{ ...label, color: brand.neutralColor }}>
            Preview a state
          </p>
          <div className="mt-2 flex flex-wrap gap-1">
            {[
              { k: "ready", l: "Explore: live feed", s: true },
              { k: "loading", l: "Explore: loading", s: true },
              { k: "empty", l: "Explore: empty", s: true },
              { k: "error", l: "Explore: timed out", s: true },
              { k: "ready", l: "Visitor view", s: false },
            ].map((o) => (
              <button
                key={o.l}
                type="button"
                className={iconBtn("text-xs")}
                style={{ color: brand.neutralColor }}
                onClick={() => {
                  setState(o.k);
                  setSignedIn(o.s);
                  setTab("explore");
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
