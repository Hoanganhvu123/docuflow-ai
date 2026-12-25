"""Langflow-style RBAC authorization guards: (subject, domain, object, action)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from fastapi import HTTPException

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "viewer": {
        "document:read",
        "workflow:read",
        "compliance:read",
    },
    "counsel": {
        "document:read",
        "document:write",
        "workflow:read",
        "workflow:execute",
        "analyzer:execute",
        "copilot:execute",
        "compliance:read",
    },
    "admin": {
        "*:*",
        "document:read",
        "document:write",
        "document:delete",
        "workflow:read",
        "workflow:execute",
        "analyzer:execute",
        "copilot:execute",
        "compliance:read",
        "secret:read",
    },
}


class AuthorizationGuard:
    """Evaluates (subject, domain, object, action) policies and records audit decisions."""

    def __init__(self) -> None:
        self.decisions: list[dict[str, Any]] = []

    def check(
        self,
        *,
        role: str,
        subject: str,
        domain: str,
        resource: str,
        action: str,
    ) -> bool:
        perms = ROLE_PERMISSIONS.get(role, set())
        resource_type = resource.split(":", 1)[0]
        allowed = "*:*" in perms or f"{resource_type}:{action}" in perms
        self.decisions.append(
            {
                "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                "subject": subject,
                "role": role,
                "domain": domain,
                "object": resource,
                "action": action,
                "allowed": allowed,
            }
        )
        if len(self.decisions) > 100:
            self.decisions = self.decisions[-100:]
        return allowed

    def ensure_permission(
        self,
        *,
        role: str,
        subject: str,
        domain: str,
        resource: str,
        action: str,
    ) -> None:
        if not self.check(
            role=role,
            subject=subject,
            domain=domain,
            resource=resource,
            action=action,
        ):
            raise HTTPException(
                status_code=403,
                detail=f"Permission denied: {role} cannot perform {action} on {resource} in {domain}",
            )

    def policy_snapshot(self) -> dict[str, Any]:
        return {
            "model": "(subject, domain, object, action)",
            "roles": {k: sorted(v) for k, v in ROLE_PERMISSIONS.items()},
            "recentDecisions": list(reversed(self.decisions[-20:])),
        }


authz_guard = AuthorizationGuard()
