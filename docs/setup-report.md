# AirPods Pro 3 on Debian 13 and XFCE: setup guide

This guide explains the architecture, scope and targeted MT6639 workaround.
It does not include the original private machine-validation record.

## Architecture and desktop integration

Ordinary audio and AirPods-specific controls follow separate paths.
Applications send audio through PulseAudio, BlueZ and the kernel Bluetooth
drivers. Stereo playback uses A2DP; microphone input uses a hands-free
profile, which changes the available playback mode.

The project uses the pinned modified LibrePods daemon from
[omarchy-pods](https://github.com/thisisgm/omarchy-pods) for AirPods controls.
The upstream [LibrePods source](https://github.com/librepods-org/librepods)
is also pinned for comparison. Exact revisions and their licenses are
recorded in [sources.lock.json](../sources.lock.json) and [NOTICE.md](../NOTICE.md).
The GTK 3 tray reads the daemon's status file and sends a control command
when a setting changes. A headless daemon and a separate tray process run
as user services. XFCE autostart supplies the display environment.

```mermaid
flowchart LR
    Apps --> PulseAudio --> BlueZ
    Tray[XFCE GTK tray] -->|Commands| Daemon[LibrePods daemon]
    Daemon -->|Status JSON| Tray
    Daemon -->|AirPods controls| Bluetooth[Linux Bluetooth stack]
    BlueZ --> Bluetooth
    Bluetooth --> Driver[btusb and btmtk]
    Driver --> Radio[Bluetooth radio]
    Radio --> AirPods[AirPods]
```

## Isolate playback problems

If sound becomes intermittent or silent, distinguish the ordinary audio
path from the AirPods control link before changing the desktop or kernel.
Check routing, mute and volume, and compare standard SBC stereo with other
supported codecs. Where appropriate, stop the daemon and tray temporarily
to test ordinary Bluetooth audio. PulseAudio skips, underruns and SBC bitpool
changes are clues, not proof of the root cause.

If the system has multiple adapters, identify the intended controller by its
USB vendor and product IDs instead of a fixed HCI index. Compare an
independent known-working Bluetooth path where possible. A successful
control connection does not prove audible playback.

## Targeted MT6639 correction

On the ASUS ROG Crosshair X870E Hero, the MT7927/MT6639 Bluetooth function
appears as USB ID `0489:e13a`. Its USB appearance does not mean it is an
external dongle. Two specific issues can prevent the onboard radio from
initializing on the affected Debian kernel releases:

- The required firmware payload can be missing from the installed packages.
- The stock `btusb` driver can lack the board's specific device-ID entry.
  Generic USB Bluetooth matching does not select the needed MediaTek setup
  path.

The [firmware procedure](mt6639-firmware.md) prepares a payload from an
official vendor archive with a verified checksum. The Windows installer
is not run. The [driver procedure](mt6639-driver.md) adds only the missing
device-ID quirk, using existing MediaTek setup logic in the upstream driver.
Source hashes and the exact kernel scope are checked before module installation.

This workaround is distinct from the XFCE tray. Do not apply it when the
stock driver and firmware already support your adapter. A matching module
build is not proof that the radio initializes; check the loaded module,
controller state, pairing and actual sound as separate acceptance conditions.
The independent public [motherboard fix](https://github.com/tbols2721/asus-x870e-hero-bluetooth-fix)
provides related read-only diagnostic tooling.

## Operation, rollback and maintenance

Use the [README](../README.md) for the user-level build and installation.
The firmware and driver procedures are separate privileged operations.
On the affected stock kernels, removing the driver override also removes
the device-ID correction; Bluetooth devices may disconnect during driver reload.

- `./scripts/uninstall` removes the user integration and restores backed-up
  files where safe. Keep the private ignored installation manifest.
- `sudo ./scripts/remove-mt6639-driver` removes the DKMS override and attempts
  to reload the stock driver. It retains the firmware.
- The workaround disables automatic installation into later kernels. Review
  the stock driver and matching kernel source first.
- The driver installer refuses an enabled Secure Boot configuration; it does
  not configure module signing.

See [operations.md](operations.md) for diagnostic commands and
[validation.md](validation.md) for an acceptance checklist. Keep local
device state, pairing keys, raw logs, screenshots and audio out of public
reports.
