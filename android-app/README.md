# Android companion scaffold

A visible, user-launched Android dashboard for the VANTHEX-LAB defensive research project.

## Current scope
- Native Android Activity and lab dashboard.
- Start/stop a local in-app session.
- Synthetic scan and virtual-node isolate/release event logging.
- No device-admin APIs, lock-task mode, boot receiver, accessibility service, package scanning, file access, or network command channel.

## Build
Open the repository in Android Studio with JDK 17 and Android SDK 35, or run:

```bash
gradle :android-app:assembleDebug
```

Expected output:
`android-app/build/outputs/apk/debug/android-app-debug.apk`

This scaffold has not yet been built or tested in CI.
