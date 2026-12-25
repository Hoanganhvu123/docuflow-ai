"""Tests for Langflow lfx-inspired engine: ServiceManager, DAG, cycle detection, RBAC & routes."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from src.engine.authorization.guards import AuthorizationGuard
from src.engine.components.registry import component_registry
from src.engine.events.event_manager import EventManager
from src.engine.graph.graph import (
    CycleError,
    Edge,
    Vertex,
    WorkflowGraph,
    build_contract_review_dag,
)
from src.engine.services.manager import ServiceManager
from src.engine.services.schema import ServiceType
from src.main import app
from tests.test_docuflow_api import FakePyForge8


def test_service_manager_di_and_reset() -> None:
    mgr = ServiceManager()
    mgr.register_factory(ServiceType.EVENT_MANAGER, EventManager)
    first = mgr.get(ServiceType.EVENT_MANAGER)
    second = mgr.get(ServiceType.EVENT_MANAGER)
    assert first is second
    mgr.reset()
    third = mgr.get(ServiceType.EVENT_MANAGER)
    assert third is not first


def test_dag_topological_sort_and_cycle_detection() -> None:
    dag = build_contract_review_dag()
    order = dag.topological_order()
    assert order[0] == "node_loader"
    assert order.index("node_scanner") < order.index("node_copilot")
    assert order.index("node_scanner") < order.index("node_persist")
    assert order[-1] == "node_redline"

    cyclic = WorkflowGraph(
        name="bad-cycle",
        vertices=[Vertex("a", "document_loader", "A"), Vertex("b", "edge_risk_scanner", "B")],
        edges=[Edge("e1", "a", "b"), Edge("e2", "b", "a")],
    )
    with pytest.raises(CycleError):
        cyclic.topological_order()


def test_rbac_policy_guard() -> None:
    guard = AuthorizationGuard()
    assert guard.check(
        role="counsel",
        subject="counsel@docuflow.ai",
        domain="workspace:docuflow",
        resource="workflow:doc-1",
        action="execute",
    )
    assert not guard.check(
        role="viewer",
        subject="guest@docuflow.ai",
        domain="workspace:docuflow",
        resource="workflow:doc-1",
        action="execute",
    )
    snap = guard.policy_snapshot()
    assert snap["model"] == "(subject, domain, object, action)"
    assert len(snap["recentDecisions"]) == 2


def test_workflows_routes_end_to_end(monkeypatch) -> None:
    fake = FakePyForge8()
    from src.api.routes import workflows as wf_mod

    monkeypatch.setattr(wf_mod, "get_pyforge_service", lambda: fake)
    client = TestClient(app)

    comps = client.get("/api/v1/workflows/components")
    assert comps.status_code == 200
    assert len(comps.json()["components"]) == 5
    assert len(component_registry.list_specs()) == 5

    tpl = client.get("/api/v1/workflows/templates")
    assert tpl.status_code == 200
    assert len(tpl.json()["templates"][0]["nodes"]) == 5

    denied = client.post("/api/v1/workflows/run", json={"role": "viewer"})
    assert denied.status_code == 403

    run_resp = client.post("/api/v1/workflows/run", json={"document_id": "doc-1", "role": "counsel"})
    assert run_resp.status_code == 200
    data = run_resp.json()
    assert data["status"] == "completed"
    assert len(data["checkpoints"]) == 5
    assert data["finalOutput"]["riskLevel"] == "medium"

    rbac = client.get("/api/v1/workflows/rbac")
    assert rbac.status_code == 200
    assert len(rbac.json()["recentDecisions"]) >= 1
