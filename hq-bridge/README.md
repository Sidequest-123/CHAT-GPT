# CHAT-GPT HQ secure bridge

This small FastAPI service connects the static GitHub Pages interface to a separately hosted Agent Teams server.

## Why this exists

GitHub Pages cannot run Python or keep server-side secrets. The browser must not receive the Agent Teams API key or any AI provider key. This bridge stores those credentials as server environment variables and exposes only a narrow set of operations:

- `GET /health` — public service health check.
- `GET /api/hq/overview` — authenticated read-only snapshot of agents, teams, tasks and owner approvals.
- `POST /api/hq/agents/{agent_name}/task` — authenticated task submission to an existing agent.

It does not expose arbitrary URL proxying, shell commands, workspace file access, credential management, agent deletion, provider setup, or publishing actions.

## Requirements

- Python 3.11+
- A separately running Agent Teams server
- HTTPS for public deployment
- A strong random `HQ_OWNER_TOKEN`
- Agent Teams bound to a trusted network and protected with `TEAMS_API_KEY`

## Local setup

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Set environment variables from the values in `.env.example`. Do not commit a real `.env` file.
3. Run Agent Teams separately, with its API key enabled and accessible only to this bridge.
4. Start the bridge:

   ```bash
   uvicorn main:app --host 127.0.0.1 --port 8787
   ```

5. Put the bridge behind an HTTPS reverse proxy before exposing it publicly.

## Connect the website

Open CHAT-GPT HQ, choose **Command Hall**, enter the HTTPS bridge URL and the HQ owner token. The token is held only in the current browser tab; it is not written to localStorage.

The website origin is configured by `HQ_ALLOWED_ORIGINS`. Update it if you host the frontend elsewhere.

## Security notes

- Use a unique, high-entropy owner token. Do not reuse your AI provider key.
- Keep Agent Teams and this bridge off public unauthenticated interfaces.
- Keep `AGENT_TEAMS_API_KEY` and provider credentials on the server only.
- Use HTTPS, firewall rules, rate limiting and server logs.
- Review Agent Teams tool permissions before enabling agents. Its tools may have powerful capabilities depending on configuration.
- The bridge queues tasks only to agents that already exist. It does not create agents or approve sensitive actions.
- Do not enable public publishing or destructive tools without explicit owner review.

## Current status

This is an integration adapter and website UI, not a hosted AI service. It becomes live only after both the Agent Teams engine and this bridge are deployed and configured.
