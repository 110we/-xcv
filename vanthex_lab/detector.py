from __future__ import annotations

from .model import HostStatus, VirtualHost


def score_host(host: VirtualHost, neighbor_count: int) -> tuple[int, list[str]]:
    """Score synthetic behavior only; this function inspects no real system state."""
    score = 0
    reasons: list[str] = []

    if host.synthetic_file_changes >= 4:
        score += 2
        reasons.append("synthetic file-change burst")
    if host.synthetic_autorun_events >= 1:
        score += 3
        reasons.append("simulated autorun-like event")
    if neighbor_count >= 4 and host.status == HostStatus.INFECTED:
        score += 1
        reasons.append("high simulated contact fan-out")

    return score, reasons


def should_quarantine(host: VirtualHost, neighbor_count: int, threshold: int) -> tuple[bool, int, list[str]]:
    score, reasons = score_host(host, neighbor_count)
    return score >= threshold, score, reasons
