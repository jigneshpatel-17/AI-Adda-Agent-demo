# Agent Example

A multi-agent assistant built on [Agno](https://docs.agno.com) + FastAPI, reachable from **Google Chat**. A coordinator **team** routes each message to the right agent and remembers context per user.

| Agent | Does | Auth |
|-------|------|------|
| **Web** | Web search (DuckDuckGo) | – |
| **Sheets** | Log / read / remove daily updates in a "Time Sheet" | Service account |
| **Calendar** | Create / list / update / delete events | OAuth (user) |

The team has **memory**: session history per Chat space + long-term facts per user.

## Architecture

![Architecture](src/image.svg)

The team coordinator reads the request, delegates to one or more member agents, then merges their replies. Session history and per-user memories persist in SQLite.

## Structure

```
agent-backend/
├── app.py              # entrypoint: AgentOS + Google Chat webhook
├── config.py           # paths, model id, sheet/calendar ids
├── agents/             # web / sheets / calendar agents
├── team/               # coordinator team (+ memory)
├── tools/              # web / sheets / calendar toolkits
├── prompts/            # roles + instructions (edit behavior here)
└── gchat/              # /googlechat webhook + markdown→Chat formatting
```

Secrets and the DB live at the repo root: `.env`, `service.json`, `credentials.json`, `token.json`, `tmp/agents.db`.

## Setup

### 1. Install

```bash
uv sync
uv pip install google-genai google-api-python-client google-auth-httplib2 google-auth-oauthlib python-dotenv
```

Requires Python ≥ 3.14.

### 2. Gemini API key

Create `.env` at the repo root:

```
GOOGLE_API_KEY=your_key_here
```

Get one at https://ai.google.dev/gemini-api/docs/api-key.

### 3. Google Sheets (service account)

1. GCP Console → enable **Google Sheets API**.
2. Create a **service account** → add a **JSON key** → save as `service.json` at the repo root.
3. **Share the sheet** with the service-account email (`...@<project>.iam.gserviceaccount.com`) as **Editor**.
4. Set `UPDATES_SHEET_ID` in `config.py` to your sheet ID.

### 4. Google Calendar (OAuth)

> Service accounts can't write to a Workspace user's calendar (org-blocked), so Calendar uses OAuth.

1. GCP Console → enable **Google Calendar API**.
2. Create an **OAuth client ID** → type **Desktop app** → download as `credentials.json` at the repo root.
3. Set `CALENDAR_ID` in `config.py` to the target calendar (usually your email).
4. First run opens a browser once; sign in + approve → `token.json` is cached.

## Run

```bash
cd agent-backend
python app.py            # serves http://localhost:7777
```

Run **from inside `agent-backend/`** (imports + reload assume that working dir).

- API + UI: `http://localhost:7777`
- Google Chat webhook: `POST /googlechat`

## Connect Google Chat

1. Expose the server: `ngrok http 7777` → copy the HTTPS URL.
2. GCP Console → **Google Chat API → Configuration**:
   - Connection: **HTTP endpoint URL** = `https://<ngrok>.ngrok-free.app/googlechat`
   - Enable *Receive 1:1 messages* and *Join spaces*.
   - Add your email under **Visibility**, save.
3. In Google Chat → **New chat** → search the app name → message it.

> ngrok's free URL changes on restart — re-paste it in the Chat config each time.

### Slash command (/reset)

Register a slash command so users can clear their history from the `/` menu:

GCP Console → **Google Chat API → Configuration → Commands → Add a command**:

- **Name**: `/reset`
- **Command ID**: `1` (must match `_RESET_COMMAND_ID` in `gchat/router.py`)
- **Type**: **Slash command**

## Memory & reset

The team remembers per Google Chat space (session history) and per user (long-term facts), stored in `tmp/agents.db`.

To clear it, send any of these in the DM — wipes **only** that space's conversation and the sender's memories:

- `/reset` (slash command, if registered)
- `reset`, `/clear`, or `clear my history` (typed)

> This clears the bot's memory, not the visual chat bubbles — Google Chat has no "clear conversation" for app DMs.

## Agent UI (optional)

```bash
npx create-agent-ui@latest
cd agent-ui && npm run dev
```

Point it at `http://localhost:7777`.

## Try it

In Google Chat (or the UI):

- `log update: shipped the auth fix` → Sheets
- `what's on my calendar tomorrow?` → Calendar
- `create a meeting with a@b.com tomorrow 4pm` → Calendar
- `search latest Gemini news` → Web