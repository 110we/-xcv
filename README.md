# VANTHEX-LAB

A defensive, fully in-memory malware-behavior simulation lab. This project models propagation graphs, synthetic file events, detection signals, and quarantine decisions without touching the host filesystem, network, processes, startup configuration, or real devices.

> **Safety boundary:** all hosts, files, contacts, and events are virtual data structures. The simulator has no networking or host-file APIs. It cannot self-replicate or execute payloads.

## Features

- Deterministic, seeded propagation simulation over a synthetic host graph.
- Virtual file catalogue and simulated file-modification events.
- Rule-based detector with explainable indicators.
- Quarantine state and incident timeline.
- Named, abstract behavior profiles (worm-like, locker-like, botnet-like, mixed) for controlled training scenarios.
- In-memory virtual command plane: status, scan, isolate, release, and lab-only broadcast.
- Android companion test plan for a visible, local-only dashboard.
- JSON report export to stdout or a user-selected report path.
- Unit tests; Python 3.10+, standard library only.

## Quick start

```bash
python -m vanthex_lab --hosts 12 --steps 8 --seed 7
python -m unittest discover -s tests -v
```

Optional report file:

```bash
python -m vanthex_lab --hosts 20 --steps 10 --seed 42 --report report.json
```

The report path is an explicit output chosen by the operator. The simulator never reads or modifies any other files.

## Model

Each synthetic host has a status: `clean`, `infected`, or `quarantined`. At each tick, infected hosts may expose connected clean hosts according to the configured probability. The detector scores synthetic indicators (rapid file-change bursts, suspicious autorun-like *simulation events*, and unusual fan-out). A threshold crossing quarantines the virtual host.

No real malware code, exploit, persistence mechanism, credential collection, evasion, or network transmission is implemented.

## Layout

- `vanthex_lab/model.py` — typed simulation state.
- `vanthex_lab/engine.py` — deterministic simulation engine.
- `vanthex_lab/detector.py` — defensive scoring and quarantine.
- `vanthex_lab/profiles.py` — non-operational synthetic behavior presets.
- `vanthex_lab/control_plane.py` — in-memory commands for virtual nodes only.
- `vanthex_lab/cli.py` — command-line interface.
- `tests/` — unit tests.


## Android lab companion

The `android-lab-companion` branch contains the Android research console, bounded BLE advertisement discovery, and a read-only private-LAN TCP/5555 exposure check. The LAN check is limited to the first 32 hosts of an operator-entered private `/24` prefix and does not send ADB protocol data, pair, authenticate, or execute commands. This is source code only; an APK build and device test have not yet been verified.
