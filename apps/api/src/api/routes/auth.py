"""Auth router delegating directly to PyForge RS256 JWT Auth."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Header, HTTPException

from src.core.config import DEMO_EMAIL, DEMO_NAME, DEMO_PASSWORD
from src.infra.pyforge_client import pyforge_client
from src.schemas.api import AuthLoginRequest, AuthRegisterRequest

router = APIRouter(prefix="/auth")


@router.post("/register", status_code=201)
async def register(body: AuthRegisterRequest) -> dict[str, Any]:
    try:
        return await pyforge_client.register_user(body.email, body.password, body.name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login")
async def login(body: AuthLoginRequest) -> dict[str, Any]:
    try:
        return await pyforge_client.login_user(body.email, body.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.post("/demo")
async def demo_login() -> dict[str, Any]:
    return await pyforge_client.ensure_demo_user(DEMO_EMAIL, DEMO_PASSWORD, DEMO_NAME)


@router.get("/me")
async def me(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.split(" ", 1)[1].strip()
    try:
        return await pyforge_client.current_user(token)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired token") from exc
