"""Async PyForge client exercising ALL 8 PyForge v2.2.0 engines live."""

from __future__ import annotations

from contextlib import suppress
from typing import Any

import httpx

from src.core.config import settings


class PyForgeClient:
    """HTTP client covering Auth, DB, Storage, Functions, AI, Realtime, Schedules, Secrets & Logs."""

    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = (base_url or settings.pyforge_url).rstrip("/")
        self._admin_token: str | None = None

    async def _request(
        self,
        method: str,
        path: str,
        *,
        admin: bool = False,
        token: str | None = None,
        retry_auth: bool = True,
        **kwargs: Any,
    ) -> httpx.Response:
        headers = dict(kwargs.pop("headers", None) or {})
        if admin:
            if not self._admin_token:
                await self.login_admin()
            headers["Authorization"] = f"Bearer {self._admin_token}"
        elif token:
            headers["Authorization"] = f"Bearer {token}"

        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.request(
                method,
                f"{self.base_url}{path}",
                headers=headers,
                **kwargs,
            )

        if admin and retry_auth and resp.status_code == 401:
            self._admin_token = None
            await self.login_admin()
            return await self._request(method, path, admin=True, retry_auth=False, **kwargs)

        return resp

    # ── Core Health & Admin Auth ──────────────────────────────────────────────
    async def health(self) -> dict[str, Any]:
        resp = await self._request("GET", "/api/health")
        resp.raise_for_status()
        return dict(resp.json())

    async def login_admin(self) -> str:
        async with httpx.AsyncClient(timeout=15.0) as client:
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

    # ── Engine 1: Auth ────────────────────────────────────────────────────────
    async def list_users_count(self) -> int:
        resp = await self._request("GET", "/api/auth/users", admin=True, params={"limit": 1})
        if resp.status_code != 200:
            return 0
        return int(resp.json().get("pagination", {}).get("total", 0))

    async def register_user(self, email: str, password: str, name: str | None = None) -> dict[str, Any]:
        body: dict[str, Any] = {"email": email, "password": password}
        if name:
            body["name"] = name
        resp = await self._request("POST", "/api/auth/users", json=body)
        if resp.status_code >= 400:
            raise ValueError(resp.json().get("message", "Registration failed"))
        return dict(resp.json())

    async def login_user(self, email: str, password: str) -> dict[str, Any]:
        resp = await self._request(
            "POST",
            "/api/auth/sessions",
            json={"method": "password", "email": email, "password": password},
        )
        if resp.status_code >= 400:
            raise ValueError(resp.json().get("message", "Invalid credentials"))
        return dict(resp.json())

    async def ensure_demo_user(self, email: str, password: str, name: str) -> dict[str, Any]:
        try:
            return await self.login_user(email, password)
        except ValueError:
            with suppress(ValueError):
                await self.register_user(email, password, name)
            return await self.login_user(email, password)

    async def current_user(self, token: str) -> dict[str, Any]:
        resp = await self._request("GET", "/api/auth/sessions/current", token=token)
        resp.raise_for_status()
        return dict(resp.json())

    # ── Engine 2: Database ────────────────────────────────────────────────────
    async def list_tables(self) -> list[str]:
        resp = await self._request("GET", "/api/database/tables", admin=True)
        resp.raise_for_status()
        return list(resp.json())

    async def create_table(self, table_name: str, columns: list[dict[str, Any]]) -> None:
        resp = await self._request(
            "POST",
            "/api/database/tables",
            admin=True,
            json={"tableName": table_name, "columns": columns, "rlsEnabled": True},
        )
        if resp.status_code not in (200, 201, 409):
            resp.raise_for_status()

    async def list_records(
        self,
        table: str,
        *,
        limit: int = 200,
        sort: str | None = None,
        filter_column: str | None = None,
        filter_value: str | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit}
        if sort:
            params["sort"] = sort
        if filter_column and filter_value is not None:
            params["filterColumn"] = filter_column
            params["filterValue"] = filter_value
        resp = await self._request(
            "GET", f"/api/database/admin/tables/{table}/records", admin=True, params=params
        )
        if resp.status_code not in (200, 206):
            return []
        data = resp.json()
        return list(data) if isinstance(data, list) else []

    async def create_records(self, table: str, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        resp = await self._request(
            "POST", f"/api/database/admin/tables/{table}/records", admin=True, json=records
        )
        resp.raise_for_status()
        data = resp.json()
        return list(data) if isinstance(data, list) else [dict(data)]

    async def update_record(self, table: str, pk_keys: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
        resp = await self._request(
            "PATCH",
            f"/api/database/admin/tables/{table}/records",
            admin=True,
            json={"pkKeys": pk_keys, "data": data},
        )
        resp.raise_for_status()
        return dict(resp.json())

    async def delete_records(self, table: str, pk_keys: list[dict[str, Any]]) -> int:
        resp = await self._request(
            "DELETE",
            f"/api/database/admin/tables/{table}/records",
            admin=True,
            json={"pkKeys": pk_keys},
        )
        resp.raise_for_status()
        return int(resp.json().get("deletedCount", 0))

    # ── Engine 3: Storage ─────────────────────────────────────────────────────
    async def list_buckets(self) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/storage/buckets", admin=True)
        resp.raise_for_status()
        return list(resp.json())

    async def create_bucket(self, bucket_name: str, is_public: bool = True) -> None:
        resp = await self._request(
            "POST",
            "/api/storage/buckets",
            admin=True,
            json={"bucketName": bucket_name, "isPublic": is_public},
        )
        if resp.status_code not in (200, 201, 409):
            resp.raise_for_status()

    async def list_objects(self, bucket: str) -> list[dict[str, Any]]:
        resp = await self._request(
            "GET", f"/api/storage/buckets/{bucket}/objects", admin=True, params={"limit": 200}
        )
        if resp.status_code != 200:
            return []
        return list(resp.json().get("data", []))

    async def upload_object(
        self, bucket: str, key: str, content: bytes, content_type: str = "text/markdown"
    ) -> dict[str, Any]:
        resp = await self._request(
            "PUT",
            f"/api/storage/buckets/{bucket}/objects/{key}",
            admin=True,
            files={"file": (key, content, content_type)},
        )
        resp.raise_for_status()
        return dict(resp.json())

    async def download_object(self, bucket: str, key: str) -> httpx.Response:
        return await self._request("GET", f"/api/storage/buckets/{bucket}/objects/{key}", admin=True)

    async def delete_object(self, bucket: str, key: str) -> dict[str, Any]:
        resp = await self._request("DELETE", f"/api/storage/buckets/{bucket}/objects/{key}", admin=True)
        resp.raise_for_status()
        return dict(resp.json())

    # ── Engine 4: Python Edge Functions ───────────────────────────────────────
    async def list_functions(self) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/functions", admin=True)
        if resp.status_code != 200:
            return []
        data = resp.json()
        return list(data.get("functions", [])) if isinstance(data, dict) else []

    async def upsert_function(self, slug: str, name: str, description: str, code: str) -> dict[str, Any]:
        existing = await self.list_functions()
        if any(f.get("slug") == slug for f in existing):
            resp = await self._request(
                "PUT",
                f"/api/functions/{slug}",
                admin=True,
                json={"name": name, "description": description, "code": code, "status": "active"},
            )
        else:
            resp = await self._request(
                "POST",
                "/api/functions",
                admin=True,
                json={"slug": slug, "name": name, "description": description, "code": code, "status": "active"},
            )
        resp.raise_for_status()
        return dict(resp.json())

    async def invoke_function(self, slug: str, payload: dict[str, Any]) -> dict[str, Any]:
        resp = await self._request("POST", f"/functions/{slug}", json=payload)
        resp.raise_for_status()
        return dict(resp.json())

    # ── Engine 5: AI Model Gateway ────────────────────────────────────────────
    async def list_ai_models(self) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/ai/models", admin=True)
        if resp.status_code != 200:
            return []
        data = resp.json()
        return list(data) if isinstance(data, list) else list(data.get("models", []))

    async def ai_chat(self, model: str, messages: list[dict[str, Any]]) -> dict[str, Any]:
        resp = await self._request(
            "POST",
            "/api/ai/chat/completion",
            admin=True,
            json={"model": model, "messages": messages},
        )
        resp.raise_for_status()
        return dict(resp.json())

    # ── Engine 6: Realtime Channels ───────────────────────────────────────────
    async def list_channels(self) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/realtime/channels", admin=True)
        if resp.status_code != 200:
            return []
        data = resp.json()
        return list(data) if isinstance(data, list) else []

    async def ensure_channel(self, pattern: str, description: str) -> None:
        channels = await self.list_channels()
        if any(c.get("pattern") == pattern for c in channels):
            return
        resp = await self._request(
            "POST",
            "/api/realtime/channels",
            admin=True,
            json={"pattern": pattern, "description": description, "enabled": True},
        )
        if resp.status_code not in (200, 201, 409):
            resp.raise_for_status()

    # ── Engine 7: Cron Schedules ──────────────────────────────────────────────
    async def list_schedules(self) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/schedules", admin=True)
        if resp.status_code != 200:
            return []
        data = resp.json()
        return list(data) if isinstance(data, list) else []

    async def ensure_schedule(
        self, name: str, cron_schedule: str, function_url: str, http_method: str = "POST"
    ) -> None:
        schedules = await self.list_schedules()
        if any(s.get("name") == name for s in schedules):
            return
        resp = await self._request(
            "POST",
            "/api/schedules",
            admin=True,
            json={
                "name": name,
                "cronSchedule": cron_schedule,
                "functionUrl": function_url,
                "httpMethod": http_method,
            },
        )
        if resp.status_code not in (200, 201, 409):
            resp.raise_for_status()

    # ── Engine 8: Secrets & Audit/System Logs ─────────────────────────────────
    async def list_secrets(self) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/secrets", admin=True)
        if resp.status_code != 200:
            return []
        return list(resp.json().get("secrets", []))

    async def ensure_secret(self, key: str, value: str) -> None:
        secrets = await self.list_secrets()
        if any(s.get("key") == key for s in secrets):
            return
        resp = await self._request(
            "POST", "/api/secrets", admin=True, json={"key": key, "value": value}
        )
        if resp.status_code not in (200, 201, 409):
            resp.raise_for_status()

    async def list_audit_logs(self, limit: int = 15) -> list[dict[str, Any]]:
        resp = await self._request("GET", "/api/logs/audits", admin=True, params={"limit": limit})
        if resp.status_code not in (200, 206):
            return []
        data = resp.json()
        if isinstance(data, list):
            return list(data)
        return list(data.get("data", [])) if isinstance(data, dict) else []

    async def list_function_logs(self, limit: int = 15) -> list[dict[str, Any]]:
        resp = await self._request(
            "GET", "/api/logs/function.logs", admin=True, params={"limit": limit}
        )
        if resp.status_code != 200:
            return []
        return list(resp.json().get("logs", []))


pyforge_client = PyForgeClient()
