---
title: Google Workspace MCP
layout: default
---

An AI agent can read and update your festival's Google Drive, Docs, Sheets, Slides, Gmail and Calendar through an **MCP server** (Model Context Protocol). We use the open-source [workspace-mcp](https://github.com/taylorwilsdon/google_workspace_mcp) server, run locally on the organizer's own computer, so the agent works with the same files and permissions the organizer already has.

We run it locally rather than through Google's hosted MCP endpoints, which in our testing often refused data requests even after sign-in succeeded.

## What you need

- A Google account for the festival (a shared organization account works better than a personal one).
- A **Google Cloud project** the festival controls.
- [uv](https://github.com/astral-sh/uv), which runs the server.
- An AI tool that supports MCP servers, such as Cursor or Claude Code.

## Set it up

1. **Create a Google Cloud project** for the festival, or reuse one you already have.
2. **Turn on the APIs** you plan to use, under *APIs & Services*: Drive, Docs, Sheets, Slides, Gmail, Calendar, and People if you want contacts. The regular product APIs are all you need. The hosted `*mcp.googleapis.com` services are not required.
3. **Create an OAuth client** of type *Web application*, and add the server's local callback as a redirect URI (for example `http://localhost:8000/oauth2callback`). Download the client JSON and keep it outside any git repository.
4. **Add the server to your AI tool's MCP config**, pointing it at a small launcher script that sets the client file, the account and the port. Give each Google account its own server entry and its own port, so tokens never mix.
5. **Make the first tool call.** A browser window opens for Google consent. Approve it as the festival account. The token is stored on your computer and refreshed automatically.

workspace-mcp has tool tiers (`core`, `extended`, `complete`). `extended` covers everyday festival work.

## Good habits

- **Read the live file, don't copy it.** Agents should read the current Sheet or Doc each time instead of keeping their own copy that goes stale.
- **Fall back to the API for gaps.** Some edits, such as inserting or deleting rows in the middle of a sheet, aren't MCP tools yet. A short script calling the Sheets API with the same signed-in token handles those.
- **Keep credentials local.** Client secrets and tokens never go in a repository, a shared doc or a chat.
- **Format after import.** When an agent turns Markdown into a Google Doc, apply your Doc theme and fix table widths afterward. Native import leaves tables cramped.

## Related

- [Gmail](google-gmail-mcp) · [Calendar](google-calendar-mcp) · [Drive and Docs](google-drive-mcp) · [Sheets](google-sheets-mcp)
- [Zoom MCP](zoom-mcp) for meeting summaries and transcripts
