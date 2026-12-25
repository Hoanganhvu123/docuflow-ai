"""Documents & Storage router."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import Response

from src.core.config import STORAGE_BUCKET
from src.core.errors import bad_request, not_found
from src.infra.pyforge_client import pyforge_client
from src.schemas.api import AddCommentRequest, CreateDocumentRequest
from src.services.domain_services import DocumentService

router = APIRouter(prefix="/documents")


def _svc() -> DocumentService:
    return DocumentService(pyforge_client)


@router.get("")
async def list_documents(status: str | None = Query(default=None)) -> list[dict[str, Any]]:
    return await _svc().list_documents(status=status)


@router.post("", status_code=201)
async def create_document(body: CreateDocumentRequest) -> dict[str, Any]:
    return await _svc().create_document(
        title=body.title,
        doc_type=body.doc_type,
        counterparty=body.counterparty,
        content=body.content,
    )


@router.post("/upload", status_code=201)
async def upload_document(file: UploadFile = File(...)) -> dict[str, Any]:
    safe_name = Path(file.filename or "contract.md").name
    raw = await file.read()
    if not raw:
        raise bad_request("Uploaded file is empty")
    text = raw.decode("utf-8", errors="replace")
    title = Path(safe_name).stem.replace("-", " ").replace("_", " ").title()
    return await _svc().create_document(
        title=title,
        doc_type="Uploaded",
        counterparty="External Upload",
        content=text,
        storage_key=safe_name,
    )


@router.get("/files/{object_key:path}")
async def download_document_file(object_key: str) -> Response:
    upstream = await pyforge_client.download_object(STORAGE_BUCKET, object_key)
    if upstream.status_code == 404:
        raise not_found("Storage object", object_key)
    if upstream.status_code >= 400:
        raise HTTPException(status_code=upstream.status_code, detail="Download failed")
    return Response(
        content=upstream.content,
        media_type=upstream.headers.get("content-type", "text/markdown"),
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.get("/{document_id}")
async def get_document(document_id: str) -> dict[str, Any]:
    detail = await _svc().get_document_detail(document_id)
    if not detail:
        raise not_found("Document", document_id)
    return detail


@router.post("/{document_id}/comments", status_code=201)
async def add_comment(document_id: str, body: AddCommentRequest) -> dict[str, Any]:
    return await _svc().add_comment(document_id, body.author, body.body)


@router.delete("/{document_id}")
async def delete_document(document_id: str) -> dict[str, Any]:
    deleted = await _svc().delete_document(document_id)
    if not deleted:
        raise not_found("Document", document_id)
    return {"deleted": True, "id": document_id}
