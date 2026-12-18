# CHAT-GPT HQ

A mobile-friendly fantasy headquarters prototype with a pixel-art floating kingdom and an integration path to a real AI workforce.

## Website

GitHub Pages: https://sidequest-123.github.io/CHAT-GPT/

## Current website features

- Floating-island kingdom and clickable districts
- Specialist workshop with shared production, individual booths and supervisor floors
- Bot resident directory and local demo quest board
- Research and media-production areas
- **AI Command Hall** for connecting to a separately deployed Agent Teams backend
- Live agent/team/task/approval overview when the secure bridge is configured
- Direct task queueing to an existing Agent Teams agent
- Mobile-friendly navigation

## Important: demo vs live

The world map, resident simulation and local quest board are frontend demo features. They are not themselves real AI workers.

The AI Command Hall becomes live only after deploying both:
1. The Agent Teams Python server.
2. The secure FastAPI bridge in `hq-bridge/`.

GitHub Pages hosts only the frontend; it cannot run the Python AI engine or store server secrets.

## Secure Agent Teams integration

See [hq-bridge/README.md](hq-bridge/README.md) for setup.

The bridge keeps the Agent Teams API key on the server and exposes only authenticated read-only overview endpoints plus a narrow task-queue endpoint. Never put provider API keys or Agent Teams API keys in `index.html`, browser storage, or public commits.

## Upstream project and license

The integration is designed to work with [CyberTron957/agent-teams](https://github.com/CyberTron957/agent-teams). Its upstream MIT license and copyright notice must be retained when redistributing copied upstream code. This repository currently contains a separately written bridge adapter, not a vendored copy of the upstream engine.

## Roadmap

- Deploy and secure the Python bridge and Agent Teams engine
- Map live bot states to character activities in the world
- Add team/employee creation with owner approval
- Add persistent project memory and knowledge archives
- Add approval inbox, budget controls and audit history
- Add media workflows and publishing integrations behind explicit owner approval
- Replace the CSS prototype map with a richer game renderer while retaining the planned districts
