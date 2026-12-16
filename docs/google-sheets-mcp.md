---
title: Sheets with an AI agent
layout: default
---

Live research data lives in **Google Sheets**, which are the source of truth. Agents read and write them through the [Google Workspace MCP](google-workspace-mcp) server.

## Sheet registry

Canonical links live in [sheets-registry.json](https://github.com/cPALSs/festival/blob/main/assets/sheets-registry.json), so an agent can find each sheet without searching Drive.

| Dataset | Spreadsheet |
|---------|-------------|
| LNY market landscape | [Open in Google Sheets](https://docs.google.com/spreadsheets/d/1IB6beiKHC9R05r2o0imkh8MX_2u-qmhlVxTV3pxibs0/edit?usp=drive_link) |
| Autumn market landscape | [Open in Google Sheets](https://docs.google.com/spreadsheets/d/1Va0oCv09nyW98-JnWL9DuYYTsXG35cxjf_WqBZsySrA/edit?usp=drive_link) |

## Suggested Shared Drive layout

```
Festival Network/
  Research/       ← market landscape and market analyses
  Calendars/      ← season roll-ups and scheduling
  Graphs/         ← ecosystem relationships
  Operations/     ← steering trackers
```

Keep research in **Research**, not Marketing: a market landscape is planning data, not outbound collateral.

## Good habits

- Read the live sheet each time rather than keeping a local copy.
- Inserting or deleting rows mid-sheet isn't an MCP tool yet. Use a short Sheets API script with the same signed-in token.
- Column meanings: [LNY schema](https://github.com/cPALSs/festival/blob/main/assets/lny/research/market-landscape-schema.md) · [Autumn schema](https://github.com/cPALSs/festival/blob/main/assets/autumn/research/market-landscape-schema.md).

## Related

- [Google Workspace MCP](google-workspace-mcp) · [Drive and Docs](google-drive-mcp) · [Plan with AI](plan-with-ai)
