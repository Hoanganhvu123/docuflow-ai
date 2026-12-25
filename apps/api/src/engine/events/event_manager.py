"""Structured EventManager inspired by Langflow lfx.events.event_manager."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


class EventManager:
    """Collects structured DAG execution events (vertex_started, vertex_completed, flow_completed)."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def emit(self, event_type: str, data: dict[str, Any]) -> dict[str, Any]:
        event = {
            "event": event_type,
            "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "data": data,
        }
        self.events.append(event)
        if len(self.events) > 200:
            self.events = self.events[-200:]
        return event

    def recent(self, limit: int = 30) -> list[dict[str, Any]]:
        return list(reversed(self.events[-limit:]))


event_manager = EventManager()
