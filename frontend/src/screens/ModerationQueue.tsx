import React from "react";

import { Button, Empty } from "@/lib/ui";
import { brand } from "@/lib/brand";
import { api } from "@/api/client";
import type { components } from "@/api/schema";

type ModerationReportItem = components["schemas"]["ModerationReportItem"];

const HAIR = "rgba(255,255,255,0.10)";
const SURFACE = "rgba(255,255,255,0.035)";

// AC-047: a published report shows when the post was reported.
function formatReportedAt(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

// US-020: the moderation report queue.
// AC-047: an admin/moderator sees reported posts with the reported content, who
// reported it, and any reason given.
// AC-048 / NFR-006: a regular member who tries to open the queue is refused; the
// backend answers 403 to GET /moderation/reports, and that refusal is shown here
// instead of a list.
export default function Screen() {
  const [items, setItems] = React.useState<ModerationReportItem[]>([]);
  const [page, setPage] = React.useState(1);
  const [hasMore, setHasMore] = React.useState(false);
  const [loading, setLoading] = React.useState(true);
  const [loadingMore, setLoadingMore] = React.useState(false);
  const [error, setError] = React.useState("");
  const [forbidden, setForbidden] = React.useState(false);
  const [removingId, setRemovingId] = React.useState<string | null>(null);
  const [removeError, setRemoveError] = React.useState("");

  const loadReports = React.useCallback(async (pageNumber: number) => {
    if (pageNumber === 1) setLoading(true);
    else setLoadingMore(true);
    setError("");
    setForbidden(false);
    const {
      data,
      error: apiErr,
      response,
    } = await api.GET("/moderation/reports", {
      params: { query: { page: pageNumber } },
    });
    setLoading(false);
    setLoadingMore(false);
    if (apiErr || !data) {
      if (pageNumber === 1) setItems([]);
      if (response.status === 403) {
        setForbidden(true);
      } else {
        setError("Something went wrong. Try again.");
      }
      return;
    }
    setItems((current) => (pageNumber === 1 ? data.items : [...current, ...data.items]));
    setPage(data.page);
    setHasMore(data.hasMore);
  }, []);

  React.useEffect(() => {
    void loadReports(1);
  }, [loadReports]);

  // AC-049: remove a reported post; the removed post's report drops out of the
  // queue since it is now resolved.
  const removePost = React.useCallback(async (report: ModerationReportItem) => {
    setRemovingId(report.id);
    setRemoveError("");
    const { data, error: apiErr } = await api.POST("/moderation/posts/{id}/remove", {
      params: { path: { id: report.postId } },
    });
    setRemovingId(null);
    if (apiErr || !data) {
      setRemoveError("Could not remove this post. Try again.");
      return;
    }
    setItems((current) => current.filter((item) => item.id !== report.id));
  }, []);

  const panel = {
    backgroundColor: SURFACE,
    border: "1px solid " + HAIR,
    borderRadius: brand.radius,
  };

  return (
    <div className="p-6 lg:p-8" style={{ fontFamily: brand.fontBody, color: brand.primaryColor }}>
      <div className="mx-auto max-w-3xl">
        <h1 className="text-[34px] leading-tight" style={{ fontFamily: brand.fontHeading }}>
          Moderation queue
        </h1>

        {loading ? (
          <p role="status" aria-busy="true" className="mt-6">
            Loading reports…
          </p>
        ) : forbidden ? (
          <div className="mt-6 p-6" style={panel}>
            <p
              role="alert"
              data-testid="moderation-forbidden"
              className="text-base leading-relaxed"
            >
              Only an admin or moderator can open the moderation queue.
            </p>
          </div>
        ) : error ? (
          <div className="mt-6 p-6" style={panel}>
            <p role="alert" data-testid="moderation-error" className="text-sm leading-relaxed">
              {error}
            </p>
            <Button className="mt-4" onClick={() => void loadReports(1)}>
              Try again
            </Button>
          </div>
        ) : items.length === 0 ? (
          <div className="mt-6">
            <Empty
              title="No reports to review"
              description="When a member reports a post it will show up here, newest first."
            />
          </div>
        ) : (
          <>
            {removeError ? (
              <p role="alert" data-testid="moderation-remove-error" className="mt-6 text-sm">
                {removeError}
              </p>
            ) : null}
            <ul className="mt-6" data-testid="moderation-report-list">
              {items.map((item) => (
                <li
                  key={item.id}
                  data-testid={`moderation-report-${item.id}`}
                  className="border-t py-6"
                  style={{ borderColor: HAIR }}
                >
                  <p className="text-[15px] leading-relaxed">{item.postText}</p>
                  <p className="mt-3 text-sm" style={{ color: brand.accentColor }}>
                    Reported by @{item.reporterUsername}
                  </p>
                  <p className="mt-1 text-sm">{item.reason ? item.reason : "No reason given"}</p>
                  <p className="mt-1 text-xs" style={{ color: brand.neutralColor }}>
                    {formatReportedAt(item.createdAt)}
                  </p>
                  <Button
                    variant="secondary"
                    className="mt-3"
                    data-testid={`moderation-remove-${item.id}`}
                    disabled={removingId === item.id}
                    onClick={() => void removePost(item)}
                  >
                    {removingId === item.id ? "Removing…" : "Remove post"}
                  </Button>
                </li>
              ))}
            </ul>
            {hasMore ? (
              <Button
                variant="secondary"
                className="mt-4"
                disabled={loadingMore}
                onClick={() => void loadReports(page + 1)}
              >
                {loadingMore ? "Loading…" : "Load more"}
              </Button>
            ) : null}
          </>
        )}
      </div>
    </div>
  );
}
