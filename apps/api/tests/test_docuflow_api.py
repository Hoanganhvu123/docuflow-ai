"""Per-domain API tests for DocuFlow AI with stubbed 8-engine PyForgeClient."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient

from src.api.routes import documents as docs_mod
from src.api.routes import health as health_mod
from src.api.routes import platform as platform_mod
from src.main import app


class FakePyForge8:
    base_url = "http://127.0.0.1:7130"

    def __init__(self) -> None:
        self.docs = [
            {
                "id": "doc-1",
                "title": "Enterprise MSA",
                "doc_type": "MSA",
                "counterparty": "Acme",
                "status": "flagged",
                "risk_score": 64,
                "risk_level": "critical",
                "storage_key": "msa.md",
                "content": "Vendor accepts unlimited liability.",
            }
        ]
        self.comments = []

    async def health(self) -> dict[str, object]:
        return {"status": "ok", "version": "2.2.0", "driver": "sqlite"}

    async def list_records(self, table: str, **_kw: object) -> list[dict[str, object]]:
        if table == "df_documents":
            return list(self.docs)
        if table == "df_comments":
            return list(self.comments)
        return []

    async def create_records(self, table: str, records: list[dict[str, object]]) -> list[dict[str, object]]:
        item = {"id": "new-1", **records[0]}
        if table == "df_documents":
            self.docs.append(item)
        if table == "df_comments":
            self.comments.append(item)
        return [item]

    async def update_record(self, _t: str, pk: dict[str, object], data: dict[str, object]) -> dict[str, object]:
        return {**pk, **data}

    async def delete_records(self, _t: str, pks: list[dict[str, object]]) -> int:
        return len(pks)

    async def list_objects(self, _b: str) -> list[dict[str, object]]:
        return [{"key": "msa.md", "size": 100}]

    async def upload_object(self, _b: str, key: str, _c: bytes, _m: str) -> dict[str, object]:
        return {"key": key}

    async def list_users_count(self) -> int:
        return 1

    async def list_functions(self) -> list[dict[str, object]]:
        return [{"slug": "docuflow-risk-analyzer", "status": "active"}]

    async def invoke_function(self, _s: str, _p: dict[str, object]) -> dict[str, object]:
        return {
            "runtime": "python",
            "durationMs": 12.5,
            "result": {
                "riskScore": 26,
                "riskLevel": "medium",
                "clauseCount": 1,
                "clauses": [
                    {
                        "clauseType": "Unlimited Liability",
                        "severity": "critical",
                        "excerpt": "unlimited liability",
                        "recommendation": "Cap at 12 months fees.",
                    }
                ],
                "summary": "Detected 1 risk clause.",
            },
        }

    async def list_ai_models(self) -> list[dict[str, object]]:
        return [{"id": "google/gemini-2.5-flash", "provider": "google"}]

    async def ai_chat(self, model: str, _m: list[dict[str, object]]) -> dict[str, object]:
        return {"text": "Grounded answer.", "metadata": {"model": model, "usage": {"totalTokens": 30}}}

    async def list_channels(self) -> list[dict[str, object]]:
        return [{"pattern": "docuflow:reviews:*", "enabled": True}]

    async def list_schedules(self) -> list[dict[str, object]]:
        return [{"name": "docuflow-expiry-audit", "cronSchedule": "0 9 * * *"}]

    async def list_secrets(self) -> list[dict[str, object]]:
        return [{"key": "DOCUFLOW_SIGNING_SECRET"}]

    async def list_function_logs(self, limit: int = 15) -> list[dict[str, object]]:
        return [{"id": "fl-1", "eventMessage": "Executed"}][:limit]

    async def list_audit_logs(self, limit: int = 15) -> list[dict[str, object]]:
        return [{"id": "au-1", "action": "CREATE_TABLE", "module": "DATABASE"}][:limit]


def test_edge_function_handler_rules() -> None:
    fn_path = Path(__file__).resolve().parents[3] / "functions" / "docuflow-risk-analyzer" / "handler.py"
    spec = importlib.util.spec_from_file_location("risk_handler", fn_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = mod.handler({"body": {"text": "Vendor accepts unlimited liability and may auto-renew."}})
    assert out["clauseCount"] == 2
    assert out["riskLevel"] in ("high", "critical")


def test_all_8_engines_api_flow(monkeypatch) -> None:
    fake = FakePyForge8()
    monkeypatch.setattr(health_mod, "pyforge_client", fake)
    monkeypatch.setattr(docs_mod, "pyforge_client", fake)
    monkeypatch.setattr(platform_mod, "pyforge_client", fake)
    client = TestClient(app)

    h = client.get("/api/v1/health")
    assert h.status_code == 200
    assert len(h.json()["engines"]) == 8

    docs = client.get("/api/v1/documents")
    assert docs.status_code == 200
    assert len(docs.json()) == 1

    scan = client.post("/api/v1/analyzer/run", json={"text": "Unlimited liability clause here."})
    assert scan.status_code == 200
    assert scan.json()["runtime"] == "python"
    assert scan.json()["clauseCount"] == 1

    chat = client.post(
        "/api/v1/copilot/chat",
        json={"model": "google/gemini-2.5-flash", "document_id": "doc-1", "messages": [{"role": "user", "content": "Risk?"}]},
    )
    assert chat.status_code == 200
    assert chat.json()["text"] == "Grounded answer."

    comp = client.get("/api/v1/compliance/overview")
    assert comp.status_code == 200
    assert len(comp.json()["schedules"]) == 1
    assert len(comp.json()["channels"]) == 1
    assert len(comp.json()["secrets"]) == 1
