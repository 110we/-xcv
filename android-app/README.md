# Android companion scaffold

A visible, user-launched Android dashboard for the VANTHEX-LAB defensive research project.

## Implemented source features
- Native Android Activity and local lab dashboard.
- Start/stop a local in-app session.
- Synthetic propagation events and virtual-node isolate/release logging.
- In-app lock-screen training overlay with an always-visible recovery action; it does not lock Android.
- Opt-in BLE discovery for up to 10 seconds, reading public advertisements only (advertised name, RSSI, and service UUIDs).
- Runtime permission handling for BLE discovery on supported Android versions.

## Not implemented yet
- LAN device discovery and ADB exposure assessment.
- CVE/version correlation and non-destructive vulnerability checks.
- Explicitly authorized device enrollment or remote diagnostics.
- APK build and device validation.

## Safety boundaries
No device-admin APIs, real device lockout, boot persistence, self-replication, exploit delivery, ADB pairing bypass, arbitrary shell execution, credential collection, or remote command channel. BLE scanning does not pair, connect, or write to devices.

## Build
Open the repository in Android Studio with JDK 17 and Android SDK 35, or run:

```bash
gradle :android-app:assembleDebug
```

Expected output:
`android-app/build/outputs/apk/debug/android-app-debug.apk`

This source scaffold has not yet been built or tested in CI.
