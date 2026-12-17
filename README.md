# CHAT-GPT HQ

The first mobile-friendly browser prototype for the floating-island AI headquarters concept.

## Run locally
Open `index.html` in a modern browser, or enable GitHub Pages for this repository.

## Current prototype features
- Responsive headquarters dashboard and floating-island building map
- Building inspection popups
- Employee list with local employee creation
- Task queue with local task creation and status updates
- Department overview
- Trend research and media production pipeline screens
- Provider gateway planning screen
- Owner safeguards overview
- Local browser storage for demo employees and tasks

## Important limitations
This is a frontend prototype. It does **not** yet connect to real AI providers, live web research, video generation, cloud memory, background workers, external publishing, or a server database. No provider API keys should be placed in frontend code.

## Planned architecture
- Frontend: React / Next.js and a pixel-art world renderer
- Backend: Python FastAPI
- Database: PostgreSQL
- Background jobs: Redis and a task queue
- Secure server-side provider gateway and permissions
- Media rendering pipeline and approval-based publishing

The next development stage is to turn the prototype into a structured application with a backend, authentication, persistent cloud storage, and real integrations.
