# Targeted MT6639 device-ID correction

The distribution's `btmtk` module already contains support for the MT6639 variant,
the zero-CHIPID workaround, the correct firmware filename, and firmware-section
filtering. The distribution's `btusb` module lacks the board's `0489:e13a` entry in
its quirks table. Generic USB Bluetooth matching therefore binds the interface
without selecting the MediaTek setup path.

The four-line patch adds that one device ID with `BTUSB_MEDIATEK` and
`BTUSB_WIDEBAND_SPEECH`. It changes no other USB device entries or driver logic.
Sources come from the upstream stable Linux v6.12.115 tag and are verified by
SHA-256 before the patch is applied.

The earlier reference builds targeted the following exact Debian header
sets and module source version:

| Kernel ABI | Patched module srcversion |
| --- | --- |
| `6.12.115+deb13.1-amd64` | `29AC947EAFB09F046C1A14A` |
| `6.12.116+deb13-amd64` | `29AC947EAFB09F046C1A14A` |

BTF debug metadata is omitted from this module build. Both builds completed
modpost and linked against their corresponding kernel symbol-version tables.
Successful compilation is a compatibility check, not proof of working radio
hardware or audio playback.

## Installation

The firmware must already be installed. Prepare the verified source tree and
run the installer from a desktop terminal:

```bash
./scripts/prepare-mt6639-driver
sudo ./scripts/install-mt6639-driver
```

The installer adds DKMS and the two exact kernel-header packages from Debian
stable. It builds both targets before installing either. It installs the
module through DKMS, which archives the distribution's original module,
and reloads Bluetooth. Connected Bluetooth devices disconnect during reload.
The installer requires Secure Boot to be disabled and refuses an enabled
configuration rather than changing its security settings.

The initial workaround is restricted to the two tested ABIs. DKMS automatic
installation is disabled so this older driver source cannot silently override
future kernel fixes. When using a later kernel, check its stock device-ID
support and prepare a matching fix only if it is still needed.

The installer verifies that the resolved module comes from DKMS and that its
srcversion matches the loaded module. It then identifies the onboard adapter
by USB vendor and product IDs, requires a nonzero Bluetooth address, and powers
it on. Adapter numbering can change during reload.

Build, installation, or module-load failures trigger an attempt to remove the
DKMS override and reload the stock driver. Failed DKMS cleanup preserves the
source tree for diagnosis. If the correct module loads but the controller does
not initialize, the installer keeps the installed fix and reports that a full
power-off may be required before retrying.

To remove the override:

```bash
sudo ./scripts/remove-mt6639-driver
```

Removal retains the verified firmware. It attempts to reload a driver and
restart Bluetooth even if DKMS removal fails.

## Review and acceptance

Source preparation creates an explicit seven-file manifest. Both targeted
kernel module builds must succeed before installation. The reference build
checks do not guarantee compatibility on newer kernels or working radio
hardware. Use the [validation checklist](validation.md) after installation to
check module resolution, controller initialization, pairing and sound.
