# IVX FACEIT READY

A modern, read-only Windows diagnostic desktop app for checking local security and hardware signals relevant to FACEIT Anti-Cheat.

**Created by IVX** · [GitHub project](https://github.com/64r3al/FACEIT-READY)

> Independent community project. Not affiliated with, endorsed by, or supported by FACEIT.

## Interface
- PySide6 / Qt desktop interface with left-side navigation.
- Overview dashboard with scan summary and status counts.
- Selectable security-check table with explanations and next steps.
- Dedicated safe troubleshooting guide.
- Diagnostic export page with JSON and AI-handoff Markdown.
- Quick links to Windows' built-in System Information and TPM Management.
- Direct credit and project link in the app.

## Checks
Windows version/build; TPM presence/readiness/specification; UEFI vs Legacy; Secure Boot; CPU virtualization evidence; VBS; HVCI / Memory Integrity; IOMMU / DMA evidence where Windows exposes it; motherboard and BIOS identification.

## Safety and privacy
The scanner is designed to be read-only. It does not change BIOS/UEFI settings, registry values, boot configuration, Windows security settings, services, drivers, power settings, or firmware.

Run as a standard user first. If Windows cannot provide a value, the app should show UNKNOWN rather than guessing. A Windows DMA capability signal is not proof that FACEIT's complete IOMMU enforcement condition is met.

The app does not connect to FACEIT, inspect account-specific enforcement waves, or make an admission decision. Only FACEIT can confirm its server-side attestation and account requirements.

### AI handoff
Export JSON for structured troubleshooting or Markdown for an AI assistant/human support person. Nothing is uploaded automatically. Review the report before sharing: it can include computer name, OS, CPU, motherboard, BIOS details and security state. Remove anything you do not want to share.

## Run from source
1. Install Python 3.10+ on Windows.
2. Double-click RUN_IVX.bat.
3. Wait for dependencies to install.
4. Select Run full diagnostic.

Manual:
```powershell
py -3 -m pip install -r requirements.txt
py -3 app.py
```

## Build
On Windows, run BUILD_EXE.bat. It creates an unpacked PyInstaller app under dist/IVX-FACEIT-READY/. Keep the _internal folder and scanner resources together. The build has not yet been validated on a clean Windows machine; treat it as a development build until tested.

## Official references
- [FACEIT: How to check your PC](https://support.faceit.com/hc/en-us/articles/23117375791772-How-can-I-check-if-I-need-to-make-any-changes-to-my-PC-before-using-the-FACEIT-Anti-Cheat)
- [FACEIT: Windows Security Requirements FAQ](https://support.faceit.com/hc/en-us/articles/23117181142556-Windows-Security-Requirements-FAQ)
- [FACEIT: Enabling Security Requirements](https://support.faceit.com/hc/en-us/articles/12452232454940-Enabling-Security-Requirements)
- [FACEIT: IOMMU / DMA Protection](https://support.faceit.com/hc/en-us/articles/19590307650588-Enabling-IOMMU-DMA-Protection)

[github.com/64r3al/FACEIT-READY](https://github.com/64r3al/FACEIT-READY) · Created by **IVX**.
