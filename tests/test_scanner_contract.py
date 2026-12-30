import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCANNER = (ROOT / 'scanner' / 'scan.ps1').read_text(encoding='utf-8')
APP = (ROOT / 'app.py').read_text(encoding='utf-8')
WORKFLOW = (ROOT / '.github' / 'workflows' / 'windows-build.yml').read_text(encoding='utf-8')


class ScannerContractTests(unittest.TestCase):
    def test_versioned_json_contract(self):
        for token in ('schema_version = 2', 'generated =', 'system = $system', 'checks = $checks', 'ConvertTo-Json -InputObject $output -Depth 8 -Compress'):
            with self.subTest(token=token):
                self.assertIn(token, SCANNER)

    def test_tpm_attestation_and_storage_are_not_guessed(self):
        self.assertIn("$checks['TPM Attestation'] = Result 'UNKNOWN'", SCANNER)
        self.assertIn("$checks['TPM Storage'] = Result 'UNKNOWN'", SCANNER)
        self.assertIn('Inspect tpm.msc', SCANNER)

    def test_iommu_is_not_inferred_from_cpu_virtualization(self):
        self.assertIn("$checks['CPU virtualization']", SCANNER)
        self.assertIn("$checks['IOMMU / DMA']", SCANNER)
        self.assertIn('does not prove FACEIT enforcement', SCANNER)

    def test_ambiguous_secure_boot_state_is_not_reported_as_legacy_failure(self):
        self.assertIn("if ($fw -eq 1)", SCANNER)
        self.assertIn('Legacy boot was not positively established', SCANNER)

    def test_gpt_layout_is_informational_not_an_eligibility_pass(self):
        self.assertIn("Result 'INFO' 'Windows system disk uses GPT", SCANNER)

    def test_windows_10_is_not_hard_failed_by_os_name(self):
        self.assertIn('Do not automatically classify Windows 10 as unsupported', SCANNER)

    def test_no_known_configuration_mutators(self):
        forbidden = ('Clear-Tpm', 'Initialize-Tpm', 'Set-SecureBootUEFI', 'Set-ItemProperty', 'Set-ExecutionPolicy', 'Set-Disk', 'Initialize-Disk', 'Enable-BitLocker', 'Disable-BitLocker', 'Restart-Computer', 'Set-Service', 'bcdedit /set', 'reg add')
        for command in forbidden:
            with self.subTest(command=command):
                self.assertNotIn(command.lower(), SCANNER.lower())

    def test_recovery_key_is_never_requested_or_serialized(self):
        self.assertNotIn('RecoveryPassword', SCANNER)
        self.assertNotIn('KeyProtector', SCANNER)
        self.assertIn('No key was read or stored', SCANNER)

    def test_ui_renders_all_scanner_checks(self):
        self.assertIn('for name in checks.keys():', APP)
        for key in ('TPM Attestation', 'System disk layout', 'BitLocker status'):
            self.assertIn(key, APP)

    def test_app_validates_scanner_schema_and_status_values(self):
        self.assertIn('Unsupported scanner report version', APP)
        self.assertIn('Invalid scanner result for', APP)

    def test_info_results_are_counted(self):
        self.assertIn('"UNKNOWN","INFO"', APP)
        self.assertIn('informational.', APP)

    def test_ps51_compatible_indexed_assignments_use_explicit_branches(self):
        self.assertNotIn("$checks['System disk layout']=if", SCANNER)
        self.assertNotIn("$checks['BitLocker status']=if", SCANNER)
        self.assertIn("$checks['System disk layout'] = Result", SCANNER)
        self.assertIn("$checks['BitLocker status'] = Result", SCANNER)

    def test_app_uses_windows_powershell_and_ci_validates_it(self):
        self.assertIn('"powershell.exe"', APP)
        self.assertIn('shell: powershell', WORKFLOW)
        self.assertIn('Windows PowerShell 5.1', WORKFLOW)

    def test_scanner_keeps_a_single_json_stdout_payload(self):
        self.assertIn('$json = ConvertTo-Json -InputObject $output -Depth 8 -Compress', SCANNER)
        self.assertIn('Write-Output $json', SCANNER)


if __name__ == '__main__':
    unittest.main()
