---
title: Zoom MCP
layout: default
redirect_from:
  - /zoom-mcp-smoke-test.html
  - /zoom-mcp-smoke-test
---

An AI agent can search your Zoom meetings, pull AI summaries, transcripts and recordings, and read or create Zoom Docs through Zoom's **hosted Workspace MCP server**. It covers the same assets you see in Zoom Hub (recordings, meeting summaries, Docs, My Notes). There's no separate Hub endpoint.

## One-time setup

### 1. Create a Zoom OAuth app

1. Sign in to the [Zoom App Marketplace](https://marketplace.zoom.us/) as a developer.
2. **Develop → Build App → General app → Create**.
3. Under *Select how the app is managed*, choose **User-managed**. The app then sees only your own meetings and assets. Choose *Admin-managed* only if your account admin will install it for everyone.
4. Note the **Client ID** and **Client Secret** on *Basic Information*.
5. Add an **HTTPS redirect URL**. Zoom rejects custom schemes such as `cursor://` and often rejects `localhost`. A free request catcher such as [webhook.site](https://webhook.site) works: copy your unique URL and add it exactly to both *OAuth redirect URL* and *OAuth allow lists*.
6. Under **Scopes**, add:

   | Scope | Purpose |
   |-------|---------|
   | `meeting:read:search` | Semantic meeting search |
   | `meeting:read:assets` | AI summaries, linked docs, whiteboards |
   | `ai_companion:read:search` | Search across meetings, chat and docs |
   | `cloud_recording:read:list_user_recordings` | List cloud recordings |
   | `cloud_recording:read:content` | Transcripts and playback |
   | `docs:write:import` | Create Zoom Docs from Markdown |
   | `docs:read:export` | Read Zoom Docs and My Notes as Markdown |

7. Activate the app if your account type requires it.

### 2. Keep the credentials local

Put the client ID, client secret and redirect URL in a local `.env` file that git ignores. Never commit them or paste them into a shared doc.

### 3. Authorize once

Run a small authorize script that prints the Zoom consent link. Open it, approve the app, copy the `code` value from the redirect that lands on your request catcher, and paste it back into the script. The script saves the token locally and refreshes it when it can.

### 4. Connect your AI tool

Add a server entry that launches the MCP client with your saved token, then reload the tool. Some editors start MCP servers with a minimal `PATH`, so give the full path to `node` in the config if the server won't start.

## What agents can do

| Tool | Use |
|------|-----|
| `search_meetings` | Find meetings by topic across summaries and recaps |
| `search_zoom` | Search Team Chat and Zoom Docs |
| `get_meeting_assets` | Summaries, docs and recordings linked to a meeting |
| `recordings_list` | Cloud recordings in a date range |
| `get_recording_resource` | Transcripts, next steps and playback links |
| `get_file_content` | Export a Zoom Doc or My Notes as Markdown |
| `create_new_file_with_markdown` | Create a follow-up Zoom Doc |

For useful results, turn on **AI Companion meeting summary** (and Smart Recording if you have it) for the meetings you want to search. You must have hosted or co-hosted the meeting, or been given access to its assets. Transcripts need cloud recording.

## Test it

Ask the agent to run `search_meetings` for a recent meeting you know had a summary, then `get_meeting_assets` on the top result. You should get an AI recap with next steps. An empty result usually means the summary was off for that meeting, or your account can't see its assets. Check in Zoom Hub first.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Error **4700**, invalid redirect | The redirect sent doesn't match the app. Use the HTTPS request-catcher URL and the manual authorize step, not your editor's built-in Connect button. |
| Server shows "errored" | The token file is missing or expired. Run the authorize step again. |
| Searches return nothing | Meeting summary was off, or you don't have access to that meeting's assets. |
| Default endpoint fails | Try the US endpoint: `https://mcp-us.zoom.us/mcp/zoom/streamable` |

## Related

- [Meeting workflow](meeting-workflow): what to do with summaries after a meeting
- [Connect to Zoom MCP servers](https://developers.zoom.us/docs/mcp/servers/connect-to-zoom-mcp-servers/) (Zoom docs)
