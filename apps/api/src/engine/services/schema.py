"""ServiceType enum mirroring Langflow lfx.services.schema."""

from __future__ import annotations

from enum import StrEnum


class ServiceType(StrEnum):
    PYFORGE_CLIENT = "pyforge_client"
    DOCUMENT_SERVICE = "document_service"
    ANALYZER_SERVICE = "analyzer_service"
    COPILOT_SERVICE = "copilot_service"
    COMPLIANCE_SERVICE = "compliance_service"
    WORKFLOW_SERVICE = "workflow_service"
    AUTHZ_SERVICE = "authz_service"
    EVENT_MANAGER = "event_manager"
