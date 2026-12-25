"""Minimal async PyForge HTTP SDK client."""

from __future__ import annotations

from typing import Any

import httpx

from src.config import settings


class PyForgeClient:
    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = (base_url or settings.pyforge_url).rstrip("/")
        self._admin_token: str | None = None

    async def health(self) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self.base_url}/api/health")
            resp.raise_for_status()
            return dict(resp.json())

    async def login_admin(self) -> str:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{self.base_url}/api/auth/admin/sessions",
                json={
                    "username": settings.pyforge_admin_username,
                    "password": settings.pyforge_admin_password,
                },
            )
            resp.raise_for_status()
            self._admin_token = str(resp.json()["accessToken"])
            return self._admin_token
