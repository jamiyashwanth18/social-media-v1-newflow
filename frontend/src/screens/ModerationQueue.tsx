// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { DataTable } from "@/blocks";

// eslint-disable-next-line @typescript-eslint/no-unused-vars
const { Button, Input, Label, Select, Badge, Avatar, Tabs, Empty } = UI;
// eslint-disable-next-line @typescript-eslint/no-unused-vars
const { Search, X, Clock, Trash, AlertCircle, CheckCircle } = Icons;

const T = {
  surface: "#1b2822",
  surfaceHi: "#20302a",
  line: "rgba(233,237,233,0.11)",
  lineStrong: "rgba(233,237,233,0.22)",
  danger: "#cd8e7e",
};

const REASONS = ["Spam or scam", "Harassment", "Hate speech", "Misinformation", "Graphic content", "Other"];

const OPEN_REPORTS = [
  {
    id: "RPT-4821", display: "Marisol Vega", username: "marisolvega", memberStatus: "active",
    content: "Eight hours of sleep is a myth sold to you by mattress companies. I have run on four hours since March and I have never thought more clearly. Stop paying for rest you do not need.",
    created: "17 Dec, 08:41", reason: "Misinformation", reporter: "tomaszw", reported: "17 Dec, 09:12",
    note: "Health claims presented as fact with nothing behind them.",
  },
  {
    id: "RPT-4818", display: "Dev Raghunathan", username: "devragh", memberStatus: "active",
    content: "Doubling the first fifty wallets that send to the address in my bio. Twenty minutes only, then it closes for good. Do not message me asking, just send.",
    created: "17 Dec, 07:55", reason: "Spam or scam", reporter: "ilsemk", reported: "17 Dec, 08:20",
    note: "Third account this week posting the same doubling scam.",
  },
  {
    id: "RPT-4816", display: "Kyle Brennan", username: "kbrennan", memberStatus: "active",
    content: "Saw the replies under your last thought. Nobody here wants your opinions. Keep posting and we will all keep reminding you of that, every single day.",
    created: "16 Dec, 23:14", reason: "Harassment", reporter: "ameliehoang", reported: "17 Dec, 06:02",
    note: "Second time this week they have come after me by name.",
  },
  {
    id: "RPT-4809", display: "Viktor Sorin", username: "vsorin", memberStatus: "active",
    content: "The families who moved into the block last spring do not belong on this street and I will keep saying it until someone with power listens.",
    created: "16 Dec, 19:30", reason: "Hate speech", reporter: "rhodriprice", reported: "16 Dec, 20:48",
    note: "Targets neighbours by where they are from.",
  },
  {
    id: "RPT-4804", display: "Hugo Lindqvist", username: "hugolind", memberStatus: "suspended",
    content: "My forty part thread on passive income is pinned, it is free, and it will change how you feel about Monday mornings. Reposting it hourly until you read it.",
    created: "16 Dec, 15:12", reason: "Spam or scam", reporter: "evacardoso", reported: "16 Dec, 16:40",
    note: "Same post every hour since Sunday.",
  },
  {
    id: "RPT-4798", display: "Jonas Pfeiffer", username: "jonaspf", memberStatus: "active",
    content: "Writing out everything I saw at the ring road crash last night, nothing left out, because people keep telling me it was not that bad.",
    created: "15 Dec, 21:38", reason: "Graphic content", reporter: "marialopes", reported: "15 Dec, 22:07",
    note: "Describes the scene in detail with no warning at the top.",
  },
];

const RESOLVED_REPORTS = [
  { id: "RPT-4791", member: "@barnabycole", reason: "Spam or scam", outcome: "Post removed", by: "Dana Okafor", when: "16 Dec, 17:24" },
  { id: "RPT-4788", member: "@freyaosman", reason: "Harassment", outcome: "Member suspended", by: "Dana Okafor", when: "16 Dec, 14:02" },
  { id: "RPT-4784", member: "@mattkirchner", reason: "Graphic content", outcome: "Post removed", by: "Sam Adeyemi", when: "16 Dec, 11:38" },
  { id: "RPT-4779", member: "@lottevries", reason: "Misinformation", outcome: "Post removed", by: "Sam Adeyemi", when: "15 Dec, 19:50" },
  { id: "RPT-4772", member: "@ianquigley", reason: "Hate speech", outcome: "Member suspended", by: "Dana Okafor", when: "14 Dec, 09:11" },
];

const RESOLVED_COLUMNS = [
  { key: "id", label: "Report" },
  { key: "member", label: "Member" },
  { key: "reason", label: "Reason" },
  { key: "outcome", label: "Outcome" },
  { key: "by", label: "Actioned by" },
  { key: "when", label: "When" },
];

export default function Screen() {
  const navigate = useNavigate();
  const [view, setView] = React.useState("admin");
  const [tab, setTab] = React.useState("open");
  const [reports, setReports] = React.useState(OPEN_REPORTS);
  const [resolved, setResolved] = React.useState(RESOLVED_REPORTS);
  const [query, setQuery] = React.useState("");
  const [reason, setReason] = React.useState("all");
  const [confirm, setConfirm] = React.useState(null);
  const [errors, setErrors] = React.useState({});
  const [flash, setFlash] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [synced, setSynced] = React.useState("09:21");
  const confirmRef = React.useRef(null);

  React.useEffect(() => {
    const t = setTimeout(() => setLoading(false), 650);
    return () => clearTimeout(t);
  }, []);

  React.useEffect(() => {
    if (confirm && confirmRef.current) confirmRef.current.focus();
  }, [confirm]);

  const refresh = () => {
    setLoading(true);
    const t = setTimeout(() => {
      setLoading(false);
      setSynced(new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }));
    }, 600);
    return () => clearTimeout(t);
  };

  const labelStyle = { color: brand.neutralColor, fontSize: 11, letterSpacing: "0.16em", textTransform: "uppercase" };
  const panel = { backgroundColor: T.surface, border: "1px solid " + T.line, borderRadius: brand.radius };
  const accentBtn = { backgroundColor: brand.accentColor, color: brand.backgroundColor, border: "1px solid " + brand.accentColor, outlineColor: brand.primaryColor };
  const quietBtn = { backgroundColor: "transparent", color: brand.primaryColor, border: "1px solid " + T.lineStrong, outlineColor: brand.accentColor };
  const ghostBtn = { backgroundColor: "transparent", color: brand.neutralColor, border: "1px solid transparent", outlineColor: brand.accentColor };
  const fieldStyle = { backgroundColor: brand.backgroundColor, border: "1px solid " + T.lineStrong, color: brand.primaryColor, borderRadius: brand.radius };

  const resolve = (r, outcome, message) => {
    setReports((list) => list.filter((x) => x.id !== r.id));
    setResolved((list) => [{ id: r.id, member: "@" + r.username, reason: r.reason, outcome, by: "Dana Okafor", when: "Just now" }, ...list]);
    setErrors((e) => { const next = { ...e }; delete next[r.id]; return next; });
    setConfirm(null);
    setFlash(message);
  };

  const onRemove = (r) => resolve(r, "Post removed", r.id + " resolved. The post is off " + r.display + "'s profile, every home feed and explore.");

  const onSuspend = (r) => {
    if (r.memberStatus === "suspended") {
      setConfirm(null);
      setErrors((e) => ({ ...e, [r.id]: "@" + r.username + " is already suspended. Sam Adeyemi suspended the account at 08:40 today, so the report stays open until you decide about the post." }));
      return;
    }
    resolve(r, "Member suspended", r.id + " resolved. @" + r.username + " is signed out everywhere and cannot post until the suspension is lifted.");
  };

  const filtered = reports.filter((r) => {
    const byReason = reason === "all" || r.reason === reason;
    const q = query.trim().toLowerCase();
    const hay = (r.id + " " + r.display + " " + r.username + " " + r.content + " " + r.reporter + " " + r.reason).toLowerCase();
    return byReason && (q === "" || hay.includes(q));
  });

  const suspendedCount = reports.filter((r) => r.memberStatus === "suspended").length;

  return (
    <div className="min-h-full px-6 py-8 sm:px-10" style={{ backgroundColor: brand.backgroundColor, color: brand.primaryColor, fontFamily: brand.fontBody }}>
      <style>{`
        @keyframes velvetIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
        .velvet-in { animation: velvetIn .26s ease-out both; }
        @media (prefers-reduced-motion: reduce) { .velvet-in { animation: none; } }
      `}</style>

      <div className="mx-auto max-w-4xl">
        <header className="flex flex-wrap items-end justify-between gap-6">
          <div>
            <p style={labelStyle}>Trust and safety</p>
            <h1 className="mt-2 text-[34px] leading-tight" style={{ fontFamily: brand.fontHeading }}>Moderation queue</h1>
            <p className="mt-2 max-w-xl text-[15px] leading-relaxed" style={{ color: brand.neutralColor }}>
              Reports from members, newest first. You are signed in as Dana Okafor, admin.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-sm" style={{ color: brand.neutralColor, fontVariantNumeric: "tabular-nums" }}>
              <Clock size={13} aria-hidden="true" className="mr-1 inline" />Synced {synced}
            </span>
            <Button variant="secondary" size="sm" style={quietBtn} onClick={refresh} className="min-h-[44px] px-4">Refresh queue</Button>
          </div>
        </header>

        <div className="mt-6 flex flex-wrap items-center gap-3">
          <Label htmlFor="view-as" className="text-sm" style={{ color: brand.neutralColor }}>View as</Label>
          <Select id="view-as" value={view} onChange={(e) => setView(e.target.value)} className="w-56" style={fieldStyle}
            options={[{ value: "admin", label: "Dana Okafor, admin" }, { value: "member", label: "Regular member" }]} />
        </div>

        {view === "member" ? (
          <section className="mt-8 p-8 velvet-in" style={panel} aria-labelledby="denied-h">
            <AlertCircle size={20} aria-hidden="true" style={{ color: brand.accentColor }} />
            <h2 id="denied-h" className="mt-4 text-2xl" style={{ fontFamily: brand.fontHeading }}>The queue is for admins and moderators</h2>
            <p className="mt-3 max-w-lg text-[15px] leading-relaxed" style={{ color: brand.neutralColor }}>
              Reports are reviewed by Dana Okafor and Sam Adeyemi. Your account is a regular member, so reported posts are not shown here.
              If you need access, ask either of them to change your role. You can still report a post from the post itself.
            </p>
            <div className="mt-6 flex flex-wrap gap-2">
              <Button style={accentBtn} className="min-h-[44px]" onClick={() => navigate("feed")}>Back to my feed</Button>
              <Button variant="secondary" style={quietBtn} className="min-h-[44px]" onClick={() => navigate("notifications")}>Open notifications</Button>
            </div>
          </section>
        ) : (
          <React.Fragment>
            <dl className="mt-8 grid grid-cols-3 overflow-hidden" style={{ border: "1px solid " + T.line, borderRadius: brand.radius, backgroundColor: T.surface }}>
              {[["Open reports", reports.length], ["Resolved this week", resolved.length], ["Members suspended", suspendedCount]].map((s, i) => (
                <div key={s[0]} className="px-5 py-4" style={{ borderLeft: i === 0 ? "none" : "1px solid " + T.line }}>
                  <dt style={labelStyle}>{s[0]}</dt>
                  <dd className="mt-1 text-2xl" style={{ fontFamily: brand.fontHeading, color: brand.accentColor, fontVariantNumeric: "tabular-nums" }}>{s[1]}</dd>
                </div>
              ))}
            </dl>

            {flash ? (
              <div role="status" className="mt-6 flex items-start gap-3 px-4 py-3 velvet-in" style={{ ...panel, backgroundColor: T.surfaceHi }}>
                <CheckCircle size={16} aria-hidden="true" style={{ color: brand.accentColor, marginTop: 2 }} />
                <p className="flex-1 text-sm leading-relaxed">{flash}</p>
                <Button size="sm" variant="ghost" style={ghostBtn} aria-label="Dismiss this message" onClick={() => setFlash(null)}>
                  <X size={14} aria-hidden="true" />
                </Button>
              </div>
            ) : null}

            <div className="mt-8">
              <Tabs
                tabs={[{ key: "open", label: "Open (" + reports.length + ")" }, { key: "resolved", label: "Resolved (" + resolved.length + ")" }]}
                active={tab}
                onChange={setTab}
              />
            </div>

            {tab === "open" ? (
              <section className="mt-6" aria-labelledby="open-h">
                <div className="flex flex-wrap items-end justify-between gap-4">
                  <h2 id="open-h" className="text-xl" style={{ fontFamily: brand.fontHeading }}>Awaiting review</h2>
                  <div className="flex flex-wrap items-end gap-3">
                    <div>
                      <Label htmlFor="q" style={labelStyle}>Search</Label>
                      <Input id="q" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Username, text or report number"
                        className="mt-1 w-64 min-h-[44px]" style={fieldStyle} />
                    </div>
                    <div>
                      <Label htmlFor="reason" style={labelStyle}>Reason</Label>
                      <Select id="reason" value={reason} onChange={(e) => setReason(e.target.value)} className="mt-1 w-48 min-h-[44px]" style={fieldStyle}
                        options={[{ value: "all", label: "All reasons" }].concat(REASONS.map((r) => ({ value: r, label: r })))} />
                    </div>
                  </div>
                </div>

                {loading ? (
                  <ul className="mt-6 space-y-4">
                    {[0, 1, 2].map((i) => (
                      <li key={i} className="animate-pulse motion-reduce:animate-none p-6" style={panel}>
                        <div className="h-3 w-28 rounded" style={{ backgroundColor: T.lineStrong }} />
                        <div className="mt-4 h-4 w-48 rounded" style={{ backgroundColor: T.line }} />
                        <div className="mt-4 h-16 rounded" style={{ backgroundColor: T.line }} />
                        <div className="mt-5 h-10 w-56 rounded" style={{ backgroundColor: T.line }} />
                      </li>
                    ))}
                  </ul>
                ) : filtered.length === 0 && reports.length > 0 ? (
                  <div className="mt-6 p-6" style={panel}>
                    <Empty
                      title="No report matches that"
                      description={"Nothing open is filed under " + (reason === "all" ? "that search" : reason.toLowerCase()) + ". Clear the search and the reason to see the whole queue."}
                      action={<Button style={accentBtn} className="min-h-[44px]" onClick={() => { setQuery(""); setReason("all"); }}>Clear search and reason</Button>}
                    />
                  </div>
                ) : reports.length === 0 ? (
                  <div className="mt-6 p-6" style={panel}>
                    <Empty
                      title="The queue is clear"
                      description="Every open report has been actioned. New reports land here the moment a member sends one, newest first."
                      action={<Button variant="secondary" style={quietBtn} className="min-h-[44px]" onClick={() => setTab("resolved")}>See what was actioned</Button>}
                    />
                  </div>
                ) : (
                  <ul className="mt-6 space-y-4">
                    {filtered.map((r) => (
                      <li key={r.id} className="velvet-in p-5 sm:p-6" style={panel}>
                        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
                          <span className="text-xs" style={{ color: brand.accentColor, letterSpacing: "0.14em", fontVariantNumeric: "tabular-nums" }}>{r.id}</span>
                          <Badge style={{ backgroundColor: "transparent", border: "1px solid " + T.lineStrong, color: brand.primaryColor }}>{r.reason}</Badge>
                          <span className="text-sm" style={{ color: brand.neutralColor }}>Reported {r.reported}</span>
                          {r.memberStatus === "suspended" ? (
                            <Badge style={{ backgroundColor: "transparent", border: "1px solid " + T.danger, color: T.danger }}>
                              <X size={12} aria-hidden="true" className="mr-1 inline" />Account suspended
                            </Badge>
                          ) : null}
                        </div>

                        <h3 className="mt-4 flex items-center gap-3 text-base" style={{ fontFamily: brand.fontHeading }}>
                          <Avatar name={r.display} />
                          <span>
                            {r.display}{" "}
                            <span className="text-sm" style={{ fontFamily: brand.fontBody, color: brand.neutralColor }}>@{r.username}</span>
                          </span>
                        </h3>

                        <blockquote className="mt-3 pl-4 text-[17px] leading-relaxed" style={{ borderLeft: "2px solid " + brand.accentColor, fontFamily: brand.fontHeading }}>
                          {r.content}
                        </blockquote>

                        <dl className="mt-5 grid gap-x-10 gap-y-3 text-sm sm:grid-cols-2">
                          <div>
                            <dt style={labelStyle}>Reported by</dt>
                            <dd className="mt-1">@{r.reporter}</dd>
                          </div>
                          <div>
                            <dt style={labelStyle}>Posted</dt>
                            <dd className="mt-1" style={{ fontVariantNumeric: "tabular-nums" }}>{r.created}</dd>
                          </div>
                          <div className="sm:col-span-2">
                            <dt style={labelStyle}>Reason given</dt>
                            <dd className="mt-1 leading-relaxed" style={{ color: brand.primaryColor }}>{r.note}</dd>
                          </div>
                        </dl>

                        {errors[r.id] ? (
                          <p role="alert" className="mt-4 flex items-start gap-2 px-4 py-3 text-sm leading-relaxed velvet-in"
                            style={{ border: "1px solid " + T.danger, borderRadius: brand.radius, color: T.danger }}>
                            <AlertCircle size={15} aria-hidden="true" style={{ marginTop: 2 }} />
                            {errors[r.id]}
                          </p>
                        ) : null}

                        {confirm && confirm.id === r.id ? (
                          <div
                            role="alertdialog"
                            aria-label={confirm.action === "remove" ? "Confirm removing the post" : "Confirm suspending the member"}
                            className="mt-5 p-4 velvet-in"
                            style={{ backgroundColor: T.surfaceHi, border: "1px solid " + T.lineStrong, borderRadius: brand.radius }}
                            onKeyDown={(e) => { if (e.key === "Escape") setConfirm(null); }}
                          >
                            <p className="text-sm leading-relaxed">
                              {confirm.action === "remove"
                                ? "Remove this post? It comes off " + r.display + "'s profile, every home feed and the explore timeline, and " + r.id + " is marked resolved."
                                : "Suspend @" + r.username + "? Their sessions end straight away and they cannot sign in or post until an admin lifts the suspension."}
                            </p>
                            <div className="mt-4 flex flex-wrap gap-2">
                              <Button ref={confirmRef} style={accentBtn} className="min-h-[44px]"
                                onClick={() => (confirm.action === "remove" ? onRemove(r) : onSuspend(r))}>
                                {confirm.action === "remove" ? "Remove post" : "Suspend member"}
                              </Button>
                              <Button variant="secondary" style={quietBtn} className="min-h-[44px]" onClick={() => setConfirm(null)}>Keep reviewing</Button>
                            </div>
                          </div>
                        ) : (
                          <div className="mt-5 flex flex-wrap gap-2">
                            <Button style={accentBtn} className="min-h-[44px]" onClick={() => setConfirm({ id: r.id, action: "remove" })}>
                              <Trash size={14} aria-hidden="true" className="mr-2 inline" />Remove post
                            </Button>
                            <Button variant="secondary" style={quietBtn} className="min-h-[44px]" onClick={() => setConfirm({ id: r.id, action: "suspend" })}>
                              Suspend member
                            </Button>
                            <Button variant="ghost" style={ghostBtn} className="min-h-[44px]" onClick={() => navigate("post-detail")}>
                              Open post in context
                            </Button>
                          </div>
                        )}
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            ) : (
              <section className="mt-6" aria-labelledby="resolved-h">
                <h2 id="resolved-h" className="text-xl" style={{ fontFamily: brand.fontHeading }}>Actioned reports</h2>
                <p className="mt-2 text-sm" style={{ color: brand.neutralColor }}>
                  A record of what was done and by whom. Entries cannot be edited or deleted.
                </p>
                <div className="mt-5 overflow-hidden" style={{ ...panel, fontVariantNumeric: "tabular-nums" }}>
                  <DataTable
                    columns={RESOLVED_COLUMNS}
                    rows={resolved}
                    searchKeys={["id", "member", "reason", "by"]}
                    filterKey="outcome"
                    pageSize={8}
                    state={loading ? "loading" : resolved.length === 0 ? "empty" : "ready"}
                    emptyText="Nothing has been actioned yet. Reports you remove or suspend on show up here."
                    onRowClick={() => navigate("post-detail")}
                  />
                </div>
              </section>
            )}
          </React.Fragment>
        )}
      </div>
    </div>
  );
}
