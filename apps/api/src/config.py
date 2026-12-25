"""Configuration for Docuflow Ai API."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


@dataclass
class Settings:
    pyforge_url: str = os.getenv("PYFORGE_URL", "http://127.0.0.1:7130").rstrip("/")
    pyforge_admin_username: str = os.getenv("PYFORGE_ADMIN_USERNAME", "admin")
    pyforge_admin_password: str = os.getenv("PYFORGE_ADMIN_PASSWORD", "change-this-password")
    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = int(os.getenv("APP_PORT", "8100"))
    web_dist_dir: Path = REPO_ROOT / "apps" / "web" / "dist"


settings = Settings()
