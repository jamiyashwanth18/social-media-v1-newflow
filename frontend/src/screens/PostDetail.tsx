// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.

import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { DataForm } from "@/blocks";
import { api } from "@/api/client";

const { Button, Textarea, Label, Select, Badge, Avatar, Empty } = UI;

const { Clock, Trash, Edit, ArrowLeft, AlertCircle, CheckCircle } = Icons;

// AC-038: a reply, once posted, shows the time it was created.
function formatPublishedAt(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

// Post detail: read a thought, like it, reply, delete your own reply, report it,
// and edit or delete the post when you wrote it.
const POST = {
  id: "p_4821",
  author: { name: "Mira Venkatesan", username: "miraven" },
  content:
    "Spent the whole morning rewriting one paragraph. Deleted it. Wrote the same paragraph again, slower. I think the second one is better, but I cannot prove it and I have stopped trying to.",
  created_at: "17 December 2026 at 08:42",
  likes: 142,
};

const INITIAL_REPLIES = [
  {
    id: "r_9120",
    name: "Dev Ananthan",
    username: "devan",
    time: "08:58",
    content:
      "The second one is always better. You just spent the first one finding out what you meant.",
  },
  {
    id: "r_9124",
    name: "Leena Fortes",
    username: "leenaf",
    time: "09:11",
    content:
      "I keep a file called discarded.txt for exactly this. Nothing in it has ever been reused. It still helps.",
  },
  {
    id: "r_9131",
    name: "Rhea Kulkarni",
    username: "rhea.k",
    time: "09:26",
    content:
      "Slower is the whole trick. I wrote three sentences this morning and they took as long as a chapter used to.",
  },
  {
    id: "r_9138",
    name: "Soren Halle",
    username: "sorenh",
    time: "10:02",
    content:
      "Proof is overrated. Stopping the attempt to prove it is usually the tell that a thing is finished.",
  },
  {
    id: "r_9142",
    name: "Mira Venkatesan",
    username: "miraven",
    time: "10:19",
    content: "Taking all of this as permission to leave the paragraph alone and go outside.",
  },
  {
    id: "r_9150",
    name: "Nadia Brahimi",
    username: "nadiab",
    time: "11:47",
    content:
      "Reading this at a bus stop in Lyon and now I am rewriting an email I already sent. Thank you for that.",
  },
];

const VIEWERS = [
  { value: "member", label: "Rhea Kulkarni, signed in" },
  { value: "author", label: "Mira Venkatesan, wrote this post" },
  { value: "visitor", label: "Signed out visitor" },
];

const ACCOUNTS = {
  member: { name: "Rhea Kulkarni", username: "rhea.k" },
  author: { name: "Mira Venkatesan", username: "miraven" },
  visitor: null,
};

const REPORT_REASONS = [
  "Spam or a scam",
  "Harassment of a member",
  "Hate speech",
  "Sexual content",
  "Something else",
];

const LIMIT = 500;
// AC-038, AC-039: replies share the ~280-character limit the backend enforces
// (`ReplyCreateRequest`, app/schemas.py), separate from the post's 500-character limit.
const REPLY_LIMIT = 280;
const HAIR = "rgba(255,255,255,0.10)";
const SURFACE = {
  backgroundColor: "rgba(255,255,255,0.035)",
  border: "1px solid " + HAIR,
  borderRadius: brand.radius,
};
const FIELD = {
  backgroundColor: "rgba(0,0,0,0.24)",
  border: "1px solid rgba(255,255,255,0.14)",
  color: brand.primaryColor,
  borderRadius: brand.radius,
};

export default function Screen() {
  const navigate = useNavigate();
  const [viewer, setViewer] = React.useState("member");
  const [state, setState] = React.useState("ready");
  const [stale, setStale] = React.useState(false);

  const [content, setContent] = React.useState(POST.content);
  const [edited, setEdited] = React.useState(false);
  const [editing, setEditing] = React.useState(false);
  const [editDraft, setEditDraft] = React.useState(POST.content);
  const [editError, setEditError] = React.useState("");
  const [confirmPost, setConfirmPost] = React.useState(false);
  const [removed, setRemoved] = React.useState(false);
  const [deleting, setDeleting] = React.useState(false);
  const [deleteError, setDeleteError] = React.useState("");

  const [liked, setLiked] = React.useState(false);
  const [likes, setLikes] = React.useState(POST.likes);
  // AC-037: blocks a second like/unlike request while the first is still in flight.
  const [liking, setLiking] = React.useState(false);

  const [replies, setReplies] = React.useState(INITIAL_REPLIES);
  const [draft, setDraft] = React.useState("");
  const [replyError, setReplyError] = React.useState("");
  const [posting, setPosting] = React.useState(false);
  const [status, setStatus] = React.useState("");
  const [confirmReply, setConfirmReply] = React.useState(null);
  const [deletingReply, setDeletingReply] = React.useState(false);
  const [replyDeleteError, setReplyDeleteError] = React.useState("");

  const [reportOpen, setReportOpen] = React.useState(false);
  const [reported, setReported] = React.useState(false);
  const [reportError, setReportError] = React.useState("");
  const [gate, setGate] = React.useState("");

  // AC-045: record the report, with its optional reason, and confirm it was submitted.
  // AC-046: a report already on file for this post is not duplicated in the queue; the
  // server returns the same report, and `reported` keeps this member from resending it.
  async function submitReport(values) {
    const reason = [values.reason, values.detail].filter(Boolean).join(": ") || null;
    const { data, error } = await api.POST("/posts/{post_id}/report", {
      params: { path: { post_id: POST.id } },
      body: { reason },
    });
    if (error || !data) {
      setReportError("Something went wrong sending your report. Try again.");
      return;
    }
    setReportError("");
    setReported(true);
    setStatus("Report sent to the moderation queue.");
  }

  const boxRef = React.useRef(null);
  const me = ACCOUNTS[viewer];
  const isAuthor = viewer === "author";
  const left = REPLY_LIMIT - draft.length;

  const quiet = { color: brand.neutralColor };
  const label = "text-[11px] uppercase tracking-[0.14em]";

  function needAccount(what) {
    setGate("Reading is open to everyone. To " + what + " you need a Thoughts account.");
  }

  // AC-035: liking marks the post as liked and increases its count by one.
  // AC-036: removing a like unmarks it and decreases its count by one.
  // AC-037: `liking` blocks a second request while the first is still in flight,
  // so liking the same post twice only counts once.
  async function toggleLike() {
    if (!me) return needAccount("like this post");
    if (liking) return;
    setLiking(true);
    const call = liked
      ? api.DELETE("/posts/{post_id}/like", { params: { path: { post_id: POST.id } } })
      : api.POST("/posts/{post_id}/like", { params: { path: { post_id: POST.id } } });
    const { data, error } = await call;
    setLiking(false);
    if (error || !data) return;
    setLiked(data.likedByViewer);
    setLikes(data.likeCount);
  }

  // AC-038: submit a plain-text reply within the limit and show it under the post with
  // the replier's username and the time it was created. AC-039: an empty reply or one
  // over the character limit is rejected, with a message telling the member what to
  // correct, before anything is sent.
  async function submitReply(e) {
    e.preventDefault();
    if (!me) return needAccount("reply");
    if (!draft.trim()) {
      setReplyError("Write something first. A reply cannot be empty.");
      return;
    }
    if (draft.length > REPLY_LIMIT) {
      setReplyError(
        "Your reply is " +
          (draft.length - REPLY_LIMIT) +
          " characters over the " +
          REPLY_LIMIT +
          " limit. Trim it and try again.",
      );
      return;
    }
    setPosting(true);
    const { data, error, response } = await api.POST("/posts/{post_id}/replies", {
      params: { path: { post_id: POST.id } },
      body: { text: draft.trim() },
    });
    setPosting(false);
    if (error || !data) {
      setReplyError(
        response.status === 422
          ? "A reply cannot be empty or over the " + REPLY_LIMIT + " character limit."
          : "Something went wrong posting your reply. Try again.",
      );
      return;
    }
    setReplies(
      replies.concat([
        {
          id: data.id,
          name: me.name,
          username: data.authorUsername,
          time: formatPublishedAt(data.publishedAt),
          content: data.text,
          fresh: true,
        },
      ]),
    );
    setDraft("");
    setReplyError("");
    setStatus("Reply posted.");
  }

  async function saveEdit(e) {
    e.preventDefault();
    const text = editDraft.trim();
    if (!text) {
      setEditError("A post needs some text. Write something or delete the post instead.");
      return;
    }
    if (editDraft.length > LIMIT) {
      setEditError("That is " + (editDraft.length - LIMIT) + " characters over the 500 limit.");
      return;
    }
    const { data, error, response } = await api.PATCH("/posts/{post_id}", {
      params: { path: { post_id: POST.id } },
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
    setContent(data.text);
    setEdited(data.isEdited);
    setEditing(false);
    setEditError("");
    setStatus("Post updated.");
  }

  // AC-022: the owner deletes their own post and confirms, removing it from their
  // profile, feeds and explore. AC-023: delete is only ever offered here when
  // `isAuthor` is true, so another member's post never reaches this handler.
  async function deletePost() {
    setDeleting(true);
    setDeleteError("");
    const { error } = await api.DELETE("/posts/{post_id}", {
      params: { path: { post_id: POST.id } },
    });
    setDeleting(false);
    if (error) {
      setDeleteError("Something went wrong deleting your post. Try again.");
      return;
    }
    setRemoved(true);
    setConfirmPost(false);
  }

  // AC-040: the owner deletes their own reply and confirms, so it no longer appears
  // under the post. AC-041 / NFR-006: delete is only ever offered here when the reply
  // belongs to the signed-in viewer, so another member's reply never reaches this
  // handler.
  async function deleteReply(replyId) {
    setDeletingReply(true);
    setReplyDeleteError("");
    const { error } = await api.DELETE("/replies/{reply_id}", {
      params: { path: { reply_id: replyId } },
    });
    setDeletingReply(false);
    if (error) {
      setReplyDeleteError("Something went wrong deleting your reply. Try again.");
      return;
    }
    setReplies(replies.filter((x) => x.id !== replyId));
    setConfirmReply(null);
    setStatus("Reply deleted.");
  }

  const headerBar = (
    <header className="flex flex-wrap items-end justify-between gap-6">
      <div>
        <Button
          variant="ghost"
          size="sm"
          className="mb-3 -ml-2"
          style={{ color: brand.neutralColor }}
          onClick={() => navigate("feed")}
        >
          <ArrowLeft size={14} aria-hidden="true" /> Back to feed
        </Button>
        <h1
          className="text-[34px] leading-none"
          style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
        >
          Post
        </h1>
        <p className="mt-2 text-sm" style={quiet}>
          Shared by {POST.author.name}, {POST.created_at}
        </p>
      </div>
      <div className="min-w-[232px]">
        <Label htmlFor="viewer" className={label + " block mb-2"} style={quiet}>
          Reading as
        </Label>
        <Select
          id="viewer"
          value={viewer}
          style={FIELD}
          className="w-full px-3 py-2 text-sm"
          onChange={(e) => {
            setViewer(e.target.value);
            setGate("");
            setEditing(false);
            setConfirmPost(false);
            setConfirmReply(null);
            setReportOpen(false);
          }}
          options={VIEWERS}
        />
      </div>
    </header>
  );

  if (state === "loading") {
    return (
      <div
        className="vlv mx-auto max-w-3xl px-6 py-8 space-y-8"
        style={{ fontFamily: brand.fontBody }}
      >
        <Styles />
        {headerBar}
        <div aria-busy="true" aria-live="polite" className="space-y-4">
          <p className="sr-only">Loading the post and its replies.</p>
          <div className="h-44 animate-pulse" style={SURFACE} />
          {[0, 1, 2].map((i) => (
            <div key={i} className="h-16 animate-pulse" style={SURFACE} />
          ))}
        </div>
        <StatePreview state={state} set={setState} setStale={setStale} />
      </div>
    );
  }

  if (state === "error") {
    return (
      <div
        className="vlv mx-auto max-w-3xl px-6 py-8 space-y-8"
        style={{ fontFamily: brand.fontBody }}
      >
        <Styles />
        {headerBar}
        <div className="p-6" style={SURFACE} role="alert">
          <div className="flex items-start gap-3">
            <AlertCircle
              size={18}
              aria-hidden="true"
              style={{ color: brand.accentColor }}
              className="mt-0.5 shrink-0"
            />
            <div>
              <h2
                className="text-lg"
                style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
              >
                This post did not load
              </h2>
              <p className="mt-1 text-sm max-w-md" style={quiet}>
                The connection dropped while we were fetching it. Your draft reply is still here.
              </p>
              <Button
                size="sm"
                className="mt-4"
                style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }}
                onClick={() => setState("ready")}
              >
                Load the post again
              </Button>
            </div>
          </div>
        </div>
        <StatePreview state={state} set={setState} setStale={setStale} />
      </div>
    );
  }

  return (
    <div
      className="vlv mx-auto max-w-3xl px-6 py-8 space-y-8"
      style={{ fontFamily: brand.fontBody }}
      onKeyDown={(e) => {
        if (e.key === "Escape") {
          setReportOpen(false);
          setConfirmPost(false);
          setConfirmReply(null);
        }
      }}
    >
      <Styles />
      {headerBar}

      {stale ? (
        <p
          className="flex items-center gap-2 px-3 py-2 text-sm"
          style={{ ...SURFACE, color: brand.neutralColor }}
        >
          <Clock size={14} aria-hidden="true" />
          Showing a saved copy from 11:52. Likes and replies may have moved on.
          <button
            type="button"
            className="underline underline-offset-4"
            style={{ color: brand.accentColor }}
            onClick={() => setStale(false)}
          >
            Refresh now
          </button>
        </p>
      ) : null}

      {removed ? (
        <div className="p-8 text-center" style={SURFACE}>
          <h2
            className="text-xl"
            style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
          >
            Post deleted
          </h2>
          <p className="mx-auto mt-2 max-w-sm text-sm" style={quiet}>
            It is gone from your profile, the home feed and explore, and its {replies.length}{" "}
            replies went with it.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Button
              size="sm"
              style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }}
              onClick={() => navigate("feed")}
            >
              Back to feed
            </Button>
            <Button
              size="sm"
              variant="secondary"
              style={{ ...FIELD }}
              onClick={() => navigate("profile")}
            >
              Go to your profile
            </Button>
          </div>
        </div>
      ) : (
        <>
          {/* The post */}
          <article
            aria-label={"Post by " + POST.author.name}
            className="relative p-6 sm:p-8"
            style={SURFACE}
          >
            <span
              aria-hidden="true"
              className="absolute left-0 top-0 h-px w-20"
              style={{ backgroundColor: brand.accentColor }}
            />
            <div className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <Avatar name={POST.author.name} className="h-10 w-10" />
                <div>
                  <button
                    type="button"
                    onClick={() => navigate("profile")}
                    className="block text-left text-[15px] underline-offset-4 hover:underline"
                    style={{ color: brand.primaryColor }}
                  >
                    {POST.author.name}
                  </button>
                  <span className="text-sm" style={quiet}>
                    @{POST.author.username}
                  </span>
                </div>
              </div>
              <span
                className={label}
                style={{ color: brand.accentColor, fontVariantNumeric: "tabular-nums" }}
              >
                {POST.id}
              </span>
            </div>

            {editing ? (
              <form className="mt-6" onSubmit={saveEdit}>
                <Label htmlFor="edit-post" className={label + " block mb-2"} style={quiet}>
                  Post text
                </Label>
                <Textarea
                  id="edit-post"
                  rows={4}
                  value={editDraft}
                  style={FIELD}
                  className="w-full p-3 text-[15px] leading-relaxed"
                  aria-describedby="edit-help"
                  onChange={(e) => {
                    setEditDraft(e.target.value);
                    setEditError("");
                  }}
                />
                <div
                  id="edit-help"
                  className="mt-2 flex items-center justify-between text-sm"
                  style={{ ...quiet, fontVariantNumeric: "tabular-nums" }}
                >
                  <span>
                    {LIMIT - editDraft.length < 0
                      ? editDraft.length - LIMIT + " characters over the limit"
                      : LIMIT - editDraft.length + " characters left"}
                  </span>
                </div>
                {editError ? (
                  <p
                    role="alert"
                    className="mt-2 flex items-center gap-2 text-sm"
                    style={{ color: brand.primaryColor }}
                  >
                    <AlertCircle size={14} aria-hidden="true" />
                    {editError}
                  </p>
                ) : null}
                <div className="mt-4 flex gap-3">
                  <Button
                    type="submit"
                    size="sm"
                    style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }}
                  >
                    Save changes
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    variant="ghost"
                    style={quiet}
                    onClick={() => {
                      setEditing(false);
                      setEditDraft(content);
                      setEditError("");
                    }}
                  >
                    Cancel
                  </Button>
                </div>
              </form>
            ) : (
              <p
                className="mt-6 text-[21px] leading-[1.5]"
                style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
              >
                {content}
              </p>
            )}

            <div className="mt-6 flex flex-wrap items-center gap-3 text-sm" style={quiet}>
              <span style={{ fontVariantNumeric: "tabular-nums" }}>{POST.created_at}</span>
              {edited ? (
                <Badge
                  style={{ ...FIELD, color: brand.neutralColor }}
                  className="px-2 py-0.5 text-xs"
                >
                  Edited
                </Badge>
              ) : null}
            </div>

            <div className="my-5 h-px w-full" style={{ backgroundColor: HAIR }} />

            <div className="flex flex-wrap items-center gap-2">
              <Button
                size="sm"
                variant="ghost"
                aria-pressed={liked}
                onClick={() => void toggleLike()}
                style={{
                  color: liked ? brand.accentColor : brand.neutralColor,
                  border: "1px solid " + (liked ? brand.accentColor : HAIR),
                  borderRadius: brand.radius,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {liked ? <CheckCircle size={14} aria-hidden="true" /> : null}{" "}
                {liked ? "Liked" : "Like"} {likes}
              </Button>
              <Button
                size="sm"
                variant="ghost"
                style={{
                  color: brand.neutralColor,
                  border: "1px solid " + HAIR,
                  borderRadius: brand.radius,
                }}
                onClick={() => {
                  if (!me) return needAccount("reply");
                  if (boxRef.current) boxRef.current.focus();
                }}
              >
                Reply
              </Button>
              {isAuthor ? (
                <>
                  <Button
                    size="sm"
                    variant="ghost"
                    style={{
                      color: brand.neutralColor,
                      border: "1px solid " + HAIR,
                      borderRadius: brand.radius,
                    }}
                    onClick={() => {
                      setEditDraft(content);
                      setEditing(true);
                      setConfirmPost(false);
                    }}
                  >
                    <Edit size={14} aria-hidden="true" /> Edit post
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    style={{
                      color: brand.neutralColor,
                      border: "1px solid " + HAIR,
                      borderRadius: brand.radius,
                    }}
                    onClick={() => {
                      setConfirmPost(true);
                      setEditing(false);
                      setDeleteError("");
                    }}
                  >
                    <Trash size={14} aria-hidden="true" /> Delete post
                  </Button>
                </>
              ) : (
                <Button
                  size="sm"
                  variant="ghost"
                  style={{
                    color: brand.neutralColor,
                    border: "1px solid " + HAIR,
                    borderRadius: brand.radius,
                  }}
                  onClick={() => {
                    if (!me) return needAccount("report a post");
                    setReportOpen(!reportOpen);
                  }}
                >
                  Report
                </Button>
              )}
            </div>

            {confirmPost ? (
              <div
                className="vlv-in mt-4 p-4"
                style={{ ...SURFACE, borderColor: brand.accentColor }}
                role="alertdialog"
                aria-label="Confirm deleting this post"
              >
                <p className="text-sm" style={{ color: brand.primaryColor }}>
                  Delete this post for good?
                </p>
                <p className="mt-1 text-sm" style={quiet}>
                  It leaves your profile, the home feed and explore, and its {replies.length}{" "}
                  replies go with it. This cannot be undone.
                </p>
                {deleteError ? (
                  <p
                    role="alert"
                    className="mt-2 flex items-center gap-2 text-sm"
                    style={{ color: brand.primaryColor }}
                  >
                    <AlertCircle size={14} aria-hidden="true" />
                    {deleteError}
                  </p>
                ) : null}
                <div className="mt-4 flex gap-3">
                  <Button
                    size="sm"
                    disabled={deleting}
                    style={{
                      border: "1px solid " + brand.accentColor,
                      color: brand.primaryColor,
                      backgroundColor: "transparent",
                      borderRadius: brand.radius,
                    }}
                    onClick={() => void deletePost()}
                  >
                    <Trash size={14} aria-hidden="true" />{" "}
                    {deleting ? "Deleting…" : "Yes, delete it"}
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    style={quiet}
                    onClick={() => {
                      setConfirmPost(false);
                      setDeleteError("");
                    }}
                  >
                    Keep the post
                  </Button>
                </div>
              </div>
            ) : null}

            {reportOpen && !isAuthor && me ? (
              reported ? (
                <p
                  className="vlv-in mt-4 p-4 text-sm"
                  style={{ ...SURFACE, color: brand.neutralColor }}
                >
                  You reported this post at 11:52. One report per person is enough, we have not
                  added a second.
                  <span className="block mt-3">
                    <Button
                      size="sm"
                      variant="ghost"
                      style={quiet}
                      onClick={() => setReportOpen(false)}
                    >
                      Close
                    </Button>
                  </span>
                </p>
              ) : (
                <div className="vlv-in mt-4 p-4" style={SURFACE}>
                  <h3
                    className="text-base mb-1"
                    style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
                  >
                    Report this post
                  </h3>
                  <p className="mb-4 text-sm" style={quiet}>
                    A moderator reads every report. {POST.author.name} is not told who sent it.
                  </p>
                  <DataForm
                    fields={[
                      {
                        key: "reason",
                        label: "Reason",
                        type: "select",
                        options: REPORT_REASONS,
                      },
                      {
                        key: "detail",
                        label: "Anything to add (optional)",
                        type: "textarea",
                        placeholder: "What should a moderator know?",
                      },
                    ]}
                    submitLabel="Send report"
                    onSubmit={submitReport}
                  />
                  {reportError ? (
                    <p
                      role="alert"
                      className="mt-2 flex items-center gap-2 text-sm"
                      style={{ color: brand.primaryColor }}
                    >
                      <AlertCircle size={14} aria-hidden="true" />
                      {reportError}
                    </p>
                  ) : null}
                </div>
              )
            ) : null}
          </article>

          {gate ? (
            <div
              className="vlv-in p-5"
              style={{ ...SURFACE, borderColor: brand.accentColor }}
              role="status"
            >
              <p className="text-sm" style={{ color: brand.primaryColor }}>
                {gate}
              </p>
              <div className="mt-4 flex gap-3">
                <Button
                  size="sm"
                  style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }}
                  onClick={() => navigate("sign-in")}
                >
                  Sign in
                </Button>
                <Button
                  size="sm"
                  variant="secondary"
                  style={FIELD}
                  onClick={() => navigate("sign-in")}
                >
                  Create an account
                </Button>
                <Button size="sm" variant="ghost" style={quiet} onClick={() => setGate("")}>
                  Keep reading
                </Button>
              </div>
            </div>
          ) : null}

          {/* Replies */}
          <section aria-labelledby="replies-h">
            <div className="flex items-baseline justify-between">
              <h2
                id="replies-h"
                className="text-xl"
                style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
              >
                Replies
              </h2>
              <span className="text-sm" style={{ ...quiet, fontVariantNumeric: "tabular-nums" }}>
                {replies.length} in this thread
              </span>
            </div>

            {replies.length === 0 ? (
              <div className="mt-5">
                <Empty
                  title="No replies yet"
                  description={
                    "Nobody has answered " +
                    POST.author.name +
                    " on this one. A first reply tends to start the thread."
                  }
                />
              </div>
            ) : (
              <ul className="relative mt-5 space-y-6">
                <span
                  aria-hidden="true"
                  className="absolute left-[19px] top-2 bottom-2 w-px"
                  style={{ backgroundColor: HAIR }}
                />
                {replies.map((r) => {
                  const mine = me && r.username === me.username;
                  return (
                    <li key={r.id} className={"relative flex gap-4 " + (r.fresh ? "vlv-in" : "")}>
                      <span
                        className="relative shrink-0 rounded-full p-0.5"
                        style={{ backgroundColor: brand.backgroundColor }}
                      >
                        <Avatar name={r.name} className="h-9 w-9" />
                        {r.username === POST.author.username ? (
                          <span
                            aria-hidden="true"
                            className="absolute -bottom-0.5 -right-0.5 h-2 w-2 rounded-full"
                            style={{ backgroundColor: brand.accentColor }}
                          />
                        ) : null}
                      </span>
                      <div className="min-w-0 flex-1 pb-1">
                        <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
                          <button
                            type="button"
                            onClick={() => navigate("profile")}
                            className="text-[15px] underline-offset-4 hover:underline"
                            style={{ color: brand.primaryColor }}
                          >
                            {r.name}
                          </button>
                          <span className="text-sm" style={quiet}>
                            @{r.username}
                          </span>
                          {r.username === POST.author.username ? (
                            <Badge
                              className="px-2 py-0.5 text-xs"
                              style={{
                                border: "1px solid " + brand.accentColor,
                                color: brand.accentColor,
                                backgroundColor: "transparent",
                                borderRadius: brand.radius,
                              }}
                            >
                              Post author
                            </Badge>
                          ) : null}
                          <span
                            className="text-sm"
                            style={{ ...quiet, fontVariantNumeric: "tabular-nums" }}
                          >
                            {r.time}
                          </span>
                        </div>
                        <p
                          className="mt-1.5 text-[15px] leading-relaxed"
                          style={{ color: brand.primaryColor }}
                        >
                          {r.content}
                        </p>
                        {mine ? (
                          confirmReply === r.id ? (
                            <div
                              className="mt-3 flex flex-wrap items-center gap-3"
                              role="alertdialog"
                              aria-label="Confirm deleting your reply"
                            >
                              <span className="text-sm" style={quiet}>
                                Delete your reply?
                              </span>
                              <Button
                                size="sm"
                                disabled={deletingReply}
                                style={{
                                  border: "1px solid " + brand.accentColor,
                                  backgroundColor: "transparent",
                                  color: brand.primaryColor,
                                  borderRadius: brand.radius,
                                }}
                                onClick={() => void deleteReply(r.id)}
                              >
                                {deletingReply ? "Deleting…" : "Yes, delete"}
                              </Button>
                              <Button
                                size="sm"
                                variant="ghost"
                                style={quiet}
                                onClick={() => {
                                  setConfirmReply(null);
                                  setReplyDeleteError("");
                                }}
                              >
                                Keep it
                              </Button>
                              {replyDeleteError ? (
                                <p
                                  role="alert"
                                  className="w-full flex items-center gap-2 text-sm"
                                  style={{ color: brand.primaryColor }}
                                >
                                  <AlertCircle size={14} aria-hidden="true" />
                                  {replyDeleteError}
                                </p>
                              ) : null}
                            </div>
                          ) : (
                            <Button
                              size="sm"
                              variant="ghost"
                              className="mt-2 -ml-2"
                              style={quiet}
                              onClick={() => {
                                setConfirmReply(r.id);
                                setReplyDeleteError("");
                              }}
                            >
                              <Trash size={14} aria-hidden="true" /> Delete reply
                            </Button>
                          )
                        ) : null}
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          {/* Composer */}
          <section aria-labelledby="composer-h" className="p-6" style={SURFACE}>
            <h2
              id="composer-h"
              className="text-lg"
              style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
            >
              Add your reply
            </h2>
            {me ? (
              <form className="mt-4" onSubmit={submitReply}>
                <Label htmlFor="reply-box" className={label + " block mb-2"} style={quiet}>
                  Replying as @{me.username}
                </Label>
                <Textarea
                  id="reply-box"
                  ref={boxRef}
                  rows={3}
                  value={draft}
                  style={FIELD}
                  className="w-full p-3 text-[15px] leading-relaxed"
                  placeholder="Keep it to the thought at hand."
                  aria-describedby="reply-count"
                  onChange={(e) => {
                    setDraft(e.target.value);
                    setReplyError("");
                    setStatus("");
                  }}
                />
                <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
                  <span
                    id="reply-count"
                    className="text-sm"
                    style={{
                      color: left < 0 ? brand.primaryColor : brand.neutralColor,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {left < 0
                      ? Math.abs(left) + " characters over the " + REPLY_LIMIT + " limit"
                      : left + " of " + REPLY_LIMIT + " characters left"}
                  </span>
                  <Button
                    type="submit"
                    size="md"
                    disabled={posting}
                    style={{
                      backgroundColor: brand.accentColor,
                      color: brand.backgroundColor,
                      borderRadius: brand.radius,
                    }}
                  >
                    {posting ? "Posting…" : "Post reply"}
                  </Button>
                </div>
                {replyError ? (
                  <p
                    role="alert"
                    className="mt-3 flex items-center gap-2 text-sm"
                    style={{ color: brand.primaryColor }}
                  >
                    <AlertCircle size={14} aria-hidden="true" /> {replyError}
                  </p>
                ) : null}
              </form>
            ) : (
              <div className="mt-3">
                <p className="text-sm max-w-md" style={quiet}>
                  Anyone can read this thread. Replying, liking and reporting are for members, and
                  an account takes a minute.
                </p>
                <div className="mt-4 flex gap-3">
                  <Button
                    size="sm"
                    style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }}
                    onClick={() => navigate("sign-in")}
                  >
                    Create an account
                  </Button>
                  <Button
                    size="sm"
                    variant="secondary"
                    style={FIELD}
                    onClick={() => navigate("sign-in")}
                  >
                    Sign in
                  </Button>
                </div>
              </div>
            )}
            <p aria-live="polite" className="mt-3 text-sm" style={{ color: brand.accentColor }}>
              {status}
            </p>
          </section>
        </>
      )}

      <StatePreview state={state} set={setState} setStale={setStale} />
    </div>
  );
}

function Styles() {
  return (
    <style>{`
      .vlv :focus-visible { outline: 2px solid ${brand.accentColor}; outline-offset: 2px; border-radius: ${brand.radius}; }
      .vlv ::placeholder { color: ${brand.neutralColor}; opacity: .8; }
      @keyframes vlv-in { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: none; } }
      .vlv-in { animation: vlv-in .26s ease-out both; }
      @media (prefers-reduced-motion: reduce) { .vlv-in { animation: none; } }
    `}</style>
  );
}

function StatePreview({ state, set, setStale }) {
  const opts = [
    { key: "ready", label: "Loaded" },
    { key: "loading", label: "Loading" },
    { key: "error", label: "Failed to load" },
    { key: "stale", label: "Saved copy" },
  ];
  return (
    <div
      className="flex flex-wrap items-center gap-3 pt-2 text-xs"
      style={{ color: brand.neutralColor }}
    >
      <span className="uppercase tracking-[0.14em]">Preview state</span>
      {opts.map((o) => {
        const on = o.key === "stale" ? false : state === o.key;
        return (
          <button
            key={o.key}
            type="button"
            className="px-2 py-1 underline-offset-4 hover:underline"
            style={{ color: on ? brand.accentColor : brand.neutralColor }}
            onClick={() => {
              if (o.key === "stale") {
                set("ready");
                setStale(true);
              } else {
                set(o.key);
                setStale(false);
              }
            }}
          >
            {o.label}
          </button>
        );
      })}
    </div>
  );
}
