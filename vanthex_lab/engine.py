from __future__ import annotations

import random
from dataclasses import asdict
from typing import Iterable

from .detector import should_quarantine
from .model import HostStatus, LabEvent, SimulationConfig, SimulationReport, VirtualHost


class SimulationEngine:
    """A deterministic graph simulation. It has no host OS or network integration."""

    def __init__(self, config: SimulationConfig):
        config.validate()
        self.config = config
        self.rng = random.Random(config.seed)
        self.hosts = self._build_hosts(config.host_count)
        self.events: list[LabEvent] = []
        self.tick = 0

    def _build_hosts(self, count: int) -> dict[str, VirtualHost]:
        hosts = {f"node-{i:03d}": VirtualHost(host_id=f"node-{i:03d}") for i in range(count)}
        ids = list(hosts)
        # A ring ensures every node is reachable; extra edges create varied fan-out.
        for i, host_id in enumerate(ids):
            left, right = ids[(i - 1) % count], ids[(i + 1) % count]
            hosts[host_id].neighbors = sorted({left, right})
        for i in range(0, count - 3, 4):
            a, b = ids[i], ids[i + 3]
            hosts[a].neighbors = sorted(set(hosts[a].neighbors + [b]))
            hosts[b].neighbors = sorted(set(hosts[b].neighbors + [a]))
        return hosts

    def seed_simulation(self, host_id: str | None = None) -> str:
        selected = host_id or "node-000"
        if selected not in self.hosts:
            raise ValueError(f"unknown virtual host: {selected}")
        host = self.hosts[selected]
        host.status = HostStatus.INFECTED
        host.infection_tick = 0
        self.events.append(LabEvent(0, selected, "seed", "Synthetic initial infection"))
        return selected

    def _simulate_behavior(self, host: VirtualHost) -> None:
        # These counters are abstract event values, not actual file or startup operations.
        host.synthetic_file_changes += self.rng.randint(1, 3)
        if self.rng.random() < 0.25:
            host.synthetic_autorun_events += 1
            self.events.append(LabEvent(self.tick, host.host_id, "indicator", "Simulated autorun-like event"))

    def _detect_and_contain(self, host: VirtualHost) -> None:
        quarantine, score, reasons = should_quarantine(
            host, len(host.neighbors), self.config.detection_threshold
        )
        self.events.append(LabEvent(
            self.tick, host.host_id, "scan",
            f"defensive score={score}; reasons={', '.join(reasons) if reasons else 'none'}"
        ))
        if quarantine:
            host.status = HostStatus.QUARANTINED
            host.quarantined_tick = self.tick
            self.events.append(LabEvent(self.tick, host.host_id, "quarantine", "Contained in virtual lab"))

    def step(self) -> None:
        self.tick += 1
        newly_infected: list[str] = []
        for host in list(self.hosts.values()):
            if host.status != HostStatus.INFECTED:
                continue
            self._simulate_behavior(host)
            for neighbor_id in host.neighbors:
                neighbor = self.hosts[neighbor_id]
                if neighbor.status == HostStatus.CLEAN and self.rng.random() < self.config.spread_probability:
                    newly_infected.append(neighbor_id)
            self._detect_and_contain(host)

        # Apply infection after iteration so a host cannot spread twice in one tick.
        for host_id in sorted(set(newly_infected)):
            host = self.hosts[host_id]
            if host.status == HostStatus.CLEAN:
                host.status = HostStatus.INFECTED
                host.infection_tick = self.tick
                self.events.append(LabEvent(self.tick, host_id, "infection", "Synthetic graph exposure"))

    def run(self) -> SimulationReport:
        if not any(h.status == HostStatus.INFECTED for h in self.hosts.values()):
            self.seed_simulation()
        for _ in range(self.config.steps):
            if not any(h.status == HostStatus.INFECTED for h in self.hosts.values()):
                break
            self.step()

        host_rows = []
        for host in self.hosts.values():
            row = asdict(host)
            row["status"] = host.status.value
            host_rows.append(row)

        counts = {status.value: sum(h.status == status for h in self.hosts.values()) for status in HostStatus}
        return SimulationReport(
            config=asdict(self.config),
            hosts=host_rows,
            events=[asdict(event) for event in self.events],
            summary=counts,
        )
