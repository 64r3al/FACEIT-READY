import os
import unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWidgets import QApplication
from app import App


class UiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt_app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = App()

    def tearDown(self):
        self.window.close()

    def test_main_window_and_navigation_construct(self):
        self.assertEqual(self.window.windowTitle(), 'IVX FACEIT READY')
        self.assertEqual(self.window.stack.count(), 4)
        self.window.go(1)
        self.assertEqual(self.window.stack.currentIndex(), 1)

    def test_export_redaction_is_enabled_by_default(self):
        self.assertTrue(self.window.redact.isChecked())
        self.window.data = {
            'system': {
                'Computer': 'PRIVATE-PC',
                'CPU': 'Example CPU',
                'Motherboard': 'Example Board',
                'BIOSVersion': 'Example BIOS',
                'BIOSDate': '20260101',
                'SystemDisk': 'Disk Model — GPT',
                'Windows': 'Windows 11'
            },
            'checks': {},
            'limitations': []
        }
        report = self.window.report_data()
        for key in ('Computer', 'CPU', 'Motherboard', 'BIOSVersion', 'BIOSDate', 'SystemDisk'):
            self.assertEqual(report['system'][key], '[REDACTED]')
        self.assertEqual(report['system']['Windows'], 'Windows 11')
        self.assertEqual(self.window.data['system']['Computer'], 'PRIVATE-PC')

    def test_check_search_filters_rows(self):
        from PySide6.QtWidgets import QTableWidgetItem
        self.window.table.setRowCount(2)
        self.window.table.setColumnCount(3)
        values = [('TPM 2.0', 'PASS', 'TPM is ready'), ('Secure Boot', 'WARN', 'Review firmware')]
        for row, values_row in enumerate(values):
            for col, value in enumerate(values_row):
                self.window.table.setItem(row, col, QTableWidgetItem(value))
        self.window.filter_checks('TPM')
        self.assertFalse(self.window.table.isRowHidden(0))
        self.assertTrue(self.window.table.isRowHidden(1))

    def test_user_can_opt_out_of_redaction(self):
        self.window.data = {'system': {'Computer': 'MY-PC'}, 'checks': {}, 'limitations': []}
        self.window.redact.setChecked(False)
        self.assertEqual(self.window.report_data()['system']['Computer'], 'MY-PC')


if __name__ == '__main__':
    unittest.main()
