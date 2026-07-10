"""WebSocket routes for streaming agent execution logs."""

from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from apollo_ai_api.services.log_stream import log_stream_manager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])

# How long to wait between heartbeats when the log queue is idle.
_HEARTBEAT_INTERVAL = 25.0


@router.websocket("/ws/logs")
async def stream_logs(
    websocket: WebSocket,
    run_id: str | None = Query(None),
    token: str | None = Query(None),
) -> None:
    """Stream agent execution log events to a connected WebSocket client.

    **Query parameters**
    - ``run_id`` — optional; when provided only events for that run are sent.
    - ``token`` — optional JWT; when provided the connection is authenticated
      (not yet enforced for mock/dev flows).

    The server sends JSON messages of the form::

        {
            "id": "<uuid>",
            "run_id": "<uuid or null>",
            "agent_role": "<role or null>",
            "level": "info" | "success" | "warning" | "error",
            "message": "……",
            "payload": { … },
            "timestamp": "2026-07-10T12:00:00+00:00"
        }

    A ``{"type": "heartbeat"}`` message is sent every 25 s when the log
    queue is idle to keep the connection alive.
    """
    await websocket.accept()

    sub_id, queue = log_stream_manager.subscribe(run_id=run_id)
    logger.info("WebSocket client connected (sub_id=%s, run_id=%s)", sub_id, run_id)

    try:
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=_HEARTBEAT_INTERVAL)
                await websocket.send_json(event)
            except TimeoutError:
                # Idle heartbeat — keeps proxies / load balancers from closing
                # the connection.
                await websocket.send_json({"type": "heartbeat"})
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected (sub_id=%s)", sub_id)
    except Exception:
        logger.warning("WebSocket client error (sub_id=%s)", sub_id, exc_info=True)
    finally:
        log_stream_manager.unsubscribe(sub_id)
