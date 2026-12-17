<!-- sdlc:auto:start adr -->
# ADR-0001: Use React 19 for Frontend

Status: Accepted  
Date: 2026-12-08

## Context and Problem Statement

Which Frontend technology does the project use? Decided in architecture v1.

## Considered Options

- React 19
- Vue
- Svelte

## Decision Outcome

Chosen option: React 19, because Approved stack. Built as a Vite SPA served from its own origin; handles the interactive feed, likes, replies and polled in-app notifications, and renders public post/profile/explore pages readable by logged-out visitors.

## Consequences

A pure SPA is weaker for SEO of public pages than server-rendering; mitigated with prerender/meta tags if needed. Stores the bearer token in the client and sends it on every API call since the API is on a separate origin.
<!-- sdlc:auto:end adr -->