# Android Lab Architecture

## Current implementation
The Android app is a visible, user-launched companion. Its current iteration operates local synthetic lab state and can read public BLE advertisements after an explicit runtime permission grant.

### BLE discovery
- User starts a bounded 10-second BLE scan.
- Inventory records advertised local name, RSSI, and advertised service UUIDs.
- The scanner stops automatically or through the Stop control.
- No pairing, GATT connection, characteristic reads/writes, device identity collection, or control is performed.

### LAN / ADB exposure audit
- Operator opens a dedicated LAN audit screen and enters a private IPv4 /24 prefix.
- The screen checks only hosts .1–.32 on TCP port 5555, using short timeouts and a low request rate.
- It sends no ADB protocol data, performs no pairing or authentication attempt, and executes no commands.
- A reachable port is an exposure indicator only; it does not prove that ADB is present or that a device is vulnerable.

## Planned safe extensions
1. LAN inventory for a user-selected lab subnet, with conservative rate limits and clear scan status.
2. ADB exposure assessment: detect reachable ADB endpoints and report exposure without attempting authentication, pairing bypass, shell access, or command execution.
3. Device fingerprinting from voluntarily exposed protocol/version data and configuration.
4. CVE/version correlation with source references and confidence labels.
5. Non-destructive checks that verify configuration or version conditions without delivering exploit payloads.
6. Explicit enrollment and operator approval for each managed test device.
7. Authenticated TLS command channel for a separately operated lab server.
8. Allowlisted diagnostic commands only: status, heartbeat, start/stop synthetic run, export diagnostic bundle.
9. Append-only audit log, emergency disconnect, and local stop control.

## Explicit exclusions
No self-replication, exploit delivery, stealth, persistence, credential collection, destructive payloads, real-device lockout, ADB or Bluetooth authorization bypass, arbitrary shell, or commands that disable recovery or security controls.
