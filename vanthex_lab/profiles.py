"""Named, abstract behavior presets for simulation only."""
from dataclasses import dataclass

@dataclass(frozen=True)
class BehaviorProfile:
    name: str
    description: str
    spread_probability: float
    file_change_min: int
    file_change_max: int
    autorun_event_probability: float
    fanout_label: str

PROFILES: dict[str, BehaviorProfile] = {
    "worm-like": BehaviorProfile("worm-like", "Fast graph propagation pattern", 0.55, 1, 2, 0.10, "high fan-out"),
    "locker-like": BehaviorProfile("locker-like", "Synthetic file-change burst pattern", 0.18, 3, 6, 0.08, "low fan-out"),
    "botnet-like": BehaviorProfile("botnet-like", "Distributed beacon-like event pattern", 0.30, 1, 3, 0.35, "distributed"),
    "mixed": BehaviorProfile("mixed", "Combined abstract indicators for training", 0.35, 1, 4, 0.25, "mixed"),
}

def get_profile(name: str) -> BehaviorProfile:
    try:
        return PROFILES[name]
    except KeyError as exc:
        raise ValueError(f"unknown profile {name!r}; choose from: {', '.join(PROFILES)}") from exc
