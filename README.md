# AirPods Pro controls for XFCE

This repository configures LibrePods and the control interface from
[omarchy-pods](https://github.com/thisisgm/omarchy-pods) for Debian 13 with XFCE.
The modified LibrePods daemon owns the Bluetooth control connection. A small
GTK 3 application puts its battery readings and controls in the existing XFCE
notification area. The application watches the daemon's status file and starts
the control command only when a setting changes.

The Omarchy QML panel depends on Omarchy's desktop shell. This repository uses
the same daemon interface through a native XFCE tray menu. It runs one daemon
in headless mode, with a separate tray process.

Both source repositories are pinned Git submodules:

| Source | Role |
| --- | --- |
| `vendor/omarchy-pods` | Modified daemon with Pro 3 support, status JSON, and control commands |
| `vendor/librepods-upstream` | Upstream LibrePods source for comparison and future updates |

The pinned source revisions are recorded in `sources.lock.json`. The daemon
sources are unchanged. Their licenses remain in their respective submodules.

## Installation

From a fresh checkout, initialize the source repositories and install the Debian
build dependencies. The dependency installer requires sudo authentication.
It prevents package removals and retains the existing audio server.

```bash
git submodule update --init --recursive
./scripts/install-dependencies
./scripts/build
./scripts/install
systemctl --user enable --now librepods.service
~/.local/bin/airpods-xfce start
```

The build runs the daemon's CTest suite and the XFCE status tests before staging
the installation. Files go into `~/.local`, with an XFCE autostart entry under
`~/.config/autostart`. Original files and the installation manifest stay under
the ignored `local/` directory in this repository. Keep that directory to retain
the uninstall information.

The onboard MT7927/MT6639 adapter on supported ASUS systems may need additional support.
See [the firmware procedure](docs/mt6639-firmware.md) and
[the tested device-ID correction](docs/mt6639-driver.md). These procedures are
separate from the tray installation and use the two recorded Debian kernel ABIs.

The supplied daemon unit normally starts through `graphical-session.target`.
For XFCE sessions that do not activate that target, the installer changes its
startup target to `default.target`. The original daemon hardening remains in
place. XFCE autostart imports the display environment and starts the tray unit.

Pair the AirPods through Blueman. Wear both AirPods for the first control-link
test. Initial pairing can require several connection attempts while Bluetooth
service discovery completes. Trust the paired device in Blueman to support
later reconnection.

## Controls

Click the headphone icon in the notification area, or launch **AirPods Pro
controls** from the application menu. The menu shows separate left, right, and
case battery readings. Unknown readings remain labeled **Unknown**.

The connected device's capability flags determine which controls appear:
noise cancellation, transparency, adaptive listening, adaptive noise level,
conversation awareness, noise cancellation with one AirPod, and ear detection.
For Pro 3 devices whose reported capabilities exclude Off, the daemon does not offer that mode. GTK supplies
keyboard navigation through the menu and its submenus.

Case battery can remain unknown while the AirPods are being worn. Its value
depends on the last case packet received. The daemon pauses BLE scanning while
the control link is connected to avoid the audio interference documented by
omarchy-pods.

The daemon selects the playback profile available from the current audio
server. The project's reference platform is Debian 13 with XFCE and PulseAudio
17; SBC and SBC XQ may be available. The stereo and microphone profiles differ.
A working software status check does not establish sound or application-level
voice reliability.

For calls or browser voice input, use these terminal commands:

```bash
micOn
micOff
```

`micOn` saves the stereo codec, output volume, mute state, audio defaults, and
current stream routes. It selects the AirPods microphone and call output.
`micOff` removes the AirPods microphone by restoring stereo and the saved music
settings. Playback uses call quality while the microphone is enabled. Run
`micOn` before starting browser voice input, and stop voice input before `micOff`.
Select the system default or AirPods microphone in the browser application.

Both commands are installed by `scripts/install`. To add them to an existing
installation without rebuilding the daemon, run `./scripts/install --microphone-only`.
They live in `~/.local/bin`, which must be on the shell's `PATH`.

```bash
~/.local/bin/airpods-xfce menu
~/.local/bin/airpods-xfce status
~/.local/bin/librepods-ctl status
systemctl --user status librepods.service airpods-xfce-tray.service
journalctl --user -u librepods.service -u airpods-xfce-tray.service
```

Pairing keys stay in `~/.config/AirPodsTrayApp`, outside this repository. The
daemon creates that directory with mode 0700 and its settings file with mode
0600. Status files and the control socket also have owner-only access. Do not
commit machine settings or raw Bluetooth logs.

## Verification and removal

See `docs/validation.md` for the reference platform, offline tests and
hardware acceptance checklist. Store any local hardware-test results privately
in the ignored `local/` directory. This public edition includes no raw device
measurements, personal settings, or private repository history.

The [setup guide](docs/setup-report.md) explains the architecture, troubleshooting,
and fix. The [operations guide](docs/operations.md) documents pairing, profile
selection, microphone metering, and bounded transport captures. The complete
terminal helper is `scripts/airpods-tools`.

See [NOTICE.md](NOTICE.md) for credits to Kavish Devar and LibrePods, GM and
omarchy-pods, and the Linux and MT7927 contributors. Component licenses remain
with their sources. Related public projects include
[xfce-airpods](https://github.com/tbols2721/xfce-airpods) and the standalone
[motherboard fix](https://github.com/tbols2721/asus-x870e-hero-bluetooth-fix).

To remove the integration, run:

```bash
./scripts/uninstall
```

This stops the services and restores files from before the initial installation.
It keeps files that have changed since installation and reports their paths.
Pairing data and Debian packages are retained.

## Automated security checks

CI scans the committed snapshot with checksum-verified, redacted Gitleaks (not Git history). It parses tracked Python and shell code, runs Ruff's four unsafe-execution checks and ShellCheck error-level diagnostics. CodeQL covers ordinary Python source files and blocks high-severity or error-level results; extended or extensionless scripts are covered by the explicit syntax and Ruff checks, not a complete source audit. Synthetic tests run without hardware. The driver source-hash manifest, localized patch metadata and no-autoinstall flag are checked; no driver or firmware is fetched, installed, compiled or loaded. The two pinned Git submodule commits and declared URLs are checked against the lock; submodules are neither checked out nor scanned. There is no resolved Python package dependency graph for this tool; OS and external source dependencies are outside advisory-audit coverage. No device, installer or live system operation is run.
