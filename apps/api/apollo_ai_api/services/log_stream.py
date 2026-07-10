"""Log stream manager for broadcasting agent execution events over WebSocket.

The ``LogStreamManager`` singleton is the central hub:
  - Agent execution code calls ``publish()`` to broadcast a log event.
  - Each WebSocket connection calls ``subscribe()`` to get an ``asyncio.Queue``.
  - A background goroutine reads from the queue and forwards to the client.

When no real execution REST endpoints are wired yet, ``create_mock_execution()``
simulates a full pipeline so the frontend can demonstrate live streaming.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

logger = logging.getLogger(__name__)


# ── Event type ──────────────────────────────────────────────────────────────


class LogEvent:
    """A single structured log entry published during agent execution."""

    def __init__(
        self,
        message: str,
        level: str = "info",
        run_id: str | None = None,
        agent_role: str | None = None,
        payload: dict[str, Any] | None = None,
    ) -> None:
        self.id = str(uuid4())
        self.run_id = run_id
        self.agent_role = agent_role
        self.level = level
        self.message = message
        self.payload = payload or {}
        self.timestamp = datetime.now(UTC).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "run_id": self.run_id,
            "agent_role": self.agent_role,
            "level": self.level,
            "message": self.message,
            "payload": self.payload,
            "timestamp": self.timestamp,
        }


# ── Stream manager ──────────────────────────────────────────────────────────


class LogStreamManager:
    """Fan-out hub that delivers log events to all connected WebSocket clients.

    Usage (publisher side — agent execution code)::

        await log_stream_manager.publish(LogEvent(
            message="Analyzing requirements…",
            level="info",
            run_id=run.id,
            agent_role="product_manager",
        ))

    Usage (subscriber side — WebSocket route)::

        sub_id, queue = log_stream_manager.subscribe(run_id=optional_run_id)
        # … read from queue and forward to the WebSocket …
        log_stream_manager.unsubscribe(sub_id)
    """

    def __init__(self) -> None:
        # subscriber_id -> (queue, scope_run_id_or_None)
        self._subscribers: dict[str, tuple[asyncio.Queue, str | None]] = {}

    # ── subscriber API ──────────────────────────────────────────────────

    def subscribe(self, run_id: str | None = None) -> tuple[str, asyncio.Queue]:
        """Register a new subscriber and return *(subscriber_id, queue)*.

        When *run_id* is provided the subscriber only receives events whose
        ``run_id`` matches.  A *run_id* of ``None`` (the default) receives
        every published event.
        """
        sub_id = str(uuid4())
        queue: asyncio.Queue = asyncio.Queue(maxsize=1024)
        self._subscribers[sub_id] = (queue, run_id)
        return sub_id, queue

    def unsubscribe(self, sub_id: str) -> None:
        """Remove a subscriber by its id."""
        self._subscribers.pop(sub_id, None)

    # ── publisher API ───────────────────────────────────────────────────

    async def publish(self, event: LogEvent) -> None:
        """Deliver *event* to every matching subscriber."""
        payload = event.to_dict()

        dead: list[str] = []
        for sub_id, (queue, scope) in self._subscribers.items():
            # Scoped subscribers only see events for their run.
            if scope is not None and event.run_id != scope:
                continue
            try:
                queue.put_nowait(payload)
            except asyncio.QueueFull:
                dead.append(sub_id)

        for sub_id in dead:
            self.unsubscribe(sub_id)

    @property
    def subscriber_count(self) -> int:
        return len(self._subscribers)


# Module-level singleton (imported by WebSocket route and agent code).
log_stream_manager = LogStreamManager()


# ── Mock execution generator ────────────────────────────────────────────────
# Simulates a full multi-agent pipeline for demo / development.
# Delete or gate behind ``settings.app_env == "development"`` when real
# REST orchestration endpoints are wired.

_MOCK_AGENTS: list[dict[str, str]] = [
    {"role": "product_manager", "name": "Product Manager"},
    {"role": "architect", "name": "Architect"},
    {"role": "backend_engineer", "name": "Backend Engineer"},
    {"role": "frontend_engineer", "name": "Frontend Engineer"},
    {"role": "qa_engineer", "name": "QA Engineer"},
    {"role": "security_engineer", "name": "Security Engineer"},
    {"role": "devops_engineer", "name": "DevOps Engineer"},
]

_MOCK_EXECUTION_STEPS: dict[str, list[tuple[str, str]]] = {
    "product_manager": [
        ("info", "Analyzing objective: Implement user authentication workflow"),
        ("info", "Researching user stories for authentication flows"),
        ("info", "Defining acceptance criteria — 8 scenarios identified"),
        ("success", "Acceptance criteria reviewed and approved"),
        ("info", "Documenting edge cases: password reset, account lockout, MFA setup"),
        ("info", "Identifying delivery risks — 3 items flagged"),
        ("success", "Product scope finalized"),
    ],
    "architect": [
        ("info", "Reviewing product requirements for authentication system"),
        ("info", "Evaluating architecture options: monolithic vs modular design"),
        ("info", "Defining service boundaries — 4 domains identified"),
        ("info", "Selecting technology stack for auth service"),
        ("success", "System design approved: modular auth service with JWT + OAuth2"),
        ("info", "Documenting data flow diagrams"),
        ("success", "Architecture specification complete"),
    ],
    "backend_engineer": [
        ("info", "Setting up FastAPI auth endpoints"),
        ("info", "Implementing user registration with email verification"),
        ("info", "Adding password hashing with bcrypt"),
        ("info", "Implementing JWT token generation and validation"),
        ("info", "Creating database migrations for user schema"),
        ("success", "Authentication API endpoints implemented"),
        ("info", "Adding rate limiting and brute force protection"),
        ("success", "Backend implementation complete"),
    ],
    "frontend_engineer": [
        ("info", "Scaffolding login and registration pages"),
        ("info", "Implementing form validation with React Hook Form"),
        ("info", "Adding JWT token storage and axios interceptors"),
        ("info", "Building password reset flow UI"),
        ("info", "Implementing protected route components"),
        ("success", "Authentication UI implemented and integrated"),
        ("info", "Adding loading states and error handling"),
        ("success", "Frontend implementation complete"),
    ],
    "qa_engineer": [
        ("info", "Reviewing authentication acceptance criteria"),
        ("info", "Writing test plan for user registration flows"),
        ("info", "Creating regression test suite for auth endpoints"),
        ("info", "Testing edge cases: expired tokens, invalid credentials"),
        ("success", "All critical tests pass — 42 scenarios verified"),
        ("info", "Running security-focused test scenarios"),
        ("success", "QA validation complete"),
    ],
    "security_engineer": [
        ("info", "Performing threat modeling on authentication system"),
        ("info", "Reviewing JWT implementation for common vulnerabilities"),
        ("info", "Checking for OWASP Top 10 compliance"),
        ("info", "Auditing password policies and session management"),
        ("success", "Security review passed — no critical findings"),
        ("info", "Generating security report"),
        ("success", "Security assessment complete"),
    ],
    "devops_engineer": [
        ("info", "Preparing deployment configuration for auth service"),
        ("info", "Setting up environment variables and secrets management"),
        ("info", "Configuring CI/CD pipeline for automated deployment"),
        ("info", "Setting up monitoring and alerting for auth endpoints"),
        ("success", "Deployment pipeline configured and tested"),
        ("info", "Documenting rollback procedures"),
        ("success", "DevOps setup complete"),
    ],
}


async def create_mock_execution() -> None:
    """Publish a full mock agent pipeline through ``log_stream_manager``."""
    run_id = str(uuid4())

    await log_stream_manager.publish(LogEvent(
        message="Mock pipeline started — executing 7 agents sequentially",
        level="info",
        run_id=run_id,
        payload={"step": "pipeline_start"},
    ))
    await asyncio.sleep(0.5)

    for agent in _MOCK_AGENTS:
        role = agent["role"]
        name = agent["name"]
        steps = _MOCK_EXECUTION_STEPS[role]

        await log_stream_manager.publish(LogEvent(
            message=f"Starting execution: {name}",
            level="info",
            run_id=run_id,
            agent_role=role,
            payload={"step": "agent_start", "agent_name": name},
        ))
        await asyncio.sleep(0.6)

        for level, msg in steps:
            await log_stream_manager.publish(LogEvent(
                message=msg,
                level=level,
                run_id=run_id,
                agent_role=role,
                payload={"step": "agent_progress", "agent_name": name},
            ))
            await asyncio.sleep(0.3)

        await log_stream_manager.publish(LogEvent(
            message=f"{name} execution complete",
            level="success",
            run_id=run_id,
            agent_role=role,
            payload={"step": "agent_complete", "agent_name": name},
        ))
        await asyncio.sleep(0.2)

    await log_stream_manager.publish(LogEvent(
        message="Mock pipeline finished — all agents completed",
        level="success",
        run_id=run_id,
        payload={"step": "pipeline_complete"},
    ))
