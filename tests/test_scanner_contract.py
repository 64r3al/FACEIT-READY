import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCANNER = (ROOT / 'scanner' / 'scan.ps1').read_text(encoding='utf-8')
APP = (ROOT / 'app.py').read_text(encoding='utf-8')

class ScannerContractTests(unittest.TestCase):
    def test_versioned_json_contract(self):
        for token in ('schema_version=2','generated=','system=$system','checks=$checks','ConvertTo-Json -Depth 8 -Compress'):
            with self.subTest(token=token): self.assertIn(token, SCANNER)
    def test_tpm_attestation_and_storage_are_not_guessed(self):
        self.assertIn(\"$checks['TPM Attestation']=Result 'UNKNOWN'\", SCANNER)
        self.assertIn(\"$checks['TPM Storage']=Result 'UNKNOWN'\", SCANNER)
        self.assertIn('Inspect tpm.msc', SCANNER)
    def test_iommu_is_not_inferred_from_cpu_virtualization(self):
        self.assertIn(\"$checks['CPU virtualization']\", SCANNER)
        self.assertIn(\"$checks['IOMMU / DMA']\", SCANNER)
        self.assertIn('does not prove FACEIT enforcement', SCANNER)
    def test_windows_10_is_not_hard_failed_by_os_name(self):
        self.assertIn('Do not automatically classify Windows 10 as unsupported', SCANNER)
    def test_no_known_configuration_mutators(self):
        forbidden = ('Clear-Tpm','Initialize-Tpm','Set-SecureBootUEFI','Set-ItemProperty','Set-ExecutionPolicy','Set-Disk','Initialize-Disk','Enable-BitLocker','Disable-BitLocker','Restart-Computer','Set-Service','bcdedit /set','reg add')
        for command in forbidden:
            with self.subTest(command=command): self.assertNotIn(command.lower(), SCANNER.lower())
    def test_recovery_key_is_never_requested_or_serialized(self):
        self.assertNotIn('RecoveryPassword', SCANNER)
        self.assertNotIn('KeyProtector', SCANNER)
        self.assertIn('No key was read or stored', SCANNER)
    def test_ui_renders_all_scanner_checks(self):
        self.assertIn('for name in checks.keys():', APP)
        for key in ('TPM Attestation','System disk layout','BitLocker status'): self.assertIn(key, APP)
    def test_info_results_are_counted(self):
        self.assertIn('"UNKNOWN","INFO"', APP)
        self.assertIn('informational.', APP)

if __name__ == '__main__': unittest.main()
