# IVX FACEIT READY

**A read-only Windows diagnostic utility by IVX.**

IVX FACEIT READY inspects local Windows, firmware and hardware-security configuration that may affect FACEIT Anti-Cheat compatibility. It is an independent community utility and is **not affiliated with or endorsed by FACEIT**.

## Current scope

- Windows version/build
- TPM presence, readiness and specification version
- UEFI vs Legacy boot mode
- Secure Boot state
- CPU firmware virtualization
- VBS status
- HVCI / Memory Integrity status
- IOMMU / DMA-protection evidence where Windows exposes it
- Motherboard model and BIOS version/date
- JSON diagnostic report export

## Run from source

1. Install Python 3.10+ for Windows.
2. Double-click `RUN_IVX.bat`.
3. Click **RUN FULL SYSTEM SCAN**.
4. Export the report if you need help troubleshooting.

Run as a normal user first. If Windows blocks a specific query, its result may be shown as unknown. Do not run random scripts as administrator just to turn an unknown result green.

## Build a Windows application

Double-click `BUILD_EXE.bat`. It installs PyInstaller and creates a standalone-folder build under `dist/IVX-FACEIT-READY/`. Keep the `_internal` folder and scanner resources with the executable when distributing the folder.

The build must be performed on Windows for a Windows executable. The current build is an unpacked application folder; an installer/signing process can be added for a public release.

## Safety model

The scanner is intentionally read-only. It does not change BIOS/UEFI settings, edit the registry, change boot configuration, toggle security settings, install drivers, or flash firmware.

**Unknown is not the same as failed.** Windows cannot reliably expose every firmware-level IOMMU or TPM-attestation detail through a simple local query. Such checks are reported as unknown or informational rather than guessed.

The tool cannot query FACEIT's private, account-specific enforcement wave, inspect FACEIT's server-side attestation decision, or guarantee that a player will be admitted to a match. It provides a local readiness estimate only.

## BIOS update detection

The app reports the motherboard and BIOS version/date, but does not label a BIOS update as mandatory based only on age. Firmware releases are model-specific and can carry risk. Compare the exact board model and version against the manufacturer's official support page and release notes. Only update when there is a relevant compatibility fix or a vendor/FACEIT instruction that applies to your system.

## Official FACEIT references

- [Windows Security Requirements FAQ](https://support.faceit.com/hc/en-us/articles/23117181142556-Windows-Security-Requirements-FAQ)
- [How to check your PC before using FACEIT Anti-Cheat](https://support.faceit.com/hc/en-us/articles/23117375791772-How-can-I-check-if-I-need-to-make-any-changes-to-my-PC-before-using-the-FACEIT-Anti-Cheat)
- [Known issues with Anti-Cheat requirements](https://support.faceit.com/hc/en-us/articles/22851956652956-Known-issues-with-Anti-Cheat-Requirements)
- [Updating your BIOS](https://support.faceit.com/hc/en-us/articles/24721409299484-Updating-your-BIOS)
- [IOMMU / DMA Protection](https://support.faceit.com/hc/en-us/articles/19590307650588-Enabling-IOMMU-DMA-Protection)

## Project identity

**Created by IVX**  
Independent system diagnostics. Built with care for competitive players.

```text
██╗██╗   ██╗██╗  ██╗
██║██║   ██║╚██╗██╔╝
██║╚██╗ ██╔╝ ╚███╔╝
██║ ╚████╔╝  ██╔██╗
██║  ╚███╔╝ ██╔╝ ██╗
╚═╝   ╚══╝  ╚═╝  ╚═╝

IVX // FACEIT READY
```
