import type { SlotTheme } from "./types";

export const slotTheme: SlotTheme = {
  "AuthForm": {
    "error": "text-sm text-red-600",
    "field": "flex flex-col gap-2",
    "form": "flex flex-col gap-5",
    "input": "h-11 w-full rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:border-[var(--brand-accent)]",
    "label": "text-xs uppercase tracking-widest text-[var(--brand-fg-muted)]",
    "link": "rounded-[var(--brand-radius)] text-sm text-[var(--brand-accent)] underline underline-offset-4 hover:opacity-80 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)]",
    "notice": "mt-4 text-xs leading-relaxed text-[var(--brand-fg-muted)]",
    "root": "mx-auto w-full max-w-md rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-surface)] p-8 text-[var(--brand-fg)] font-[family-name:var(--brand-font-body)]",
    "sso": "mt-6 flex flex-col gap-3 border-t border-[var(--brand-border)] pt-6",
    "ssoButton": "inline-flex h-11 w-full items-center justify-center gap-2 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-4 text-sm text-[var(--brand-fg)] hover:border-[var(--brand-accent)] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)]",
    "submit": "inline-flex h-11 w-full items-center justify-center rounded-[var(--brand-radius)] bg-[var(--brand-accent)] px-4 text-sm font-medium tracking-wide text-[var(--brand-bg)] hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:ring-offset-2 focus-visible:ring-offset-[var(--brand-surface)]",
    "title": "mb-6 text-3xl text-[var(--brand-primary)] font-[family-name:var(--brand-font-heading)]"
  },
  "DataForm": {
    "actions": "flex items-center justify-end gap-3 border-t border-[var(--brand-border)] pt-6",
    "checkbox": "h-4 w-4 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] accent-[var(--brand-accent)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)]",
    "error": "text-sm text-red-600",
    "field": "flex flex-col gap-2",
    "input": "h-11 w-full rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:border-[var(--brand-accent)]",
    "label": "text-xs uppercase tracking-widest text-[var(--brand-fg-muted)]",
    "notice": "text-xs leading-relaxed text-[var(--brand-fg-muted)]",
    "root": "flex w-full flex-col gap-6 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-surface)] p-8 text-[var(--brand-fg)] font-[family-name:var(--brand-font-body)]",
    "select": "h-11 w-full rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:border-[var(--brand-accent)]",
    "submit": "inline-flex h-11 items-center justify-center rounded-[var(--brand-radius)] bg-[var(--brand-accent)] px-6 text-sm font-medium tracking-wide text-[var(--brand-bg)] hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:ring-offset-2 focus-visible:ring-offset-[var(--brand-surface)]",
    "textarea": "min-h-28 w-full rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 py-2 text-sm text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:border-[var(--brand-accent)]"
  },
  "DataList": {
    "action": "inline-flex h-9 items-center justify-center rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] hover:border-[var(--brand-accent)] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)]",
    "badge": "inline-flex items-center rounded-[var(--brand-radius)] border border-[var(--brand-accent)] px-2 py-0.5 text-xs tracking-wide text-[var(--brand-accent)]",
    "empty": "px-6 py-16 text-center text-sm text-[var(--brand-fg-muted)]",
    "error": "px-6 py-10 text-center text-sm text-red-600",
    "image": "h-12 w-12 shrink-0 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] object-cover",
    "item": "flex items-center gap-4 px-6 py-5 transition-colors hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-[var(--brand-accent)]",
    "itemMeta": "ml-auto text-xs uppercase tracking-widest text-[var(--brand-fg-muted)]",
    "itemSubtitle": "text-sm text-[var(--brand-fg-muted)]",
    "itemTitle": "text-base text-[var(--brand-primary)] font-[family-name:var(--brand-font-heading)]",
    "list": "divide-y divide-[var(--brand-border)]",
    "root": "w-full overflow-hidden rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-surface)] text-[var(--brand-fg)] font-[family-name:var(--brand-font-body)]",
    "search": "h-10 w-full max-w-xs rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:border-[var(--brand-accent)]",
    "skeleton": "h-12 w-full animate-pulse rounded-[var(--brand-radius)] bg-[var(--brand-hover)]"
  },
  "DataTable": {
    "cell": "px-6 py-4 align-middle text-[var(--brand-fg)]",
    "empty": "px-6 py-16 text-center text-sm text-[var(--brand-fg-muted)]",
    "error": "px-6 py-10 text-center text-sm text-red-600",
    "filter": "h-10 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] hover:border-[var(--brand-accent)] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)]",
    "head": "border-b border-[var(--brand-border)] bg-[var(--brand-bg)]",
    "headCell": "px-6 py-3 text-left text-xs uppercase tracking-widest text-[var(--brand-fg-muted)] font-medium",
    "pageButton": "inline-flex h-9 min-w-9 items-center justify-center rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] hover:border-[var(--brand-accent)] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] disabled:opacity-40",
    "pagination": "flex items-center justify-end gap-2 border-t border-[var(--brand-border)] px-6 py-4",
    "root": "w-full rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-surface)] text-[var(--brand-fg)] font-[family-name:var(--brand-font-body)] overflow-hidden",
    "row": "border-b border-[var(--brand-border)] transition-colors hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-[var(--brand-accent)]",
    "search": "h-10 w-full max-w-xs rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] px-3 text-sm text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] hover:border-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-accent)] focus-visible:border-[var(--brand-accent)]",
    "skeleton": "h-4 w-full animate-pulse rounded-[var(--brand-radius)] bg-[var(--brand-hover)]",
    "table": "w-full border-collapse text-sm",
    "toolbar": "flex flex-wrap items-center justify-between gap-4 border-b border-[var(--brand-border)] px-6 py-4"
  }
};
