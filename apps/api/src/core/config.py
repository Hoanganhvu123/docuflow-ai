"""Core configuration for DocuFlow AI FastAPI backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]

DOCUMENTS_TABLE = "df_documents"
CLAUSES_TABLE = "df_clauses"
REVIEWS_TABLE = "df_reviews"
COMMENTS_TABLE = "df_comments"
STORAGE_BUCKET = "df-documents"
RISK_FUNCTION_SLUG = "docuflow-risk-analyzer"
REALTIME_CHANNEL_PATTERN = "docuflow:reviews:*"
EXPIRY_SCHEDULE_NAME = "docuflow-expiry-audit"
SIGNING_SECRET_KEY = "DOCUFLOW_SIGNING_SECRET"

DEMO_EMAIL = "counsel@docuflow.ai"
DEMO_PASSWORD = "DocuFlow2026!"
DEMO_NAME = "Elena Vance, Legal Counsel"


@dataclass
class Settings:
    pyforge_url: str = os.getenv("PYFORGE_URL", "http://127.0.0.1:7130").rstrip("/")
    pyforge_admin_username: str = os.getenv("PYFORGE_ADMIN_USERNAME", "admin")
    pyforge_admin_password: str = os.getenv("PYFORGE_ADMIN_PASSWORD", "change-this-password")
    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = int(os.getenv("APP_PORT", "8200"))
    web_dist_dir: Path = REPO_ROOT / "apps" / "web" / "dist"
    edge_fn_path: Path = REPO_ROOT / "functions" / RISK_FUNCTION_SLUG / "handler.py"


settings = Settings()
