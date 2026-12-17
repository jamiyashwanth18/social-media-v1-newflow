import React from "react";

import { Button, Empty } from "@/lib/ui";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import type { components } from "@/api/schema";

type Notification = components["schemas"]["NotificationResponse"];

const HAIR = "rgba(255,255,255,0.10)";
const SURFACE = "rgba(255,255,255,0.035)";

// AC-042, AC-043: what each notification type says happened.
const TYPE_LABEL: Record<string, string> = {
  follow: "started following you",
  like: "liked your post",
  reply: "replied to your post",
};

function formatCreatedAt(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

// US-018: in-app notifications for follows, likes and replies. AC-042: a follow
// notification names the member who started following the caller. AC-043: a like or
// reply notification names the member, the action and the relevant post. AC-044:
// opening this screen marks the unread notifications it loaded as read, and the
// unread count shown here reflects that right away.
export default function Screen() {
  const navigate = useNavigate();
  const [status, setStatus] = React.useState<"loading" | "ready" | "error">("loading");
  const [items, setItems] = React.useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = React.useState(0);

  const loadNotifications = React.useCallback(async () => {
    setStatus("loading");
    const { data, error } = await api.GET("/notifications", { params: { query: { page: 1 } } });
    if (error || !data) {
      setStatus("error");
      return;
    }
    setItems(data.items);
    setUnreadCount(data.unreadCount);
    setStatus("ready");

    // AC-044: viewing the notifications marks the unread ones read, and the unread
    // indicator reflects the count the server returns after doing so.
    const unreadIds = data.items.filter((item) => !item.isRead).map((item) => item.id);
    if (unreadIds.length > 0) {
      const { data: readData, error: readError } = await api.POST("/notifications/read", {
        body: { ids: unreadIds },
      });
      if (!readError && readData) {
        setItems((current) =>
          current.map((item) => (unreadIds.includes(item.id) ? { ...item, isRead: true } : item)),
        );
        setUnreadCount(readData.unreadCount);
      }
    }
  }, []);

  React.useEffect(() => {
    void loadNotifications();
  }, [loadNotifications]);

  const metaStyle = { color: brand.neutralColor };

  function describe(item: Notification): string {
    return "@" + item.actorUsername + " " + (TYPE_LABEL[item.type] ?? item.type);
  }

  function openItem(item: Notification) {
    navigate(item.type === "follow" ? "profile" : "post-detail");
  }

  return (
    <div
      className="min-h-full px-6 py-8 sm:px-10"
      style={{
        fontFamily: brand.fontBody,
        backgroundColor: brand.backgroundColor,
        color: brand.primaryColor,
      }}
    >
      <div className="mx-auto max-w-2xl">
        <header className="flex flex-wrap items-end justify-between gap-6">
          <div>
            <h1 className="text-[30px] leading-tight" style={{ fontFamily: brand.fontHeading }}>
              Notifications
            </h1>
            <p className="mt-2 text-sm" style={metaStyle}>
              Follows, likes and replies involving you.
            </p>
          </div>
          <div className="pl-4" style={{ borderLeft: "1px solid " + brand.accentColor }}>
            <span className="block text-[11px] uppercase tracking-[0.18em]" style={metaStyle}>
              Unread
            </span>
            <span
              data-testid="unread-count"
              className="mt-1 block text-[26px] leading-none"
              style={{ fontFamily: brand.fontHeading, color: brand.accentColor }}
            >
              {unreadCount}
            </span>
          </div>
        </header>

        <section className="mt-8" aria-label="Activity involving you">
          {status === "loading" ? (
            <p className="py-6 text-sm" style={metaStyle} aria-live="polite">
              Loading your notifications.
            </p>
          ) : status === "error" ? (
            <div
              className="rounded-[6px] p-6"
              style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
            >
              <h2 className="text-lg" style={{ fontFamily: brand.fontHeading }}>
                Your notifications did not load
              </h2>
              <p className="mt-2 text-sm" style={metaStyle}>
                Something went wrong fetching your activity. Try again.
              </p>
              <Button
                className="mt-5"
                style={{
                  backgroundColor: brand.accentColor,
                  color: brand.backgroundColor,
                  borderRadius: brand.radius,
                }}
                onClick={() => void loadNotifications()}
              >
                Try again
              </Button>
            </div>
          ) : items.length === 0 ? (
            <Empty
              title="No one has reached you yet"
              description="Follows, likes and replies on your posts land here."
            />
          ) : (
            <ul role="list" className="space-y-2">
              {items.map((item) => (
                <li
                  key={item.id}
                  className="flex items-center justify-between gap-4 rounded-[6px] px-4 py-4"
                  style={{ backgroundColor: SURFACE, border: "1px solid " + HAIR }}
                >
                  <button
                    type="button"
                    className="min-w-0 flex-1 text-left"
                    onClick={() => openItem(item)}
                  >
                    <p className="text-[15px]">{describe(item)}</p>
                    {item.postId ? (
                      <p className="mt-1 text-sm" style={metaStyle}>
                        On your post {item.postId}
                      </p>
                    ) : null}
                    <p className="mt-1 text-xs" style={metaStyle}>
                      {formatCreatedAt(item.createdAt)}
                    </p>
                  </button>
                  {!item.isRead ? (
                    <span
                      className="shrink-0 rounded-full px-2 py-1 text-[11px]"
                      style={{ color: brand.accentColor, border: "1px solid " + brand.accentColor }}
                    >
                      Unread
                    </span>
                  ) : null}
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
