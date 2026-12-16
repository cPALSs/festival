---
title: Meeting workflow
layout: default
redirect_from:
  - /zapier-deprecation.html
  - /zapier-deprecation
---

Our committee meets weekly on Zoom. Instead of copying every AI summary into a notes app, we leave summaries, transcripts and recordings in Zoom and pull them on demand with the [Zoom MCP](zoom-mcp). Only the decisions and open tasks move into the places people actually work.

## After a meeting

1. **Update the tracker.** Read the summary and next steps, and move each action item onto the committee's task tracker with an owner.
2. **Update the next agenda.** If a task on the upcoming agenda moved, refresh the agenda so the next meeting starts from the current state.
3. **Write a note only when it earns one.** Save a separate meeting note when the meeting produced decisions worth re-reading later, or when you need a living checklist. Skip it when the summary plus the tracker update is enough.
4. **Pull anything else on demand.** Ask the agent to search Zoom for any other call (`search_meetings`, then `get_meeting_assets` or `get_recording_resource`).

Formal **minutes** for a board meeting are their own step, written after the meeting is held. Refreshing the next agenda is part of the regular follow-up.

## Before a meeting

- Update the agenda from the tracker and anything that came in since the last meeting.
- Keep money and sponsor checklists in that season's folder, next to the work they track.

## Where things live

| Content | Home |
|---------|------|
| AI summary, transcript, recording | Zoom (pulled through MCP) |
| Action items | The committee task tracker |
| Decisions worth re-reading | A short meeting note |
| Finance and sponsor checklists | The season's folder |
| Research tables | Google Sheets |
| Official documents | Google Drive |

## Why we stopped exporting to a notes app

We used to run a Zapier automation that copied every Zoom summary into Notion. Most pages were never opened again, the copies drifted from what people actually did, and it was one more subscription. Pulling from Zoom on demand gives the same summaries with nothing to maintain.

If you're making the same switch:

1. Set up the [Zoom MCP](zoom-mcp) and test that it returns a recent summary.
2. Turn off the automation that writes meeting summaries to your notes app, and any CSV export that goes with it.
3. Move anything still in use (open checklists, decisions) to its new home, then cancel the notes-app plan once you no longer need the old pages.
