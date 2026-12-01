from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class HostStatus(str, Enum):
    CLEAN = "clean"
    INFECTED = "infected"
    QUARANTINED = "quarantined"


@dataclass
class VirtualHost:
    host_id: str
    neighbors: list[str] = field(default_factory=list)
    status: HostStatus = HostStatus.CLEAN
    synthetic_file_changes: int = 0
    synthetic_autorun_events: int = 0
    infection_tick: int | None = None
    quarantined_tick: int | None = None


@dataclass(frozen=True)
class LabEvent:
    tick: int
    host_id: str
    kind: str
    detail: str


@dataclass
class SimulationConfig:
    host_count: int = 12
    steps: int = 8
    spread_probability: float = 0.35
    detection_threshold: int = 5
    seed: int = 7

    def validate(self) -> None:
        if self.host_count < 2:
            raise ValueError("host_count must be at least 2")
        if self.steps < 1:
            raise ValueError("steps must be at least 1")
        if not 0.0 <= self.spread_probability <= 1.0:
            raise ValueError("spread_probability must be between 0 and 1")
        if self.detection_threshold < 1:
            raise ValueError("detection_threshold must be positive")


@dataclass
class SimulationReport:
    config: dict[str, Any]
    hosts: list[dict[str, Any]]
    events: list[dict[str, Any]]
    summary: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
