"""Narrow, authenticated bridge between the CHAT-GPT HQ website and Agent Teams.

The browser only talks to this bridge. Agent Teams credentials stay in server
environment variables and are never returned to the browser.
"""
import hmac
import os
from typing import Any

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

HQ_OWNER_TOKEN = os.environ.get("HQ_OWNER_TOKEN", "")
AGENT_TEAMS_URL = os.environ.get("AGENT_TEAMS_URL", "").rstrip("/")
AGENT_TEAMS_API_KEY = os.environ.get("AGENT_TEAMS_API_KEY", "")
ALLOWED_ORIGINS = [
    item.strip()
    for item in os.environ.get(
        "HQ_ALLOWED_ORIGINS",
        "https://sidequest-123.github.io"
    ).split(",")
    if item.strip()
]

app = FastAPI(title="CHAT-GPT HQ Bridge", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


def require_owner(authorization: str | None = Header(default=None)) -> None:
    if not HQ_OWNER_TOKEN:
        raise HTTPException(status_code=503, detail="HQ_OWNER_TOKEN is not configured")
    supplied = ""
    if authorization and authorization.lower().startswith("bearer "):
        supplied = authorization[7:].strip()
    if not supplied or not hmac.compare_digest(supplied, HQ_OWNER_TOKEN):
        raise HTTPException(status_code=401, detail="Owner authentication required")


def upstream_headers() -> dict[str, str]:
    if not AGENT_TEAMS_URL:
        raise HTTPException(status_code=503, detail="AGENT_TEAMS_URL is not configured")
    headers = {"Accept": "application/json"}
    if AGENT_TEAMS_API_KEY:
        headers["X-API-Key"] = AGENT_TEAMS_API_KEY
    return headers


async def upstream(path: str) -> dict[str, Any]:
    url = AGENT_TEAMS_URL + path
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, headers=upstream_headers())
            response.raise_for_status()
            return response.json()
    except HTTPException:
        raise
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Agent Teams returned HTTP {exc.response.status_code}") from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not reach Agent Teams server") from exc


@app.get("/health")
async def health():
    return {"status": "ok", "service": "chat-gpt-hq-bridge"}


@app.get("/api/hq/overview")
async def overview(_: None = Depends(require_owner)):
    # Keep this bridge read-only except for the explicit task-queue route below.
    import asyncio

    agents, teams, tasks, approvals = await asyncio.gather(
        upstream("/agents"),
        upstream("/teams"),
        upstream("/tasks?limit=100"),
        upstream("/approvals"),
    )
    agent_map = agents.get("agents", {})
    shaped_agents = []
    if isinstance(agent_map, dict):
        for name, config in agent_map.items():
            shaped_agents.append({
                "name": name,
                "agent_name": name,
                "config": config if isinstance(config, dict) else {},
                "state": "registered",
            })
    return {
        "agents": shaped_agents,
        "teams": teams.get("teams", []),
        "tasks": tasks.get("tasks", []),
        "approvals": approvals.get("approvals", []),
    }


class TaskRequest(BaseModel):
    payload: str = Field(min_length=1, max_length=12000)


@app.post("/api/hq/agents/{agent_name}/task")
async def queue_agent_task(
    agent_name: str,
    task: TaskRequest,
    _: None = Depends(require_owner),
):
    if not AGENT_TEAMS_URL:
        raise HTTPException(status_code=503, detail="AGENT_TEAMS_URL is not configured")
    url = f"{AGENT_TEAMS_URL}/agent/{agent_name}/task"
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                url,
                headers={**upstream_headers(), "Content-Type": "application/json"},
                json={"from_agent": "CHAT-GPT HQ owner", "payload": task.payload},
            )
            response.raise_for_status()
            return response.json()
    except HTTPException:
        raise
    except httpx.HTTPStatusError as exc:
        detail = "Agent Teams rejected the task"
        try:
            detail = exc.response.json().get("error", detail)
        except ValueError:
            pass
        raise HTTPException(status_code=exc.response.status_code, detail=detail) from exc
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not queue task on Agent Teams") from exc
