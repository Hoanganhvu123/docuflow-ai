"""Analyzer, AI Copilot & Compliance routers."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from src.infra.pyforge_client import pyforge_client
from src.schemas.api import AnalyzeRequest, CopilotChatRequest
from src.services.domain_services import AnalyzerService, ComplianceService, CopilotService

analyzer_router = APIRouter(prefix="/analyzer")
copilot_router = APIRouter(prefix="/copilot")
compliance_router = APIRouter(prefix="/compliance")


@analyzer_router.post("/run")
async def run_analyzer(body: AnalyzeRequest) -> dict[str, Any]:
    return await AnalyzerService(pyforge_client).run_scan(
        text=body.text, document_id=body.document_id, title=body.title
    )


@copilot_router.get("/models")
async def list_models() -> dict[str, Any]:
    return {"models": await CopilotService(pyforge_client).list_models()}


@copilot_router.post("/chat")
async def copilot_chat(body: CopilotChatRequest) -> dict[str, Any]:
    msgs = [{"role": m.role, "content": m.content} for m in body.messages]
    return await CopilotService(pyforge_client).chat(
        model=body.model, messages=msgs, document_id=body.document_id
    )


@compliance_router.get("/overview")
async def compliance_overview() -> dict[str, Any]:
    return await ComplianceService(pyforge_client).overview()
