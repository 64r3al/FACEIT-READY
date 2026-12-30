# Diagnostic model and safety contract

## Product boundary

IVX FACEIT READY is an independent local diagnostic aid. It is not a FACEIT product, cannot inspect an account's rollout/enforcement cohort, cannot submit attestation, and must never display a claim that a player is FACEIT approved.

## Evidence classes

- **PASS** — Windows exposed a positive local signal for the specific check.
- **FAIL** — Windows exposed a direct negative result for the specific check.
- **WARN** — A condition needs review; it is not automatically a confirmed FACEIT block.
- **UNKNOWN** — The app could not reliably verify the condition. Never count this as failure.
- **INFO** — Context or capability evidence only; not a pass/fail decision.

The overall summary is intentionally not a single eligibility score. Several conditions (TPM Attestation, TPM Storage, and complete IOMMU enforcement) cannot be proven from the local data available to this app.

## Critical distinctions

1. TPM presence/readiness/specification is not the same as TPM Attestation and TPM Storage readiness. Users must inspect both named statuses in tpm.msc.
2. CPU virtualization (Intel VT-x / AMD SVM) is not IOMMU (Intel VT-d / AMD-Vi).
3. A Windows DMA protection capability flag is not proof of FACEIT's complete IOMMU requirement.
4. VBS configured/enabled is not the same as VBS running. Memory Integrity/HVCI is reported separately.
5. UEFI boot mode and system-disk GPT/MBR layout are separate observations. The app must not convert disks or modify boot configuration.
6. Windows 10 must not be hard-failed solely by its product name. Current FACEIT policy and any applicable ESU requirements must be checked against official guidance.

## Safety invariants

- Run as a standard user by default; no automatic elevation.
- Never change BIOS/UEFI, Secure Boot, TPM, registry, BCD, disk layout, drivers, services, power settings, Windows security settings, or firmware.
- Never clear, reset, initialize, or provision TPM.
- Never read, export, or store BitLocker recovery keys. A report may only state protection status and remind the user to keep recovery access available.
- Use UNKNOWN when evidence is unavailable or ambiguous.
- Do not silently suppress all scanner errors; individual queries should fail independently.
- Reports are local. Nothing is uploaded automatically. The export UI redacts computer name, CPU, motherboard, BIOS and system-disk identifiers by default; users can explicitly opt out after reviewing the preview.
- No single result is a substitute for FACEIT's own checker, current official policy, or support confirmation.

## Release gate

A green CI build proves Python syntax, scanner contract tests, offscreen UI smoke tests, PowerShell parser acceptance, execution of the scanner on the hosted Windows runner with JSON validation, and packaging. It does not prove correct behavior on every motherboard/firmware combination. Before a public stable release, test on clean Windows 10/11 systems, UEFI and Legacy installations, TPM absent/present/not-ready cases, BitLocker on/off, and multiple Intel/AMD board families. Record exact hardware, Windows build, expected result, actual result, and whether the app required elevation.
