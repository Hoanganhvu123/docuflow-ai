"""Langflow-style DAG Workflows router: components, templates, live run, history & RBAC."""

from __future__ import annotations

import contextlib
import json
import uuid
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.engine.components.registry import component_registry
from src.engine.graph.graph import build_contract_review_dag
from src.engine.services.deps import get_authz_service, get_event_manager, get_pyforge_service

WORKFLOW_RUNS_TABLE = "df_workflow_runs"

router = APIRouter(prefix="/workflows")


class RunWorkflowRequest(BaseModel):
    document_id: str | None = None
    model: str = Field(default="google/gemini-2.5-flash")
    role: str = Field(default="counsel")


@router.get("/components")
async def list_components() -> dict[str, Any]:
    return {"components": component_registry.list_specs()}


@router.get("/templates")
async def get_templates() -> dict[str, Any]:
    dag = build_contract_review_dag()
    return {"templates": [dag.to_template_dict(component_registry)]}


@router.post("/run")
async def run_workflow(body: RunWorkflowRequest) -> dict[str, Any]:
    authz = get_authz_service()
    authz.ensure_permission(
        role=body.role,
        subject="counsel@docuflow.ai",
        domain="workspace:docuflow",
        resource=f"workflow:{body.document_id or 'default'}",
        action="execute",
    )

    client = get_pyforge_service()
    events = get_event_manager()
    dag = build_contract_review_dag(document_id=body.document_id, model=body.model)
    result = await dag.execute(
        component_registry,
        events,
        ctx={"pyforge": client, "model": body.model},
    )

    run_id = str(uuid.uuid4())
    final_out = result.get("finalOutput") or {}
    with contextlib.suppress(Exception):
        await client.create_records(
            WORKFLOW_RUNS_TABLE,
            [
                {
                    "id": run_id,
                    "workflow_name": result["workflowName"],
                    "document_id": body.document_id or "",
                    "status": result["status"],
                    "total_duration_ms": float(result["totalDurationMs"]),
                    "risk_score": int(final_out.get("riskScore", 0)),
                    "node_count": len(result["checkpoints"]),
                    "trace_json": json.dumps(result["checkpoints"], default=str)[:4000],
                }
            ],
        )

    return {"runId": run_id, **result}


@router.get("/runs")
async def list_workflow_runs() -> dict[str, Any]:
    client = get_pyforge_service()
    runs = await client.list_records(WORKFLOW_RUNS_TABLE, limit=20, sort="created_at:desc")
    return {"runs": runs}


@router.get("/rbac")
async def get_rbac_policy() -> dict[str, Any]:
    return get_authz_service().policy_snapshot()


@router.get("/events")
async def get_workflow_events() -> dict[str, Any]:
    return {"events": get_event_manager().recent(limit=25)}
