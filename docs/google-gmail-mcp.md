---
title: Gmail with an AI agent
layout: default
---

Gmail runs through the same [Google Workspace MCP](google-workspace-mcp) server as Drive and Sheets. No separate server is needed.

## Set it up

1. In your Google Cloud project, turn on the **Gmail API** (*APIs & Services*).
2. Sign in to the Workspace MCP server as the festival account. Include the compose scope only if you want the agent to write drafts or send mail.

## What agents can do

Search and read threads, draft replies, send mail when the scope allows it, and apply labels for triage. Your AI tool's MCP tool list shows the exact tool names.

## Good habits

- **Draft first.** Let the agent write drafts and have a person send anything that goes outside the team.
- **Mind volume.** A personal or staff mailbox is the wrong tool for announcements to large lists. Use a mailing-list service with unsubscribe links, so your normal mail keeps landing in inboxes.
- **Write HTML bodies.** Gmail doesn't render Markdown, so `**bold**` and `[links](…)` arrive as literal characters unless the body is converted to HTML first.

## Related

- [Google Workspace MCP](google-workspace-mcp) · [Calendar](google-calendar-mcp) · [Drive and Docs](google-drive-mcp) · [Sheets](google-sheets-mcp)
