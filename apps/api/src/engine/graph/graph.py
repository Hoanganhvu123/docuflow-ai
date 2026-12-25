"""Langflow-inspired DAG WorkflowGraph with Kahn topological sort, cycle detection & checkpoints."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from src.engine.components.base import ComponentRegistry
from src.engine.events.event_manager import EventManager


class CycleError(ValueError):
    """Raised when a workflow graph contains a directed cycle."""


@dataclass
class Vertex:
    id: str
    component_type: str
    label: str
    position: dict[str, float] = field(default_factory=lambda: {"x": 0.0, "y": 0.0})
    inputs: dict[str, Any] = field(default_factory=dict)


@dataclass
class Edge:
    id: str
    source: str
    target: str


@dataclass
class Checkpoint:
    vertex_id: str
    component_type: str
    label: str
    status: str
    duration_ms: float
    output: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "vertexId": self.vertex_id,
            "componentType": self.component_type,
            "label": self.label,
            "status": self.status,
            "durationMs": self.duration_ms,
            "output": self.output,
        }


class WorkflowGraph:
    """Directed acyclic graph executing typed components in topological order."""

    def __init__(self, name: str, vertices: list[Vertex], edges: list[Edge]) -> None:
        self.name = name
        self.vertices: dict[str, Vertex] = {v.id: v for v in vertices}
        self.edges = list(edges)

    def topological_order(self) -> list[str]:
        in_degree: dict[str, int] = dict.fromkeys(self.vertices, 0)
        adj: dict[str, list[str]] = {vid: [] for vid in self.vertices}
        for edge in self.edges:
            if edge.source in adj and edge.target in in_degree:
                adj[edge.source].append(edge.target)
                in_degree[edge.target] += 1

        queue: deque[str] = deque([vid for vid, deg in in_degree.items() if deg == 0])
        order: list[str] = []
        while queue:
            vid = queue.popleft()
            order.append(vid)
            for nxt in adj[vid]:
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    queue.append(nxt)

        if len(order) != len(self.vertices):
            raise CycleError(f"Workflow graph '{self.name}' contains a cycle.")
        return order

    def to_template_dict(self, registry: ComponentRegistry) -> dict[str, Any]:
        nodes = []
        for v in self.vertices.values():
            spec = registry.get(v.component_type).spec()
            nodes.append(
                {
                    "id": v.id,
                    "type": "pipelineNode",
                    "position": v.position,
                    "data": {
                        "label": v.label,
                        "componentType": v.component_type,
                        "category": spec["category"],
                        "description": spec["description"],
                        "icon": spec["icon"],
                    },
                }
            )
        edges = [
            {"id": e.id, "source": e.source, "target": e.target, "animated": True}
            for e in self.edges
        ]
        return {"name": self.name, "nodes": nodes, "edges": edges}

    async def execute(
        self,
        registry: ComponentRegistry,
        event_bus: EventManager,
        ctx: dict[str, Any],
    ) -> dict[str, Any]:
        order = self.topological_order()
        started_all = time.perf_counter()
        checkpoints: list[Checkpoint] = []
        final_output: dict[str, Any] = {}

        for vid in order:
            vertex = self.vertices[vid]
            component = registry.get(vertex.component_type)
            event_bus.emit("vertex_started", {"graph": self.name, "vertexId": vid})
            t0 = time.perf_counter()
            try:
                out = await component.run(ctx, vertex.inputs)
                dur = round((time.perf_counter() - t0) * 1000, 2)
                ctx[vertex.component_type] = out
                ctx[vid] = out
                cp = Checkpoint(
                    vertex_id=vid,
                    component_type=vertex.component_type,
                    label=vertex.label,
                    status="completed",
                    duration_ms=dur,
                    output=out,
                )
                checkpoints.append(cp)
                final_output = out
                event_bus.emit(
                    "vertex_completed",
                    {"graph": self.name, "vertexId": vid, "durationMs": dur},
                )
            except Exception as exc:
                dur = round((time.perf_counter() - t0) * 1000, 2)
                event_bus.emit(
                    "vertex_error",
                    {"graph": self.name, "vertexId": vid, "error": str(exc)},
                )
                raise

        total_ms = round((time.perf_counter() - started_all) * 1000, 2)
        event_bus.emit(
            "flow_completed",
            {"graph": self.name, "nodeCount": len(order), "totalDurationMs": total_ms},
        )
        return {
            "workflowName": self.name,
            "status": "completed",
            "order": order,
            "totalDurationMs": total_ms,
            "checkpoints": [cp.to_dict() for cp in checkpoints],
            "finalOutput": final_output,
        }


def build_contract_review_dag(document_id: str | None = None, model: str | None = None) -> WorkflowGraph:
    """Default 5-node Contract Review DAG mirroring Langflow FlowBuilder."""
    vertices = [
        Vertex(
            id="node_loader",
            component_type="document_loader",
            label="Document Loader",
            position={"x": 40, "y": 140},
            inputs={"document_id": document_id or ""},
        ),
        Vertex(
            id="node_scanner",
            component_type="edge_risk_scanner",
            label="Python Edge Scanner",
            position={"x": 300, "y": 140},
        ),
        Vertex(
            id="node_copilot",
            component_type="ai_legal_copilot",
            label="AI Legal Copilot",
            position={"x": 580, "y": 40},
            inputs={"model": model or "google/gemini-2.5-flash"},
        ),
        Vertex(
            id="node_persist",
            component_type="compliance_persist",
            label="Compliance Persist",
            position={"x": 580, "y": 240},
        ),
        Vertex(
            id="node_redline",
            component_type="executive_redline",
            label="Executive Redline",
            position={"x": 860, "y": 140},
        ),
    ]
    edges = [
        Edge(id="e1", source="node_loader", target="node_scanner"),
        Edge(id="e2", source="node_scanner", target="node_copilot"),
        Edge(id="e3", source="node_scanner", target="node_persist"),
        Edge(id="e4", source="node_copilot", target="node_redline"),
        Edge(id="e5", source="node_persist", target="node_redline"),
    ]
    return WorkflowGraph(name="Contract Review DAG", vertices=vertices, edges=edges)
