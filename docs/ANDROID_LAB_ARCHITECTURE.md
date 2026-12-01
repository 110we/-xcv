# Android Lab Architecture

## Initial scaffold
The Android app is a visible, user-launched companion. Its first iteration is local-only and manipulates synthetic lab state.

## Planned safe extensions
1. Pairing screen with explicit operator approval.
2. Authenticated TLS command channel for a separately operated lab server.
3. Allowlisted commands: status, start/stop synthetic run, export diagnostic bundle.
4. Append-only local audit log.
5. Emergency disconnect and local stop control.

## Explicit exclusions
No self-replication, exploit delivery, stealth, persistence, credential collection, destructive payloads, real-device lockout, or commands that disable recovery or security controls.
