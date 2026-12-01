"""In-memory command plane for virtual lab nodes only.

No sockets, HTTP clients, ADB, shell, process control, or host-device APIs.
Commands can affect only SimulationEngine.hosts.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .detector import score_host
from .engine import SimulationEngine
from .model import HostStatus, LabEvent

class LabCommand(str, Enum):
    STATUS = "status"
    SCAN = "scan"
    ISOLATE = "isolate"
    RELEASE = "release"

@dataclass(frozen=True)
class CommandResult:
    command: str
    target: str
    ok: bool
    message: str
    data: dict[str, Any]

class VirtualCommandPlane:
    """Dispatch operator commands to synthetic nodes in one process."""
    def __init__(self, engine: SimulationEngine):
        self.engine = engine
        self.audit: list[CommandResult] = []

    def dispatch(self, command: LabCommand | str, target: str) -> CommandResult:
        try:
            action = LabCommand(command)
        except ValueError:
            return self._record(CommandResult(str(command), target, False, "unsupported lab command", {}))
        host = self.engine.hosts.get(target)
        if host is None:
            return self._record(CommandResult(action.value, target, False, "unknown virtual node", {}))
        if action is LabCommand.STATUS:
            return self._record(CommandResult(action.value, target, True, "virtual node status",
                {"status": host.status.value, "neighbors": list(host.neighbors)}))
        if action is LabCommand.SCAN:
            score, reasons = score_host(host, len(host.neighbors))
            return self._record(CommandResult(action.value, target, True, "synthetic behavior scan complete",
                {"score": score, "reasons": reasons}))
        if action is LabCommand.ISOLATE:
            host.status = HostStatus.QUARANTINED
            host.quarantined_tick = self.engine.tick
            self.engine.events.append(LabEvent(self.engine.tick, target, "operator_isolate",
                "Operator isolated virtual node in lab"))
            return self._record(CommandResult(action.value, target, True, "virtual node isolated",
                {"status": host.status.value}))
        if action is LabCommand.RELEASE:
            if host.status != HostStatus.QUARANTINED:
                return self._record(CommandResult(action.value, target, False, "node is not quarantined",
                    {"status": host.status.value}))
            host.status = HostStatus.CLEAN
            host.quarantined_tick = None
            self.engine.events.append(LabEvent(self.engine.tick, target, "operator_release",
                "Operator released virtual node in lab"))
            return self._record(CommandResult(action.value, target, True, "virtual node released",
                {"status": host.status.value}))
        raise AssertionError("unreachable command")

    def broadcast(self, command: LabCommand | str) -> list[CommandResult]:
        """Apply a command to every virtual node, never to real devices."""
        return [self.dispatch(command, host_id) for host_id in sorted(self.engine.hosts)]

    def _record(self, result: CommandResult) -> CommandResult:
        self.audit.append(result)
        return result
