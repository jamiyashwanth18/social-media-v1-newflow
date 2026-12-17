// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { DataList } from "@/blocks";

// eslint-disable-next-line @typescript-eslint/no-unused-vars
const { Button, Input, Textarea, Label, Badge, Avatar, Tabs, Stat, Empty } = UI;
// eslint-disable-next-line @typescript-eslint/no-unused-vars
const { Check, User, Clock, Trash, Edit, AlertCircle } = Icons;

const HAIR = "rgba(255,255,255,0.10)";
const SURFACE = "rgba(255,255,255,0.035)";
const SURFACE_2 = "rgba(255,255,255,0.06)";
const BIO_MAX = 160;
const POST_MAX = 500;

const MEMBERS_SEED = {
  elinore: {
    username: "elinore",
    display_name: "Elinore Vance",
    bio: "Sound editor in Lisbon. Writing down the small thoughts so they stop rattling around.",
    joined: "Joined March 2024",
    followers: 1284,
    following: 212,
    me: true,
    following_me: false,
    postsState: "ready",
    posts: [
      { id: "p-412", day: "Today", time: "08:40", content: "Cut four seconds of silence out of a documentary this morning. The silence was the best part of the scene. Put it back.", likes: 42, replies: 6, edited: false },
      { id: "p-404", day: "Mon", time: "19:12", content: "A good pair of headphones is mostly an excuse to notice how loud a kitchen is.", likes: 118, replies: 14, edited: true },
      { id: "p-388", day: "Sun", time: "11:05", content: "Three drafts of the same paragraph, and the fourth draft was just the first sentence again.", likes: 76, replies: 9, edited: false },
      { id: "p-361", day: "12 Dec", time: "07:50", content: "Walked the whole Alfama before sunrise with nothing recording. Nothing to show for it, which was the point.", likes: 203, replies: 21, edited: false }
    ]
  },
  tobias: {
    username: "tobias_rask",
    display_name: "Tobias Rask",
    bio: "Bookbinder. Slow work, small editions, Copenhagen.",
    joined: "Joined August 2024",
    followers: 612,
    following: 148,
    me: false,
    isFollowing: true,
    postsState: "ready",
    posts: [
      { id: "p-409", day: "Today", time: "10:22", content: "Linen thread arrived in the wrong weight again. I have started to think the supplier and I are having a very slow argument.", likes: 31, replies: 4, edited: false },
      { id: "p-397", day: "Tue", time: "16:48", content: "Someone brought in a 1930s atlas held together with tape and hope. Three weeks of work and I would do it for free.", likes: 289, replies: 33, edited: true },
      { id: "p-370", day: "9 Dec", time: "09:03", content: "Rule I keep breaking: never glue after eight in the evening.", likes: 94, replies: 7, edited: false }
    ]
  },
  nora: {
    username: "norafellows",
    display_name: "Nora Fellows",
    bio: "Night shift nurse, Leeds. Mostly here for the quiet hours.",
    joined: "Joined January 2025",
    followers: 347,
    following: 90,
    me: false,
    isFollowing: false,
    postsState: "ready",
    posts: [
      { id: "p-407", day: "Today", time: "05:14", content: "Handover done at five. The car park was frozen over and completely still and I stood in it for a minute longer than I needed to.", likes: 164, replies: 18, edited: false },
      { id: "p-392", day: "Sat", time: "23:39", content: "Twelve hours in and the kindest thing anyone said to me today came from a patient who could not remember my name.", likes: 512, replies: 47, edited: false }
    ]
  },
  marguerite: {
    username: "marguerite_o",
    display_name: "Marguerite Oyelaran",
    bio: "Translator, French and Yoruba. Currently losing an argument with one sentence.",
    joined: "Joined May 2024",
    followers: 1920,
    following: 304,
    me: false,
    isFollowing: true,
    postsState: "error",
    posts: [
      { id: "p-401", day: "Yesterday", time: "14:27", content: "There is no English word for the thing this paragraph is doing and I have been circling it since Tuesday.", likes: 221, replies: 26, edited: false },
      { id: "p-380", day: "11 Dec", time: "08:15", content: "Translation is just deciding, over and over, what you are willing to lose.", likes: 744, replies: 58, edited: true }
    ]
  },
  hal: {
    username: "hal_winters",
    display_name: "Hal Winters",
    bio: "Joined to read. May post eventually.",
    joined: "Joined December 2026",
    followers: 8,
    following: 36,
    me: false,
    isFollowing: false,
    postsState: "ready",
    posts: []
  }
};

const ORDER = ["tobias", "marguerite", "nora", "hal"];

export default function Screen() {
  const navigate = useNavigate();
  const [members, setMembers] = React.useState(MEMBERS_SEED);
  const [viewing, setViewing] = React.useState("elinore");
  const [tab, setTab] = React.useState("posts");
  const [loading, setLoading] = React.useState(false);
  const [notice, setNotice] = React.useState("");
  const [editingId, setEditingId] = React.useState(null);
  const [draft, setDraft] = React.useState("");
  const [postError, setPostError] = React.useState("");
  const [confirmPost, setConfirmPost] = React.useState(null);
  const [form, setForm] = React.useState({ display_name: MEMBERS_SEED.elinore.display_name, bio: MEMBERS_SEED.elinore.bio });
  const [formError, setFormError] = React.useState({});
  const [savedAt, setSavedAt] = React.useState("");
  const [deleteStage, setDeleteStage] = React.useState("idle");
  const [typed, setTyped] = React.useState("");
  const [refreshed, setRefreshed] = React.useState("09:14");

  const m = members[viewing];
  const me = members.elinore;

  React.useEffect(() => {
    if (!loading) return;
    const t = setTimeout(() => setLoading(false), 420);
    return () => clearTimeout(t);
  }, [loading]);

  const open = (key) => {
    if (key === viewing) return;
    setViewing(key);
    setTab("posts");
    setEditingId(null);
    setConfirmPost(null);
    setNotice("");
    setLoading(true);
  };

  const toggleFollow = () => {
    const now = !m.isFollowing;
    setMembers((s) => ({
      ...s,
      [viewing]: { ...s[viewing], isFollowing: now, followers: s[viewing].followers + (now ? 1 : -1) },
      elinore: { ...s.elinore, following: s.elinore.following + (now ? 1 : -1) }
    }));
    setNotice(now ? "You follow " + m.display_name + ". Their posts will appear in your feed." : "You no longer follow " + m.display_name + ".");
  };

  const startEdit = (p) => { setEditingId(p.id); setDraft(p.content); setPostError(""); setConfirmPost(null); };

  const savePost = (p) => {
    const text = draft.trim();
    if (!text) { setPostError("Add some text before you save. An empty post cannot be published."); return; }
    if (text.length > POST_MAX) { setPostError("This post is " + text.length + " characters. Trim " + (text.length - POST_MAX) + " to save."); return; }
    setMembers((s) => ({ ...s, [viewing]: { ...s[viewing], posts: s[viewing].posts.map((x) => (x.id === p.id ? { ...x, content: text, edited: true } : x)) } }));
    setEditingId(null);
    setPostError("");
    setNotice("Post " + p.id + " updated. It is marked as edited.");
  };

  const removePost = (p) => {
    setMembers((s) => ({ ...s, [viewing]: { ...s[viewing], posts: s[viewing].posts.filter((x) => x.id !== p.id) } }));
    setConfirmPost(null);
    setNotice("Post " + p.id + " deleted. It is gone from your profile, feeds and the explore timeline.");
  };

  const saveProfile = (e) => {
    e.preventDefault();
    const errs = {};
    if (!form.display_name.trim()) errs.display_name = "Add a display name. It sits above every post you write.";
    if (form.bio.length > BIO_MAX) errs.bio = "Your bio is " + form.bio.length + " characters. Trim " + (form.bio.length - BIO_MAX) + " to save.";
    setFormError(errs);
    if (Object.keys(errs).length) { setSavedAt(""); return; }
    setMembers((s) => ({ ...s, elinore: { ...s.elinore, display_name: form.display_name.trim(), bio: form.bio.trim() } }));
    setSavedAt("Saved at " + new Date().toTimeString().slice(0, 5) + ". Your public profile shows the new details.");
  };

  const railItems = ORDER.map((k) => ({
    id: k,
    title: members[k].display_name,
    subtitle: "@" + members[k].username,
    meta: members[k].followers.toLocaleString("en-GB") + " followers",
    badge: members[k].isFollowing ? "Following" : "Not following"
  }));

  const label = { color: brand.neutralColor, letterSpacing: "0.12em" };
  const panel = { backgroundColor: SURFACE, border: "1px solid " + HAIR, borderRadius: brand.radius };

  if (deleteStage === "done") {
    return (
      <div className="p-6 lg:p-8" style={{ fontFamily: brand.fontBody, color: brand.primaryColor }}>
        <div className="mx-auto max-w-xl p-8 vel-in" style={panel}>
          <h1 className="text-3xl" style={{ fontFamily: brand.fontHeading }}>Your account is deleted</h1>
          <p className="mt-4 text-base leading-relaxed" style={{ color: brand.neutralColor }}>
            The profile @{MEMBERS_SEED.elinore.username}, its posts, replies, likes and follow relationships have been removed, and every open session has ended. Signing in with the old details will no longer work.
          </p>
          <Button className="mt-8 vel-focus" style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }} onClick={() => navigate("sign-in")}>Back to sign in</Button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 lg:p-8" style={{ fontFamily: brand.fontBody, color: brand.primaryColor }}>
      <style>{`
        .vel-focus:focus-visible{outline:2px solid ${brand.accentColor};outline-offset:2px;border-radius:${brand.radius}}
        @keyframes velIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
        .vel-in{animation:velIn .22s ease-out both}
        @media (prefers-reduced-motion:reduce){.vel-in{animation:none}}
      `}</style>

      <div className="grid gap-8 lg:grid-cols-12">
        <div className="lg:col-span-8">
          <header className="flex flex-wrap items-start justify-between gap-6">
            <div className="flex items-start gap-4">
              <Avatar name={m.display_name} className="h-14 w-14" />
              <div>
                <h1 className="text-[34px] leading-tight" style={{ fontFamily: brand.fontHeading }}>{m.display_name}</h1>
                <p className="mt-1 text-sm tabular-nums" style={{ color: brand.accentColor }}>@{m.username}</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              {m.me ? (
                <Button className="vel-focus" style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }} onClick={() => setTab("edit")}>
                  <Edit size={14} aria-hidden="true" /> Edit profile
                </Button>
              ) : (
                <Button
                  aria-pressed={!!m.isFollowing}
                  className="vel-focus transition-colors duration-150"
                  style={m.isFollowing
                    ? { backgroundColor: "transparent", border: "1px solid " + HAIR, color: brand.primaryColor }
                    : { backgroundColor: brand.accentColor, color: brand.backgroundColor }}
                  onClick={toggleFollow}
                >
                  {m.isFollowing ? <><Check size={14} aria-hidden="true" /> Following</> : <>Follow {m.display_name.split(" ")[0]}</>}
                </Button>
              )}
            </div>
          </header>

          <p className="mt-5 max-w-2xl text-base leading-relaxed">{m.bio}</p>
          <p className="mt-2 text-sm" style={{ color: brand.neutralColor }}>{m.joined}</p>

          <div className="mt-6 flex flex-wrap items-end gap-10 border-y py-5 tabular-nums" style={{ borderColor: HAIR }}>
            <Stat label="Posts" value={String(m.posts.length)} />
            <Stat label="Followers" value={m.followers.toLocaleString("en-GB")} />
            <Stat label="Following" value={m.following.toLocaleString("en-GB")} />
            <div className="ml-auto flex items-center gap-3 text-xs" style={{ color: brand.neutralColor }}>
              <Clock size={13} aria-hidden="true" />
              <span className="tabular-nums">Counts read at {refreshed}</span>
              <Button variant="ghost" size="sm" className="vel-focus" onClick={() => setRefreshed("just now")}>Refresh</Button>
            </div>
          </div>

          {m.me ? (
            <div className="mt-6">
              <Tabs
                tabs={[{ key: "posts", label: "Posts" }, { key: "edit", label: "Edit profile" }, { key: "account", label: "Account" }]}
                active={tab}
                onChange={(k) => { setTab(k); setNotice(""); }}
              />
            </div>
          ) : null}

          {notice ? (
            <p role="status" className="mt-6 border-l-2 py-2 pl-3 text-sm vel-in" style={{ borderColor: brand.accentColor }}>{notice}</p>
          ) : null}

          {tab === "posts" ? (
            <section className="mt-6" aria-labelledby="posts-h">
              <div className="flex items-baseline justify-between">
                <h2 id="posts-h" className="text-xl" style={{ fontFamily: brand.fontHeading }}>
                  {m.me ? "Your posts" : "Posts by " + m.display_name.split(" ")[0]}
                </h2>
                {!m.me ? (
                  <p className="text-xs" style={{ color: brand.neutralColor }}>Only {m.display_name.split(" ")[0]} can edit or delete these posts.</p>
                ) : null}
              </div>

              {loading ? (
                <ul className="mt-2" aria-busy="true" aria-label="Loading posts">
                  {[0, 1, 2].map((i) => (
                    <li key={i} className="grid grid-cols-[72px_1fr] gap-4 border-t py-6" style={{ borderColor: HAIR }}>
                      <div className="h-3 w-12 rounded" style={{ backgroundColor: SURFACE_2 }} />
                      <div className="space-y-3">
                        <div className="h-3 w-full rounded" style={{ backgroundColor: SURFACE_2 }} />
                        <div className="h-3 w-4/5 rounded" style={{ backgroundColor: SURFACE_2 }} />
                        <div className="h-3 w-24 rounded" style={{ backgroundColor: SURFACE_2 }} />
                      </div>
                    </li>
                  ))}
                </ul>
              ) : m.postsState === "error" ? (
                <div className="mt-4 p-6 vel-in" style={panel}>
                  <h3 className="flex items-center gap-2 text-base" style={{ fontFamily: brand.fontHeading }}>
                    <AlertCircle size={16} aria-hidden="true" style={{ color: brand.accentColor }} />
                    These posts did not come back
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed" style={{ color: brand.neutralColor }}>
                    The request for @{m.username} timed out after 10 seconds. The profile details above are current; only the post list is missing.
                  </p>
                  <Button variant="secondary" className="vel-focus mt-5" onClick={() => setMembers((s) => ({ ...s, [viewing]: { ...s[viewing], postsState: "ready" } }))}>Try again</Button>
                </div>
              ) : m.posts.length === 0 ? (
                <div className="mt-4">
                  <Empty
                    title={m.me ? "You have not posted yet" : m.display_name.split(" ")[0] + " has not posted yet"}
                    description={m.me
                      ? "Your thoughts will appear here, newest first, as soon as you write one."
                      : "When they share a thought it will show up here. Follow them so it reaches your feed."}
                    action={m.me ? <Button className="vel-focus" style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }} onClick={() => navigate("feed")}>Write a post</Button> : null}
                  />
                </div>
              ) : (
                <ul className="mt-2">
                  {m.posts.map((p) => (
                    <li key={p.id} className="grid grid-cols-[72px_1fr] gap-4 border-t py-6 vel-in" style={{ borderColor: HAIR }}>
                      <div className="pt-1 text-xs tabular-nums" style={{ color: brand.neutralColor }}>
                        <span className="block uppercase" style={label}>{p.day}</span>
                        <span className="mt-1 block">{p.time}</span>
                        <span className="mt-3 block h-px w-6" style={{ backgroundColor: brand.accentColor, opacity: 0.7 }} aria-hidden="true" />
                      </div>

                      {editingId === p.id ? (
                        <div>
                          <Label htmlFor={"edit-" + p.id}>Edit this post</Label>
                          <Textarea
                            id={"edit-" + p.id}
                            rows={4}
                            value={draft}
                            onChange={(e) => { setDraft(e.target.value); setPostError(""); }}
                            aria-describedby={"count-" + p.id + (postError ? " err-" + p.id : "")}
                            className="mt-2"
                            style={{ backgroundColor: brand.backgroundColor, border: "1px solid " + HAIR, color: brand.primaryColor }}
                          />
                          <p id={"count-" + p.id} className="mt-2 text-xs tabular-nums" style={{ color: draft.length > POST_MAX ? brand.primaryColor : brand.neutralColor }}>
                            {draft.length} of {POST_MAX} characters{draft.length > POST_MAX ? " (over by " + (draft.length - POST_MAX) + ")" : ""}
                          </p>
                          {postError ? <p id={"err-" + p.id} role="alert" className="mt-2 text-sm" style={{ color: brand.primaryColor }}>{postError}</p> : null}
                          <div className="mt-4 flex gap-2">
                            <Button size="sm" className="vel-focus" style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }} onClick={() => savePost(p)}>Save changes</Button>
                            <Button size="sm" variant="ghost" className="vel-focus" onClick={() => { setEditingId(null); setPostError(""); }}>Cancel</Button>
                          </div>
                        </div>
                      ) : (
                        <div>
                          <p className="text-[15px] leading-relaxed">{p.content}</p>
                          <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs tabular-nums" style={{ color: brand.neutralColor }}>
                            <span>{p.likes} likes</span>
                            <span>{p.replies} replies</span>
                            {p.edited ? <Badge variant="default">Edited</Badge> : null}
                            <Button size="sm" variant="ghost" className="vel-focus" onClick={() => navigate("post-detail")}>Open post</Button>
                            {m.me ? (
                              <>
                                <Button size="sm" variant="ghost" className="vel-focus" onClick={() => startEdit(p)}>
                                  <Edit size={13} aria-hidden="true" /> Edit
                                </Button>
                                <Button size="sm" variant="ghost" className="vel-focus" onClick={() => { setConfirmPost(p.id); setEditingId(null); }}>
                                  <Trash size={13} aria-hidden="true" /> Delete
                                </Button>
                              </>
                            ) : null}
                          </div>
                          {confirmPost === p.id ? (
                            <div role="alertdialog" aria-label={"Confirm deleting post " + p.id} className="mt-4 flex flex-wrap items-center justify-between gap-3 p-4 text-sm vel-in" style={panel}>
                              <span>Delete this post? It leaves your profile, every feed and the explore timeline.</span>
                              <span className="flex gap-2">
                                <Button size="sm" variant="ghost" className="vel-focus" onClick={() => setConfirmPost(null)}>Keep it</Button>
                                <Button size="sm" className="vel-focus" style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }} onClick={() => removePost(p)}>Delete post</Button>
                              </span>
                            </div>
                          ) : null}
                        </div>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </section>
          ) : null}

          {tab === "edit" && m.me ? (
            <section className="mt-6 max-w-xl" aria-labelledby="edit-h">
              <h2 id="edit-h" className="text-xl" style={{ fontFamily: brand.fontHeading }}>Edit profile</h2>
              <form className="mt-5 space-y-6 p-6" style={panel} onSubmit={saveProfile} noValidate>
                <div>
                  <Label htmlFor="pf-username">Username</Label>
                  <Input id="pf-username" value={"@" + me.username} readOnly aria-describedby="pf-username-help" className="mt-2" style={{ backgroundColor: brand.backgroundColor, border: "1px solid " + HAIR, color: brand.neutralColor }} />
                  <p id="pf-username-help" className="mt-2 text-xs" style={{ color: brand.neutralColor }}>Your username stays fixed in this version.</p>
                </div>
                <div>
                  <Label htmlFor="pf-name">Display name</Label>
                  <Input
                    id="pf-name"
                    value={form.display_name}
                    onChange={(e) => { setForm({ ...form, display_name: e.target.value }); setSavedAt(""); }}
                    aria-invalid={!!formError.display_name}
                    aria-describedby={formError.display_name ? "pf-name-err" : undefined}
                    className="mt-2"
                    style={{ backgroundColor: brand.backgroundColor, border: "1px solid " + (formError.display_name ? brand.accentColor : HAIR), color: brand.primaryColor }}
                  />
                  {formError.display_name ? <p id="pf-name-err" role="alert" className="mt-2 text-sm">{formError.display_name}</p> : null}
                </div>
                <div>
                  <Label htmlFor="pf-bio">Short bio</Label>
                  <p className="mt-1 text-xs" style={{ color: brand.neutralColor }}>Up to {BIO_MAX} characters, shown under your name.</p>
                  <Textarea
                    id="pf-bio"
                    rows={3}
                    value={form.bio}
                    onChange={(e) => { setForm({ ...form, bio: e.target.value }); setSavedAt(""); }}
                    aria-invalid={!!formError.bio}
                    aria-describedby={"pf-bio-count" + (formError.bio ? " pf-bio-err" : "")}
                    className="mt-2"
                    style={{ backgroundColor: brand.backgroundColor, border: "1px solid " + (formError.bio ? brand.accentColor : HAIR), color: brand.primaryColor }}
                  />
                  <p id="pf-bio-count" className="mt-2 text-xs tabular-nums" style={{ color: brand.neutralColor }}>{form.bio.length} of {BIO_MAX} characters</p>
                  {formError.bio ? <p id="pf-bio-err" role="alert" className="mt-2 text-sm">{formError.bio}</p> : null}
                </div>
                <div className="flex items-center gap-4">
                  <Button type="submit" className="vel-focus" style={{ backgroundColor: brand.accentColor, color: brand.backgroundColor }}>Save profile</Button>
                  {savedAt ? <span role="status" className="text-sm" style={{ color: brand.neutralColor }}>{savedAt}</span> : null}
                </div>
              </form>
            </section>
          ) : null}

          {tab === "account" && m.me ? (
            <section className="mt-6 max-w-xl" aria-labelledby="acct-h">
              <h2 id="acct-h" className="text-xl" style={{ fontFamily: brand.fontHeading }}>Delete account</h2>
              <div className="mt-5 p-6" style={{ ...panel, borderLeft: "2px solid " + brand.accentColor }}>
                <p className="text-sm leading-relaxed">
                  Deleting removes your profile, your {me.posts.length} posts, your replies, your likes and every follow relationship, and ends all open sessions. You will not be able to sign in with these details again. This cannot be undone.
                </p>

                {deleteStage === "idle" ? (
                  <Button variant="secondary" className="vel-focus mt-6" style={{ border: "1px solid " + HAIR, backgroundColor: "transparent", color: brand.primaryColor }} onClick={() => { setDeleteStage("confirm"); setTyped(""); }}>
                    Delete my account
                  </Button>
                ) : (
                  <div className="mt-6 vel-in">
                    <Label htmlFor="confirm-username">Type your username to confirm</Label>
                    <p className="mt-1 text-xs" style={{ color: brand.neutralColor }}>Enter {me.username} exactly.</p>
                    <Input
                      id="confirm-username"
                      value={typed}
                      onChange={(e) => setTyped(e.target.value)}
                      className="mt-2 max-w-xs"
                      style={{ backgroundColor: brand.backgroundColor, border: "1px solid " + HAIR, color: brand.primaryColor }}
                    />
                    <div className="mt-5 flex flex-wrap gap-2">
                      <Button
                        className="vel-focus"
                        disabled={typed.trim() !== me.username}
                        style={typed.trim() === me.username
                          ? { backgroundColor: brand.accentColor, color: brand.backgroundColor }
                          : { backgroundColor: SURFACE_2, color: brand.neutralColor, cursor: "not-allowed" }}
                        onClick={() => { if (typed.trim() === me.username) setDeleteStage("done"); }}
                      >
                        Delete account permanently
                      </Button>
                      <Button variant="ghost" className="vel-focus" onClick={() => { setDeleteStage("idle"); setTyped(""); setNotice("Nothing was deleted. Your account, posts and followers are unchanged."); }}>Cancel</Button>
                    </div>
                  </div>
                )}
              </div>
            </section>
          ) : null}
        </div>

        <aside className="lg:col-span-4" aria-labelledby="rail-h">
          <div className="p-5" style={panel}>
            <h2 id="rail-h" className="text-lg" style={{ fontFamily: brand.fontHeading }}>Other members</h2>
            <p className="mt-1 text-xs leading-relaxed" style={{ color: brand.neutralColor }}>
              Open a profile to follow or unfollow. Your own profile has no follow button.
            </p>
            <div className="mt-4">
              <DataList
                items={railItems}
                searchable
                state="ready"
                emptyText="No member matches that name."
                onItemClick={(item) => open(item.id)}
              />
            </div>
            <div className="mt-5 border-t pt-4" style={{ borderColor: HAIR }}>
              <Button variant="ghost" size="sm" className="vel-focus" onClick={() => open("elinore")} disabled={viewing === "elinore"}>
                <User size={14} aria-hidden="true" /> Back to my profile
              </Button>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
