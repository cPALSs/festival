---
title: Drive and Docs with an AI agent
layout: default
---

Drive and Docs run through the same [Google Workspace MCP](google-workspace-mcp) server as Sheets and Gmail.

## Keep festival files in the festival's Drive

Each festival keeps its live Docs and Sheets (sponsorship packet, budget, vendor quotes, staff directory) in its own Shared Drive. This public site holds only methods, templates and an [index of Drive registries](https://github.com/cPALSs/festival/blob/main/assets/drive-registry.json). A **Drive registry** is a small JSON file in each festival's project folder that lists the IDs of its key Docs and Sheets, so scripts and agents can find them without searching.

## Reusable templates

The [festival repository](https://github.com/cPALSs/festival) has templates any organizer can copy into Drive: a cash sponsorship packet, sponsorship PDF settings, a media sponsor brief, online sponsorship and crowdfunding, a post-event sponsor report and a post-event metrics inventory.

## Working rules

- **The Google Doc is the source of truth** for live copy such as a sponsorship packet. Edit there, then export the PDF.
- **Don't upload raw Markdown** with the `text/markdown` type and call it done. It imports as plain formatting. Convert it, then apply your Doc theme.
- **Watch for Markdown traps on import:**
  - A pair of `~` becomes strikethrough. Write "about 2,000" instead of "~2,000".
  - `*` and `_` inside words can turn into italics or bold.
  - Tables import with cramped columns. Fix column widths after every sync.

## Related

- [Google Workspace MCP](google-workspace-mcp) · [Gmail](google-gmail-mcp) · [Calendar](google-calendar-mcp) · [Sheets](google-sheets-mcp)
