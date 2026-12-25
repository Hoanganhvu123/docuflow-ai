"""Health & 8-engine live status router."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from src.core.config import (
    CLAUSES_TABLE,
    COMMENTS_TABLE,
    DOCUMENTS_TABLE,
    REVIEWS_TABLE,
    STORAGE_BUCKET,
)
from src.infra.pyforge_client import pyforge_client

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, Any]:
    try:
        pf = await pyforge_client.health()
        docs = await pyforge_client.list_records(DOCUMENTS_TABLE)
        clauses = await pyforge_client.list_records(CLAUSES_TABLE)
        reviews = await pyforge_client.list_records(REVIEWS_TABLE)
        comments = await pyforge_client.list_records(COMMENTS_TABLE)
        files = await pyforge_client.list_objects(STORAGE_BUCKET)
        users = await pyforge_client.list_users_count()
        functions = await pyforge_client.list_functions()
        schedules = await pyforge_client.list_schedules()
        channels = await pyforge_client.list_channels()
        secrets = await pyforge_client.list_secrets()
        models = await pyforge_client.list_ai_models()

        engines = [
            {"key": "auth", "name": "Auth (RS256 JWT)", "status": "healthy", "detail": f"{users} user(s)"},
            {"key": "database", "name": "Database", "status": "healthy", "detail": f"4 tables · {pf.get('driver')}"},
            {"key": "storage", "name": "Object Storage", "status": "healthy", "detail": f"{len(files)} file(s) in {STORAGE_BUCKET}"},
            {"key": "functions", "name": "Edge Functions", "status": "healthy", "detail": f"{len(functions)} active Python fn"},
            {"key": "ai", "name": "AI Model Gateway", "status": "healthy", "detail": f"{len(models)} model(s)"},
            {"key": "realtime", "name": "Realtime WS", "status": "healthy", "detail": f"{len(channels)} channel(s)"},
            {"key": "schedules", "name": "Cron Schedules", "status": "healthy", "detail": f"{len(schedules)} job(s)"},
            {"key": "secrets", "name": "Secrets & Audits", "status": "healthy", "detail": f"{len(secrets)} encrypted secret(s)"},
        ]
        return {
            "status": "ok",
            "service": "DocuFlow AI",
            "version": "1.0.0",
            "pyforge": {
                "connected": True,
                "url": pyforge_client.base_url,
                "version": pf.get("version"),
                "driver": pf.get("driver"),
            },
            "metrics": {
                "documents": len(docs),
                "clauses": len(clauses),
                "reviews": len(reviews),
                "comments": len(comments),
                "files": len(files),
                "users": users,
                "functions": len(functions),
                "schedules": len(schedules),
                "channels": len(channels),
                "secrets": len(secrets),
            },
            "engines": engines,
        }
    except Exception as exc:
        return {
            "status": "degraded",
            "service": "DocuFlow AI",
            "version": "1.0.0",
            "pyforge": {"connected": False, "url": pyforge_client.base_url, "error": str(exc)},
            "metrics": {
                "documents": 0, "clauses": 0, "reviews": 0, "comments": 0, "files": 0,
                "users": 0, "functions": 0, "schedules": 0, "channels": 0, "secrets": 0,
            },
            "engines": [],
        }
