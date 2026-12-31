# Validation and compatibility

## Reference platform

The implementation was developed for Debian 13, XFCE 4.20, X11, BlueZ
5.82 and PulseAudio 17.0, with AirPods Pro 3. The separate MT6639
Bluetooth workaround targets the exact kernel ABIs listed in
[mt6639-driver.md](mt6639-driver.md). Do not assume compatibility with a
different kernel, audio server, adapter or desktop session.

The original development included bounded hardware checks of stereo playback,
microphone input and daemon/tray integration. This edition does not include
machine-specific measurements or personal validation records. The physical
checks below are for the reader to repeat in their own environment; software
tests alone do not establish full-session audio reliability.

## Offline tests

From the repository root:

```bash
python3 -m unittest discover -s tests -v
```

The tests cover status schema and capability parsing, battery reporting,
and synthetic microphone-state save, restore and retry behavior. The
microphone tests mock device discovery and audio commands; they do not
access Bluetooth hardware. The build script also runs the pinned daemon's
CTest suite after initializing its Git submodule. Check desktop integration
and service units separately on an appropriate Linux development system.

## Hardware acceptance checklist

Perform these checks only on hardware you own and are permitted to configure.
Read the installation and rollback procedures before changing kernel modules.

1. Confirm the correct adapter by its USB vendor and product IDs; controller
   names may change after a reload. Confirm the firmware and driver initialize
   and that the controller becomes available to BlueZ.
2. Pair the intended AirPods through Blueman or the interactive pairing helper.
   Confirm the device is connected and its services are resolved.
3. Select standard SBC stereo, confirm that playback is routed to the intended
   output, and listen for clear sound in both ears. A RUNNING sink alone does not
   establish audible output.
4. Start the daemon and GTK tray, confirm the notification-area icon and
   battery status, and check the supported listening modes. Compare a mode's
   device readback, rather than assuming a sent command has succeeded.
5. Use the microphone meter in the hands-free profile. Confirm changing input
   levels without clipping. Do not retain audio recordings. Then restore stereo.
6. Verify that `micOn` saves the original settings once, and that `micOff`
   restores the previous codec, mute, volume, defaults and stream routes. If a
   device disconnects during restoration, verify that the private saved state
   remains available for a retry.
7. Check fresh graphical login, suspend/resume, longer-duration playback,
   browser or conferencing input selection, case-battery refresh and the
   physical listening-mode and ear-detection controls separately.

The meter reports the Linux input path, not acceptance by a specific calling
application. Use [operations.md](operations.md) for the command interface.

## Data hygiene

Pairing keys, Bluetooth addresses, local settings and restore snapshots, raw
logs, audio, screenshots, firmware binaries and compiled modules are not
part of this public edition. Review diagnostic output before sharing it.
