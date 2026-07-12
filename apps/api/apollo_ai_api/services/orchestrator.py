"""Agent pipeline orchestrator.

Replaces the mock execution with real agent coordination:
- Creates and persists ``AgentRun`` and ``AgentLog`` records.
- Runs every registered agent in sequence.
- Streams each step through ``log_stream_manager`` for live WebSocket delivery.
"""

from __future__ import annotations

import asyncio
import logging
from uuid import UUID

from sqlalchemy.orm import Session

from apollo_ai_api.agents import (
    AgentContext,
    AgentResult,
    ArchitectAgent,
    BackendEngineerAgent,
    DevOpsEngineerAgent,
    FrontendEngineerAgent,
    ProductManagerAgent,
    QAEngineerAgent,
    SecurityEngineerAgent,
)
from apollo_ai_api.db.session import SessionLocal
from apollo_ai_api.models import AgentLog, AgentRun
from apollo_ai_api.services.log_stream import LogEvent, log_stream_manager

logger = logging.getLogger(__name__)

# Execution order for a full pipeline run.
_PIPELINE_STEPS: list[tuple[str, object]] = [
    ("product_manager", ProductManagerAgent()),
    ("architect", ArchitectAgent()),
    ("backend_engineer", BackendEngineerAgent()),
    ("frontend_engineer", FrontendEngineerAgent()),
    ("qa_engineer", QAEngineerAgent()),
    ("security_engineer", SecurityEngineerAgent()),
    ("devops_engineer", DevOpsEngineerAgent()),
]


# ── Public API ─────────────────────────────────────────────────────────────────


def start_pipeline(run_id: UUID, workspace_id: UUID, objective: str) -> asyncio.Task[None]:
    """Schedule a full pipeline execution as a background ``asyncio.Task``.

    Returns the task handle so callers can ``await`` it in tests.
    """
    return asyncio.ensure_future(_execute_pipeline(run_id, workspace_id, objective))


# ── Background execution ───────────────────────────────────────────────────────


async def _execute_pipeline(run_id: UUID, workspace_id: UUID, objective: str) -> None:
    """Execute all agents in sequence, persisting results and streaming logs."""
    db: Session = SessionLocal()
    try:
        run = db.get(AgentRun, run_id)
        if run is None:
            logger.error("Run %s not found in database — aborting pipeline", run_id)
            return

        run.status = "running"
        db.commit()

        await _publish(
            run_id, None, "info",
            "Pipeline started — executing 7 agents sequentially",
            {"step": "pipeline_start"},
        )

        summaries: list[str] = []
        artifacts: dict[str, str] = {}

        for role, agent in _PIPELINE_STEPS:
            _run_agent(db, run_id, workspace_id, objective, role, agent, summaries, artifacts)

        run.status = "completed"
        run.result = {
            "summary": "\n".join(summaries),
            "artifacts": artifacts,
        }
        db.commit()

        await _publish(
            run_id, None, "success",
            "Pipeline finished — all agents completed",
            {"step": "pipeline_complete"},
        )

    except Exception:
        logger.exception("Pipeline execution failed for run %s", run_id)
        try:
            run = db.get(AgentRun, run_id)
            if run is not None:
                run.status = "failed"
                db.commit()
        except Exception:
            logger.exception("Failed to mark run %s as failed", run_id)
        await _publish(
            run_id, None, "error",
            "Pipeline execution failed",
            {"step": "pipeline_failed"},
        )
    finally:
        db.close()


def _run_agent(
    db: Session,
    run_id: UUID,
    workspace_id: UUID,
    objective: str,
    role: str,
    agent: object,
    summaries: list[str],
    artifacts: dict[str, str],
) -> None:
    """Execute a single agent synchronously, persisting its output.

    This runs inside the background task's event loop but is intentionally
    synchronous — agent execution is CPU-bound / I/O-light SQLAlchemy work.
    """
    name = agent.display_name  # type: ignore[union-attr]

    log = AgentLog(
        run_id=run_id,
        level="info",
        message=f"Starting execution: {name}",
        payload={"step": "agent_start", "agent_name": name, "role": role},
    )
    db.add(log)
    db.commit()

    _schedule_publish_nowait(
        run_id, role, "info",
        f"Starting execution: {name}",
        {"step": "agent_start", "agent_name": name},
    )

    try:
        context = AgentContext(
            workspace_id=workspace_id,
            objective=objective,
        )
        result: AgentResult = agent.run(context)  # type: ignore[union-attr]

        summaries.append(f"{name}: {result.summary}")
        artifacts[role] = "\n\n".join(f"{k}: {v}" for k, v in result.artifacts.items())

        log = AgentLog(
            run_id=run_id,
            level="success",
            message=f"{name} completed — {result.summary}",
            payload={"step": "agent_complete", "agent_name": name, "role": role},
        )
        db.add(log)
        db.commit()

        _schedule_publish_nowait(
            run_id, role, "success",
            f"{name} completed — {result.summary}",
            {"step": "agent_complete", "agent_name": name},
        )

        for step in result.next_steps:
            log = AgentLog(
                run_id=run_id,
                level="info",
                message=f"Next step: {step}",
                payload={"step": "agent_progress", "agent_name": name, "role": role},
            )
            db.add(log)
            db.commit()

            _schedule_publish_nowait(
                run_id, role, "info",
                f"Next step: {step}",
                {"step": "agent_progress", "agent_name": name},
            )

    except Exception as exc:
        logger.exception("Agent %s failed for run %s", role, run_id)
        log = AgentLog(
            run_id=run_id,
            level="error",
            message=f"{name} failed: {exc}",
            payload={"step": "agent_failed", "agent_name": name, "role": role},
        )
        db.add(log)
        db.commit()

        _schedule_publish_nowait(
            run_id, role, "error",
            f"{name} failed: {exc}",
            {"step": "agent_failed", "agent_name": name},
        )
        raise


# ── Helpers ────────────────────────────────────────────────────────────────────


async def _publish(
    run_id: UUID,
    agent_role: str | None,
    level: str,
    message: str,
    payload: dict,
) -> None:
    """Publish a log event to the WebSocket stream."""
    await log_stream_manager.publish(
        LogEvent(
            message=message,
            level=level,
            run_id=str(run_id),
            agent_role=agent_role,
            payload=payload,
        )
    )


def _schedule_publish_nowait(
    run_id: UUID,
    agent_role: str | None,
    level: str,
    message: str,
    payload: dict,
) -> None:
    """Fire-and-forget publish — safe to call from synchronous code."""
    asyncio.ensure_future(_publish(run_id, agent_role, level, message, payload))
