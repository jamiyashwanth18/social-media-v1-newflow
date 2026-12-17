// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { DataList } from "@/blocks";

// eslint-disable-next-line @typescript-eslint/no-unused-vars
const { Button, Label, Switch, Tabs, Empty } = UI;
// eslint-disable-next-line @typescript-eslint/no-unused-vars
const { Check, Clock, AlertCircle, CheckCircle } = Icons;

// Notifications (route: notifications) - US-018 only.
// Member reviews new follows, likes and replies; opening them clears the unread indicator.

const HAIR = "rgba(255,255,255,0.10)";
const PANEL = "rgba(255,255,255,0.035)";
const PANEL_SOFT = "rgba(255,255,255,0.02)";

const NOTIFS = [
  {
    id: "n-812",
    type: "reply",
    name: "Maren Dufour",
    username: "marendufour",
    when: "14 minutes ago",
    detail: "“A walk and a pencil still beat every tool I have tried this year.”",
    read: false,
  },
  {
    id: "n-811",
    type: "like",
    name: "Ousmane Diallo",
    username: "ousdiallo",
    when: "1 hour ago",
    detail: "“Rewrote the same paragraph six times and kept the first version.”",
    read: false,
  },
  {
    id: "n-810",
    type: "follow",
    name: "Hedda Lindqvist",
    username: "heddalind",
    when: "3 hours ago",
    detail: "Writes about ferries, rain and the slow internet in Bergen.",
    read: false,
  },
  {
    id: "n-809",
    type: "like",
    name: "Teo Vasquez",
    username: "teovasquez",
    when: "5 hours ago",
    detail: "“The quiet hours before seven are the only ones that belong to me.”",
    read: true,
  },
  {
    id: "n-808",
    type: "reply",
    name: "Priya Nalawade",
    username: "priyanalawade",
    when: "Yesterday at 21:40",
    detail: "“I gave up on reading lists and started finishing one book at a time.”",
    read: true,
  },
  {
    id: "n-807",
    type: "follow",
    name: "Jonas Weiss",
    username: "jonasweiss",
    when: "15 December",
    detail: "Night shifts, long letters, mediocre coffee.",
    read: true,
  },
  {
    id: "n-806",
    type: "like",
    name: "Clara Boateng",
    username: "claraboateng",
    when: "15 December",
    detail: "“A thought you do not write down was never really a thought.”",
    read: true,
  },
  {
    id: "n-805",
    type: "reply",
    name: "Ingrid Møller",
    username: "ingridmoller",
    when: "14 December",
    detail: "“Same here. I keep the drafts longer than the posts.”",
    read: true,
  },
];

const TYPE_LABEL = { follow: "started following you", like: "liked your post", reply: "replied to your post" };

const PREVIEW_STATES = [
  { key: "ready", label: "Ready" },
  { key: "loading", label: "Loading" },
  { key: "empty", label: "First use" },
  { key: "error", label: "Error" },
  { key: "stale", label: "Reconnecting" },
  { key: "signedout", label: "Signed out" },
];

export default function Screen() {
  const navigate = useNavigate();
  const [notifs, setNotifs] = React.useState(NOTIFS);
  const [tab, setTab] = React.useState("all");
  const [unreadOnly, setUnreadOnly] = React.useState(false);
  const [screenState, setScreenState] = React.useState("ready");
  const [notice, setNotice] = React.useState(null);

  const unreadCount = notifs.filter((n) => !n.read).length;

  const markRead = (id) =>
    setNotifs((list) => list.map((n) => (n.id === id ? { ...n, read: true } : n)));

  const markAll = () => {
    if (unreadCount === 0) return;
    const n = unreadCount;
    setNotifs((list) => list.map((item) => ({ ...item, read: true })));
    setNotice(n === 1 ? "1 notification marked as read." : n + " notifications marked as read.");
  };

  const openItem = (item) => {
    markRead(item.id);
    navigate(item.type === "follow" ? "profile" : "post-detail");
  };

  const base = screenState === "empty" ? [] : notifs;
  const visible = base
    .filter((n) => (tab === "all" ? true : n.type === tab))
    .filter((n) => (unreadOnly ? !n.read : true));

  const items = visible.map((n) => ({
    id: n.id,
    title: n.name + " " + TYPE_LABEL[n.type],
    subtitle: n.detail,
    meta: n.when + "  @" + n.username,
    badge: n.read ? undefined : "Unread",
  }));

  const count = (key) => base.filter((n) => (key === "all" ? true : n.type === key)).length;
  const tabs = [
    { key: "all", label: "All " + count("all") },
    { key: "follow", label: "Follows " + count("follow") },
    { key: "like", label: "Likes " + count("like") },
    { key: "reply", label: "Replies " + count("reply") },
  ];

  const listState = screenState === "loading" ? "loading" : "ready";
  const emptyText = unreadOnly
    ? "Everything in this view has been read. Turn off “Unread only” to see the rest."
    : "Nothing of this kind yet. Try another tab.";

  const panel = { backgroundColor: PANEL, border: "1px solid " + HAIR, borderRadius: brand.radius };

  const primaryBtn = {
    backgroundColor: brand.accentColor,
    color: brand.backgroundColor,
    borderRadius: brand.radius,
    opacity: unreadCount === 0 ? 0.45 : 1,
    cursor: unreadCount === 0 ? "not-allowed" : "pointer",
    transition: "opacity 150ms ease, filter 150ms ease",
  };

  return (
    <div
      className="min-h-full px-6 py-8 sm:px-10"
      style={{
        fontFamily: brand.fontBody,
        backgroundColor: brand.backgroundColor,
        color: brand.primaryColor,
        "--vn-accent": brand.accentColor,
      }}
    >
      <style>{`
        .vn-focus:focus-visible{outline:2px solid var(--vn-accent);outline-offset:3px;border-radius:6px}
        @keyframes vn-rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
        .vn-rise{animation:vn-rise .24s ease-out}
        .vn-skel{animation:vn-pulse 1.6s ease-in-out infinite}
        @keyframes vn-pulse{0%,100%{opacity:.35}50%{opacity:.6}}
        @media (prefers-reduced-motion: reduce){.vn-rise,.vn-skel{animation:none}}
      `}</style>

      <div className="mx-auto max-w-4xl">
        <header className="flex flex-wrap items-end justify-between gap-6">
          <div className="max-w-md">
            <h1
              className="text-[34px] leading-tight"
              style={{ fontFamily: brand.fontHeading, color: brand.primaryColor }}
            >
              Notifications
            </h1>
            <p className="mt-2 text-[15px] leading-relaxed" style={{ color: brand.neutralColor }}>
              Follows, likes and replies involving you. Opening one marks it read.
            </p>
          </div>

          <div className="flex items-center gap-5">
            <div className="pl-4" style={{ borderLeft: "1px solid " + brand.accentColor }}>
              <span
                className="block text-[11px] uppercase tracking-[0.18em]"
                style={{ color: brand.neutralColor }}
              >
                Unread
              </span>
              <span
                key={unreadCount}
                className="vn-rise mt-1 block text-[30px] leading-none"
                style={{
                  fontFamily: brand.fontHeading,
                  color: brand.accentColor,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {unreadCount}
              </span>
            </div>
            <Button
              className="vn-focus h-11 px-5 text-sm font-medium"
              style={primaryBtn}
              onClick={markAll}
              disabled={unreadCount === 0}
            >
              <Check size={15} aria-hidden="true" /> Mark all as read
            </Button>
          </div>
        </header>

        {notice ? (
          <p
            role="status"
            className="vn-rise mt-6 flex items-center gap-2 px-4 py-3 text-sm"
            style={{
              ...panel,
              borderLeft: "1px solid " + brand.accentColor,
              color: brand.primaryColor,
            }}
          >
            <CheckCircle size={15} aria-hidden="true" style={{ color: brand.accentColor }} />
            {notice}
          </p>
        ) : null}

        {screenState === "stale" ? (
          <p
            role="status"
            className="mt-6 flex items-center gap-2 px-4 py-3 text-sm"
            style={{ ...panel, color: brand.neutralColor }}
          >
            <Clock size={15} aria-hidden="true" />
            Showing activity up to 09:04. Reconnecting to pick up anything newer.
          </p>
        ) : null}

        <div className="mt-8" style={{ borderBottom: "1px solid " + HAIR }} />

        {screenState === "signedout" ? (
          <section className="mt-8 px-6 py-10 text-center" style={panel}>
            <h2 className="text-xl" style={{ fontFamily: brand.fontHeading }}>
              Only you can see your notifications
            </h2>
            <p
              className="mx-auto mt-3 max-w-sm text-[15px] leading-relaxed"
              style={{ color: brand.neutralColor }}
            >
              Follows, likes and replies are tied to your account. Sign in with the email and
              password you registered with, and this page fills itself in.
            </p>
            <Button
              className="vn-focus mt-6 h-11 px-5 text-sm font-medium"
              style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor, borderRadius: brand.radius }}
              onClick={() => navigate("sign-in")}
            >
              Sign in
            </Button>
          </section>
        ) : screenState === "error" ? (
          <section className="mt-8 px-6 py-10" style={panel}>
            <h2
              className="flex items-center gap-2 text-xl"
              style={{ fontFamily: brand.fontHeading }}
            >
              <AlertCircle size={18} aria-hidden="true" style={{ color: brand.accentColor }} />
              Your notifications did not load
            </h2>
            <p className="mt-3 max-w-md text-[15px] leading-relaxed" style={{ color: brand.neutralColor }}>
              The connection dropped while fetching activity from 09:14 onwards. Nothing was marked
              as read, so your unread count is still {unreadCount}.
            </p>
            <Button
              className="vn-focus mt-6 h-11 px-5 text-sm"
              style={{ backgroundColor: "transparent", border: "1px solid " + HAIR, color: brand.primaryColor, borderRadius: brand.radius }}
              onClick={() => setScreenState("ready")}
            >
              Try again
            </Button>
          </section>
        ) : (
          <>
            <div className="mt-6 flex flex-wrap items-center justify-between gap-4">
              <Tabs tabs={tabs} active={tab} onChange={setTab} />
              <div className="flex items-center gap-3">
                <Label htmlFor="unread-only" className="text-sm" style={{ color: brand.neutralColor }}>
                  Unread only
                </Label>
                <Switch
                  id="unread-only"
                  checked={unreadOnly}
                  onChange={(v) => setUnreadOnly(typeof v === "boolean" ? v : !unreadOnly)}
                />
              </div>
            </div>

            <section className="mt-6" aria-label="Activity involving you">
              {screenState === "loading" ? (
                <ul className="space-y-3" aria-busy="true" aria-label="Loading notifications">
                  {[0, 1, 2, 3, 4].map((i) => (
                    <li key={i} className="flex items-center gap-4 px-4 py-5" style={panel}>
                      <span
                        className="vn-skel h-10 w-10 shrink-0 rounded-full"
                        style={{ backgroundColor: PANEL_SOFT, border: "1px solid " + HAIR }}
                      />
                      <span className="flex-1 space-y-2">
                        <span
                          className="vn-skel block h-3 w-2/5 rounded"
                          style={{ backgroundColor: HAIR }}
                        />
                        <span
                          className="vn-skel block h-3 w-3/4 rounded"
                          style={{ backgroundColor: PANEL_SOFT }}
                        />
                      </span>
                    </li>
                  ))}
                </ul>
              ) : base.length === 0 ? (
                <Empty
                  title="No one has reached you yet"
                  description="Follows, likes and replies on your posts land here. Post a thought or follow a few people, and this page starts filling up."
                  action={
                    <Button
                      className="vn-focus h-11 px-5 text-sm font-medium"
                      style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor, borderRadius: brand.radius }}
                      onClick={() => navigate("feed")}
                    >
                      Go to your feed
                    </Button>
                  }
                />
              ) : (
                <DataList
                  items={items}
                  layout="rows"
                  searchable
                  state={items.length === 0 ? "empty" : listState}
                  emptyText={emptyText}
                  onItemClick={(item) => markRead(item.id)}
                  actions={[
                    { key: "read", label: "Mark read" },
                    { key: "open", label: "Open" },
                  ]}
                  onAction={(key, item) => {
                    const full = notifs.find((n) => n.id === item.id);
                    if (key === "open" && full) openItem(full);
                    else markRead(item.id);
                  }}
                />
              )}
            </section>

            {base.length > 0 && screenState !== "loading" ? (
              <p
                className="mt-6 flex items-center gap-2 text-[13px]"
                style={{ color: brand.neutralColor, fontVariantNumeric: "tabular-nums" }}
              >
                <Clock size={14} aria-hidden="true" />
                {visible.length} of {base.length} shown. Checked 2 minutes ago.
              </p>
            ) : null}
          </>
        )}

        <div className="mt-12" style={{ borderTop: "1px solid " + HAIR }}>
          <p
            className="pt-5 text-[11px] uppercase tracking-[0.18em]"
            style={{ color: brand.neutralColor }}
          >
            Preview state
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {PREVIEW_STATES.map((s) => {
              const on = screenState === s.key;
              return (
                <button
                  key={s.key}
                  type="button"
                  aria-pressed={on}
                  onClick={() => {
                    setScreenState(s.key);
                    setNotice(null);
                  }}
                  className="vn-focus h-9 px-3 text-[13px]"
                  style={{
                    borderRadius: brand.radius,
                    border: "1px solid " + (on ? brand.accentColor : HAIR),
                    color: on ? brand.accentColor : brand.neutralColor,
                    backgroundColor: on ? PANEL : "transparent",
                    transition: "color 150ms ease, border-color 150ms ease",
                  }}
                >
                  {s.label}
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
