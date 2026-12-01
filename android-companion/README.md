# Android companion test plan

The Android companion is a local lab dashboard, not an agent that controls the phone.

## First-device test scope

- Display the synthetic node graph and event timeline.
- Start and stop an in-app simulation after an explicit user action.
- Send status, scan, and isolate commands to the in-process simulator only.
- Export a JSON lab report through Android's Storage Access Framework after the user chooses a destination.

## Explicit exclusions

- No hidden background service or silent startup.
- No boot receiver, accessibility-service abuse, device-admin enrollment, root access, or ADB control.
- No contacts, SMS, call logs, photos, files, location, microphone, camera, or credential access.
- No network listener, peer discovery, self-replication, or command channel to real devices.

## Proposed Android implementation

Use a Kotlin Activity with a visible foreground UI and a local repository layer. Keep all nodes synthetic and label the screen SIMULATION.

This document is a test plan, not a claim that an APK has already been built.
