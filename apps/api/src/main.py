"""Thin FastAPI application factory for DocuFlow AI v1.0.0."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.api.routes.auth import router as auth_router
from src.api.routes.documents import router as documents_router
from src.api.routes.health import router as health_router
from src.api.routes.platform import analyzer_router, compliance_router, copilot_router
from src.api.routes.workflows import router as workflows_router
from src.core.config import settings
from src.engine.services.deps import configure_services
from src.infra.bootstrap import bootstrap_docuflow
from src.infra.pyforge_client import pyforge_client

logger = logging.getLogger("docuflow_ai")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    try:
        await bootstrap_docuflow(pyforge_client)
        logger.info("DocuFlow AI bootstrapped all 8 engines on %s", pyforge_client.base_url)
    except Exception as exc:
        logger.warning("DocuFlow AI startup bootstrap skipped: %s", exc)
    yield


configure_services()

app = FastAPI(title="DocuFlow AI API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(127\.0\.0\.1|localhost)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (
    health_router,
    auth_router,
    documents_router,
    analyzer_router,
    copilot_router,
    compliance_router,
    workflows_router,
):
    app.include_router(r, prefix="/api/v1")

_web_dist = settings.web_dist_dir
if (_web_dist / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=str(_web_dist / "assets")), name="assets")


@app.get("/{full_path:path}")
async def spa_fallback(full_path: str) -> FileResponse:
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail=f"API endpoint /{full_path} not found")
    candidate = (_web_dist / full_path).resolve()
    if full_path and candidate.is_file() and _web_dist.resolve() in candidate.parents:
        return FileResponse(str(candidate))
    index_file = _web_dist / "index.html"
    if index_file.is_file():
        return FileResponse(str(index_file))
    raise HTTPException(status_code=404, detail="Frontend bundle not built.")
