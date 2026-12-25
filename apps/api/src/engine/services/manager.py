"""Thread-safe ServiceManager DI registry inspired by Langflow lfx.services.manager."""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

from src.engine.services.schema import ServiceType


class ServiceManager:
    """Centralized singleton registry supporting factories, overrides, and clean test resets."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._instances: dict[ServiceType, Any] = {}
        self._factories: dict[ServiceType, Callable[[], Any]] = {}

    def register(self, service_type: ServiceType, instance: Any) -> None:
        with self._lock:
            self._instances[service_type] = instance

    def register_factory(self, service_type: ServiceType, factory: Callable[[], Any]) -> None:
        with self._lock:
            self._factories[service_type] = factory

    def get(self, service_type: ServiceType) -> Any:
        with self._lock:
            if service_type in self._instances:
                return self._instances[service_type]
            if service_type in self._factories:
                instance = self._factories[service_type]()
                self._instances[service_type] = instance
                return instance
        raise KeyError(f"Service '{service_type.value}' is not registered in ServiceManager")

    def reset(self) -> None:
        with self._lock:
            self._instances.clear()


service_manager = ServiceManager()
