# IVX FACEIT READY

A read-only Windows desktop diagnostic assistant for local security and hardware signals relevant to FACEIT Anti-Cheat.

**Created by IVX** · [GitHub project](https://github.com/64r3al/FACEIT-READY)

> Independent community project. Not affiliated with, endorsed by, or supported by FACEIT.

## Product capabilities

- PySide6 desktop interface with left navigation and dark premium UI.
- Local scan for Windows, UEFI, Secure Boot, system disk layout, TPM 2.0, CPU virtualization, VBS, Memory Integrity/HVCI, IOMMU/DMA evidence, motherboard, BIOS and BitLocker protection status.
- Separate TPM Attestation and TPM Storage checks, deliberately marked UNKNOWN until the user verifies the named states in Windows TPM Management (tpm.msc).
- Selectable check details, safety guidance, official FACEIT references and diagnostic export (JSON / Markdown).
- AI handoff is manual: export, review, and attach the report yourself. No automatic upload or external AI API.
- Diagnostic exports redact computer name, CPU, motherboard, BIOS and system-disk identifiers by default; users can preview and opt out.
- Read-only PowerShell scanner with per-query error handling and a versioned JSON report contract.

## Interpret results correctly

- **PASS**: positive local evidence for that specific check.
- **FAIL**: direct negative local evidence for that specific check.
- **WARN**: review needed; not automatically a confirmed FACEIT block.
- **UNKNOWN**: not verified. Unknown is not failure.
- **INFO**: context/capability evidence only; not a pass/fail decision.

This app does not calculate a single FACEIT eligibility score. TPM readiness is not the same as TPM Attestation or TPM Storage readiness. CPU virtualization (VT-x / SVM) is not IOMMU (VT-d / AMD-Vi). Windows DMA capability evidence does not prove FACEIT enforcement. The app cannot inspect account-specific enforcement waves or submit attestation; FACEIT's own checker and support remain authoritative.

## Safety and privacy

The scanner does not change BIOS/UEFI settings, Secure Boot, TPM, registry values, boot configuration, disk layout, Windows security settings, services, drivers, power settings or firmware. It never clears or initializes TPM, and never reads or stores BitLocker recovery keys. Run as a standard user first; do not grant administrator access unless a future documented feature genuinely requires it.

Before any firmware change, make sure you personally have access to your BitLocker recovery key. Never include the key in a report or send it to support/AI. Reports may contain computer name, Windows version, CPU, motherboard, BIOS and security state. Review and redact sensitive fields before sharing.

## Run from source

1. Install Python 3.10+ on Windows.
2. Double-click RUN_IVX.bat, or run the commands below.

```powershell
py -3 -m pip install -r requirements.txt
py -3 app.py
```

## Tests and build

```powershell
py -3 -m py_compile app.py
py -3 -m unittest discover -s tests -v
```

On Windows, run BUILD_EXE.bat to create the unpacked PyInstaller app under dist/IVX-FACEIT-READY/. Keep the _internal folder and scanner resources together. GitHub Actions also runs Python syntax validation, scanner contract tests, offscreen UI smoke tests, PowerShell parser validation, a real scanner execution/JSON smoke test on Windows, and a Windows packaging build on pushes/pull requests.

A successful CI run verifies syntax, the scanner contract, PowerShell parsing and packaging. It does not establish hardware correctness across all motherboard/firmware combinations. Before a stable public release, validate on clean Windows 10/11 machines, UEFI/Legacy configurations, TPM present/absent/not-ready, BitLocker on/off and multiple Intel/AMD board families. See [the diagnostic model and release gate](docs/diagnostic-model.md).

## Official references

- [FACEIT: How to check your PC](https://support.faceit.com/hc/en-us/articles/23117375791772-How-can-I-check-if-I-need-to-make-any-changes-to-my-PC-before-using-the-FACEIT-Anti-Cheat)
- [FACEIT: Windows Security Requirements FAQ](https://support.faceit.com/hc/en-us/articles/23117181142556-Windows-Security-Requirements-FAQ)
- [FACEIT: Enabling Security Requirements](https://support.faceit.com/hc/en-us/articles/12452232454940-Enabling-Security-Requirements)
- [FACEIT: IOMMU / DMA Protection](https://support.faceit.com/hc/en-us/articles/19590307650588-Enabling-IOMMU-DMA-Protection)

[github.com/64r3al/FACEIT-READY](https://github.com/64r3al/FACEIT-READY) · Created by **IVX**.
