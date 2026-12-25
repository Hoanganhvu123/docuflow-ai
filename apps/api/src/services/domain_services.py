"""Domain services for DocuFlow AI (documents, analyzer, copilot, compliance)."""

from __future__ import annotations

import re
import time
import uuid
from typing import Any

from src.core.config import (
    CLAUSES_TABLE,
    COMMENTS_TABLE,
    DEMO_EMAIL,
    DOCUMENTS_TABLE,
    REVIEWS_TABLE,
    RISK_FUNCTION_SLUG,
    STORAGE_BUCKET,
)
from src.infra.pyforge_client import PyForgeClient


def _slug_filename(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-") or "document"
    return f"{slug[:48]}-{uuid.uuid4().hex[:6]}.md"


class DocumentService:
    def __init__(self, client: PyForgeClient) -> None:
        self.client = client

    async def list_documents(self, status: str | None = None) -> list[dict[str, Any]]:
        docs = await self.client.list_records(DOCUMENTS_TABLE, sort="created_at:desc")
        if status and status != "all":
            return [d for d in docs if d.get("status") == status]
        return docs

    async def get_document_detail(self, document_id: str) -> dict[str, Any] | None:
        docs = await self.client.list_records(
            DOCUMENTS_TABLE, filter_column="id", filter_value=document_id, limit=1
        )
        if not docs:
            return None
        doc = docs[0]
        clauses = await self.client.list_records(
            CLAUSES_TABLE, filter_column="document_id", filter_value=document_id
        )
        comments = await self.client.list_records(
            COMMENTS_TABLE,
            filter_column="document_id",
            filter_value=document_id,
            sort="created_at:desc",
        )
        reviews = await self.client.list_records(
            REVIEWS_TABLE,
            filter_column="document_id",
            filter_value=document_id,
            sort="created_at:desc",
        )
        return {**doc, "clauses": clauses, "comments": comments, "reviews": reviews}

    async def create_document(
        self,
        title: str,
        doc_type: str,
        counterparty: str,
        content: str,
        owner_email: str = DEMO_EMAIL,
        storage_key: str | None = None,
    ) -> dict[str, Any]:
        doc_id = str(uuid.uuid4())
        key = storage_key or _slug_filename(title)
        await self.client.upload_object(STORAGE_BUCKET, key, content.encode("utf-8"), "text/markdown")

        fn_resp = await self.client.invoke_function(
            RISK_FUNCTION_SLUG, {"text": content, "title": title}
        )
        result = fn_resp.get("result") or {}
        score = int(result.get("riskScore", 0))
        level = str(result.get("riskLevel", "low"))
        status = "flagged" if level in ("high", "critical") else "in_review"

        created = await self.client.create_records(
            DOCUMENTS_TABLE,
            [
                {
                    "id": doc_id,
                    "title": title.strip(),
                    "doc_type": doc_type.strip() or "Contract",
                    "counterparty": counterparty.strip() or "Counterparty",
                    "status": status,
                    "risk_score": score,
                    "risk_level": level,
                    "storage_key": key,
                    "content": content,
                    "owner_email": owner_email,
                }
            ],
        )
        clauses = result.get("clauses") or []
        if clauses:
            await self.client.create_records(
                CLAUSES_TABLE,
                [
                    {
                        "document_id": doc_id,
                        "clause_type": c["clauseType"],
                        "severity": c["severity"],
                        "excerpt": c["excerpt"],
                        "recommendation": c["recommendation"],
                    }
                    for c in clauses
                ],
            )
        await self.client.create_records(
            REVIEWS_TABLE,
            [
                {
                    "document_id": doc_id,
                    "risk_score": score,
                    "risk_level": level,
                    "summary": str(result.get("summary", "")),
                    "runtime": str(fn_resp.get("runtime", "python")),
                    "duration_ms": float(fn_resp.get("durationMs", 0)),
                }
            ],
        )
        return created[0]

    async def delete_document(self, document_id: str) -> bool:
        deleted = await self.client.delete_records(DOCUMENTS_TABLE, [{"id": document_id}])
        return deleted > 0

    async def add_comment(self, document_id: str, author: str, body: str) -> dict[str, Any]:
        created = await self.client.create_records(
            COMMENTS_TABLE,
            [{"document_id": document_id, "author": author.strip(), "body": body.strip()}],
        )
        return created[0]


class AnalyzerService:
    def __init__(self, client: PyForgeClient) -> None:
        self.client = client

    async def run_scan(
        self, text: str, document_id: str | None = None, title: str | None = None
    ) -> dict[str, Any]:
        fn_resp = await self.client.invoke_function(
            RISK_FUNCTION_SLUG, {"text": text, "title": title or "Ad-hoc Contract"}
        )
        result = fn_resp.get("result") or {}
        score = int(result.get("riskScore", 0))
        level = str(result.get("riskLevel", "low"))
        clauses = list(result.get("clauses") or [])
        duration_ms = float(fn_resp.get("durationMs", 0))
        runtime = str(fn_resp.get("runtime", "python"))

        if document_id:
            await self.client.create_records(
                REVIEWS_TABLE,
                [
                    {
                        "document_id": document_id,
                        "risk_score": score,
                        "risk_level": level,
                        "summary": str(result.get("summary", "")),
                        "runtime": runtime,
                        "duration_ms": duration_ms,
                    }
                ],
            )
            await self.client.update_record(
                DOCUMENTS_TABLE,
                {"id": document_id},
                {
                    "risk_score": score,
                    "risk_level": level,
                    "status": "flagged" if level in ("high", "critical") else "in_review",
                },
            )

        return {
            "riskScore": score,
            "riskLevel": level,
            "clauseCount": len(clauses),
            "clauses": clauses,
            "summary": str(result.get("summary", "")),
            "runtime": runtime,
            "durationMs": duration_ms,
            "functionSlug": RISK_FUNCTION_SLUG,
        }


class CopilotService:
    def __init__(self, client: PyForgeClient) -> None:
        self.client = client

    async def list_models(self) -> list[dict[str, Any]]:
        return await self.client.list_ai_models()

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        document_id: str | None = None,
    ) -> dict[str, Any]:
        payload_msgs = list(messages)
        if document_id:
            docs = await self.client.list_records(
                DOCUMENTS_TABLE, filter_column="id", filter_value=document_id, limit=1
            )
            if docs:
                doc = docs[0]
                context_msg = {
                    "role": "system",
                    "content": (
                        f"Ground your legal/compliance review in document '{doc.get('title')}' "
                        f"({doc.get('doc_type')}, risk {doc.get('risk_score')}/100):\n"
                        f"{str(doc.get('content', ''))[:1500]}"
                    ),
                }
                payload_msgs = [context_msg, *payload_msgs]

        started = time.perf_counter()
        resp = await self.client.ai_chat(model, payload_msgs)
        latency_ms = round((time.perf_counter() - started) * 1000)
        return {
            "text": resp.get("text", ""),
            "model": (resp.get("metadata") or {}).get("model") or model,
            "usage": (resp.get("metadata") or {}).get("usage") or {},
            "latencyMs": latency_ms,
        }


class ComplianceService:
    def __init__(self, client: PyForgeClient) -> None:
        self.client = client

    async def overview(self) -> dict[str, Any]:
        schedules = await self.client.list_schedules()
        channels = await self.client.list_channels()
        secrets = await self.client.list_secrets()
        functions = await self.client.list_functions()
        function_logs = await self.client.list_function_logs(limit=15)
        audits = await self.client.list_audit_logs(limit=15)
        return {
            "schedules": schedules,
            "channels": channels,
            "secrets": secrets,
            "functions": functions,
            "functionLogs": function_logs,
            "audits": audits,
        }
