"""FastAPI dependency injectors mirroring Langflow lfx.services.deps."""

from __future__ import annotations

from src.engine.authorization.guards import authz_guard
from src.engine.events.event_manager import event_manager
from src.engine.services.manager import service_manager
from src.engine.services.schema import ServiceType
from src.infra.pyforge_client import pyforge_client


def configure_services() -> None:
    service_manager.register(ServiceType.PYFORGE_CLIENT, pyforge_client)
    service_manager.register(ServiceType.AUTHZ_SERVICE, authz_guard)
    service_manager.register(ServiceType.EVENT_MANAGER, event_manager)


def get_pyforge_service():
    try:
        return service_manager.get(ServiceType.PYFORGE_CLIENT)
    except KeyError:
        return pyforge_client


def get_authz_service():
    try:
        return service_manager.get(ServiceType.AUTHZ_SERVICE)
    except KeyError:
        return authz_guard


def get_event_manager():
    try:
        return service_manager.get(ServiceType.EVENT_MANAGER)
    except KeyError:
        return event_manager
