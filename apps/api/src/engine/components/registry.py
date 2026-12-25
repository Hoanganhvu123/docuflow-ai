"""Built-in Langflow-style components wired directly to PyForge v2.2.0 engines."""

from __future__ import annotations

from typing import Any

from src.core.config import DOCUMENTS_TABLE, REVIEWS_TABLE, RISK_FUNCTION_SLUG
from src.engine.components.base import Component, ComponentField, ComponentRegistry
from src.infra.pyforge_client import PyForgeClient


class DocumentLoaderComponent(Component):
    component_type = "document_loader"
    display_name = "Document Loader"
    description = "Loads contract text and metadata from PyForge DB & Storage."
    category = "Input"
    icon = "FileText"
    inputs = [ComponentField("document_id", "Document ID", "string", "Target contract ID")]
    outputs = [
        ComponentField("title", "Title", "string"),
        ComponentField("content", "Contract Text", "string"),
    ]

    async def run(self, ctx: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        client: PyForgeClient = ctx["pyforge"]
        doc_id = str(inputs.get("document_id") or "")
        docs = (
            await client.list_records(DOCUMENTS_TABLE, filter_column="id", filter_value=doc_id, limit=1)
            if doc_id
            else []
        )
        if not docs:
            docs = await client.list_records(DOCUMENTS_TABLE, limit=1)
        if not docs:
            return {"document_id": None, "title": "Empty Draft", "content": "", "doc_type": "Draft"}
        doc = docs[0]
        return {
            "document_id": doc.get("id"),
            "title": doc.get("title", "Untitled"),
            "doc_type": doc.get("doc_type", "Contract"),
            "counterparty": doc.get("counterparty", "Counterparty"),
            "content": doc.get("content", ""),
        }


class EdgeRiskScannerComponent(Component):
    component_type = "edge_risk_scanner"
    display_name = "Python Edge Scanner"
    description = "Executes live PyForge Python Edge Function (8 legal risk rules)."
    category = "Analysis"
    icon = "ShieldAlert"
    inputs = [ComponentField("content", "Contract Text", "string")]
    outputs = [
        ComponentField("riskScore", "Risk Score", "number"),
        ComponentField("riskLevel", "Risk Level", "string"),
        ComponentField("clauses", "Risk Clauses", "array"),
    ]

    async def run(self, ctx: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        client: PyForgeClient = ctx["pyforge"]
        upstream = ctx.get("document_loader") or {}
        text = str(inputs.get("content") or upstream.get("content") or "")
        title = str(inputs.get("title") or upstream.get("title") or "Contract")
        fn_resp = await client.invoke_function(RISK_FUNCTION_SLUG, {"text": text, "title": title})
        result = fn_resp.get("result") or {}
        return {
            "runtime": fn_resp.get("runtime", "python"),
            "edgeDurationMs": fn_resp.get("durationMs", 0),
            "riskScore": int(result.get("riskScore", 0)),
            "riskLevel": str(result.get("riskLevel", "low")),
            "clauseCount": int(result.get("clauseCount", 0)),
            "clauses": list(result.get("clauses") or []),
            "summary": str(result.get("summary", "")),
        }


class AILegalCopilotComponent(Component):
    component_type = "ai_legal_copilot"
    display_name = "AI Legal Copilot"
    description = "Generates grounded counsel briefing via PyForge AI Model Gateway."
    category = "AI Gateway"
    icon = "Bot"
    inputs = [
        ComponentField("content", "Contract Text", "string"),
        ComponentField("riskScore", "Risk Score", "number"),
    ]
    outputs = [ComponentField("counselBrief", "Counsel Brief", "string")]

    async def run(self, ctx: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        client: PyForgeClient = ctx["pyforge"]
        doc = ctx.get("document_loader") or {}
        scan = ctx.get("edge_risk_scanner") or {}
        model = str(inputs.get("model") or ctx.get("model") or "google/gemini-2.5-flash")
        prompt = (
            f"Provide a crisp legal risk briefing for '{doc.get('title', 'Contract')}'. "
            f"Detected score: {scan.get('riskScore', 0)}/100 ({scan.get('riskLevel', 'low')}), "
            f"clauses: {scan.get('clauseCount', 0)}. Suggest top 2 negotiation edits."
        )
        resp = await client.ai_chat(model, [{"role": "user", "content": prompt}])
        return {
            "model": (resp.get("metadata") or {}).get("model") or model,
            "counselBrief": str(resp.get("text", "")),
            "usage": (resp.get("metadata") or {}).get("usage") or {},
        }


class CompliancePersistComponent(Component):
    component_type = "compliance_persist"
    display_name = "Compliance Persist"
    description = "Writes review checkpoint and risk status to PyForge Database."
    category = "Persistence"
    icon = "Database"
    inputs = [ComponentField("riskScore", "Risk Score", "number")]
    outputs = [ComponentField("persisted", "Persisted", "boolean")]

    async def run(self, ctx: dict[str, Any], _inputs: dict[str, Any]) -> dict[str, Any]:
        client: PyForgeClient = ctx["pyforge"]
        doc = ctx.get("document_loader") or {}
        scan = ctx.get("edge_risk_scanner") or {}
        doc_id = doc.get("document_id")
        if not doc_id:
            return {"persisted": False, "reason": "No document_id provided"}
        score = int(scan.get("riskScore", 0))
        level = str(scan.get("riskLevel", "low"))
        await client.create_records(
            REVIEWS_TABLE,
            [
                {
                    "document_id": doc_id,
                    "risk_score": score,
                    "risk_level": level,
                    "summary": str(scan.get("summary", "")),
                    "runtime": str(scan.get("runtime", "python")),
                    "duration_ms": float(scan.get("edgeDurationMs", 0)),
                }
            ],
        )
        await client.update_record(
            DOCUMENTS_TABLE,
            {"id": doc_id},
            {
                "risk_score": score,
                "risk_level": level,
                "status": "flagged" if level in ("high", "critical") else "in_review",
            },
        )
        return {"persisted": True, "documentId": doc_id, "riskScore": score, "riskLevel": level}


class ExecutiveRedlineComponent(Component):
    component_type = "executive_redline"
    display_name = "Executive Redline"
    description = "Synthesizes final decision checklist & redline recommendations."
    category = "Output"
    icon = "CheckSquare"
    inputs = [
        ComponentField("clauses", "Risk Clauses", "array"),
        ComponentField("counselBrief", "Counsel Brief", "string"),
    ]
    outputs = [ComponentField("checklist", "Redline Checklist", "array")]

    async def run(self, ctx: dict[str, Any], _inputs: dict[str, Any]) -> dict[str, Any]:
        doc = ctx.get("document_loader") or {}
        scan = ctx.get("edge_risk_scanner") or {}
        ai = ctx.get("ai_legal_copilot") or {}
        clauses = list(scan.get("clauses") or [])
        checklist = [
            f"[{c.get('severity', 'medium').upper()}] {c.get('clauseType')}: {c.get('recommendation')}"
            for c in clauses
        ]
        if not checklist:
            checklist = ["No high-risk clauses detected. Proceed to counterparty signature."]
        return {
            "documentTitle": doc.get("title"),
            "riskScore": int(scan.get("riskScore", 0)),
            "riskLevel": str(scan.get("riskLevel", "low")),
            "decision": "ESCALATE_COUNSEL" if int(scan.get("riskScore", 0)) >= 35 else "READY_TO_APPROVE",
            "checklist": checklist,
            "counselBrief": str(ai.get("counselBrief", "")),
        }


def build_default_registry() -> ComponentRegistry:
    registry = ComponentRegistry()
    registry.register(DocumentLoaderComponent())
    registry.register(EdgeRiskScannerComponent())
    registry.register(AILegalCopilotComponent())
    registry.register(CompliancePersistComponent())
    registry.register(ExecutiveRedlineComponent())
    return registry


component_registry = build_default_registry()
