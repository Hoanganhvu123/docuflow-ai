"""Typed Component base class mirroring Langflow's lfx.custom.Component pattern."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ComponentField:
    name: str
    display_name: str
    field_type: str = "string"
    description: str = ""


class Component(ABC):
    """Base workflow component with explicit typed inputs, outputs, and async execution."""

    component_type: str
    display_name: str
    description: str
    category: str
    icon: str
    inputs: list[ComponentField] = []
    outputs: list[ComponentField] = []

    def spec(self) -> dict[str, Any]:
        return {
            "componentType": self.component_type,
            "displayName": self.display_name,
            "description": self.description,
            "category": self.category,
            "icon": self.icon,
            "inputs": [
                {
                    "name": f.name,
                    "displayName": f.display_name,
                    "type": f.field_type,
                    "description": f.description,
                }
                for f in self.inputs
            ],
            "outputs": [
                {
                    "name": f.name,
                    "displayName": f.display_name,
                    "type": f.field_type,
                    "description": f.description,
                }
                for f in self.outputs
            ],
        }

    @abstractmethod
    async def run(self, ctx: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


@dataclass
class ComponentRegistry:
    _items: dict[str, Component] = field(default_factory=dict)

    def register(self, component: Component) -> None:
        self._items[component.component_type] = component

    def get(self, component_type: str) -> Component:
        if component_type not in self._items:
            raise KeyError(f"Unknown workflow component: '{component_type}'")
        return self._items[component_type]

    def list_specs(self) -> list[dict[str, Any]]:
        return [c.spec() for c in self._items.values()]
