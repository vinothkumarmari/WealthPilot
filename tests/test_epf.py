"""Tests for the EPF passbook reader (app/epf.py).

Run: python3 -m unittest discover tests   (or: pytest tests)
"""
import importlib.util
import os
import unittest

_PATH = os.path.join(os.path.dirname(__file__), '..', 'app', 'epf.py')
_spec = importlib.util.spec_from_file_location('epf', _PATH)
epf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(epf)

# Text layout of an EPFO member passbook (passbook.epfindia.gov.in), sample numbers
SAMPLE = """Employees' Provident Fund Organisation
Member Passbook
Establishment ID/Name TNMAS0012345000 / ACME SOFTWARE PRIVATE LIMITED
Member ID/Name TNMAS00123450000067890 / RAVI KUMAR
Date of Birth 01-01-1990
UAN 100987654321
Wage Month Transaction Date Transaction Type Particulars Wages EPF Wages EPS Employee Share Employer Share Pension Contribution
OB Int. Updated for OB @ 31/03/2023 1,20,000 40,000 0
Apr-2023 15-05-2023 CR Cont. For Due-Month 052023 18,000 15,000 2,160 910 1,250
Total Contributions for the year [ 2023 ] 2,16,000 1,80,000 25,920 10,920 15,000
Total Transfer-Ins for the year [ 2023 ] 0 0 0
Total Withdrawals for the year [ 2023 ] 0 0 0
Int. Updated upto 31/03/2024 11,000 3,800 0
Closing Balance as on 31/03/2024 1,56,920 54,720 0
"""


class MaskTests(unittest.TestCase):

    def test_keeps_last_four(self):
        self.assertEqual(epf.mask_id('100987654321'), 'XXXXXXXX4321')
        self.assertEqual(epf.mask_id(' 1009 8765 4321 '), 'XXXXXXXX4321')

    def test_short_and_empty(self):
        self.assertEqual(epf.mask_id(''), '')
        self.assertEqual(epf.mask_id('123'), 'XXX')


class ParseTests(unittest.TestCase):

    def setUp(self):
        self.p = epf.parse_passbook_text(SAMPLE)

    def test_identifiers_are_masked(self):
        self.assertEqual(self.p['uan_masked'], 'XXXXXXXX4321')
        self.assertTrue(self.p['member_masked'].endswith('7890'))
        self.assertNotIn('100987654321', str(self.p))
        self.assertNotIn('TNMAS00123450000067890', str(self.p))

    def test_no_personal_details_kept(self):
        self.assertNotIn('RAVI', str(self.p))
        self.assertNotIn('1990', str(self.p))

    def test_establishment(self):
        self.assertEqual(self.p['establishment'], 'ACME SOFTWARE PRIVATE LIMITED')

    def test_year_totals(self):
        self.assertEqual(len(self.p['years']), 1)
        y = self.p['years'][0]
        self.assertEqual(y['fy_start'], 2023)
        self.assertEqual((y['opening_ee'], y['opening_er']), (120000, 40000))
        self.assertEqual((y['contrib_ee'], y['contrib_er'], y['contrib_pension']), (25920, 10920, 15000))
        self.assertEqual((y['interest_ee'], y['interest_er']), (11000, 3800))
        self.assertEqual((y['closing_ee'], y['closing_er']), (156920, 54720))

    def test_reconciles_with_closing_balance(self):
        self.assertTrue(self.p['years'][0]['verified'])

    def test_mismatch_is_flagged_not_hidden(self):
        bad = SAMPLE.replace('Closing Balance as on 31/03/2024 1,56,920', 'Closing Balance as on 31/03/2024 1,99,920')
        self.assertFalse(epf.parse_passbook_text(bad)['years'][0]['verified'])

    def test_withdrawal_counts(self):
        text = SAMPLE.replace('Total Withdrawals for the year [ 2023 ] 0 0 0', 'Total Withdrawals for the year [ 2023 ] 10,000 5,000 0') \
                     .replace('Closing Balance as on 31/03/2024 1,56,920 54,720', 'Closing Balance as on 31/03/2024 1,46,920 49,720')
        y = epf.parse_passbook_text(text)['years'][0]
        self.assertEqual(y['withdrawal'], 15000)
        self.assertTrue(y['verified'])

    def test_running_year_without_closing_is_skipped(self):
        text = SAMPLE + 'OB Int. Updated for OB @ 31/03/2024 1,56,920 54,720 0\nTotal Contributions for the year [ 2024 ] 1,00,000 1,00,000 12,000 5,000 7,000\n'
        self.assertEqual([y['fy_start'] for y in epf.parse_passbook_text(text)['years']], [2023])


class RejectTests(unittest.TestCase):

    def test_not_a_passbook(self):
        with self.assertRaises(epf.PassbookError):
            epf.parse_passbook_text('HDFC Bank statement\nOpening balance 10,000\nClosing balance 12,000')

    def test_no_closed_year(self):
        with self.assertRaises(epf.PassbookError):
            epf.parse_passbook_text('UAN 100987654321\nClosing Balance as on (pending)\n')

    def test_pdf_checks(self):
        with self.assertRaises(epf.PassbookError):
            epf.read_passbook_pdf(b'')
        with self.assertRaises(epf.PassbookError):
            epf.read_passbook_pdf(b'<html>not a pdf</html>')
        with self.assertRaises(epf.PassbookError):
            epf.read_passbook_pdf(b'%PDF' + b'0' * epf.MAX_PDF_BYTES)


class SummaryTests(unittest.TestCase):

    def test_latest_year_per_account(self):
        base = {f: 0.0 for f in ('contrib_ee', 'contrib_er', 'interest_ee', 'interest_er')}
        rows = [
            dict(base, account='A', fy_start=2022, closing_ee=100, closing_er=50, interest_ee=8),
            dict(base, account='A', fy_start=2023, closing_ee=200, closing_er=80, interest_ee=10),
            dict(base, account='B', fy_start=2021, closing_ee=30, closing_er=20),
        ]
        s = epf.summarise(rows)
        self.assertEqual(s['balance'], 330)
        self.assertEqual(s['interest_total'], 18)
        self.assertEqual(s['as_of'], '2023-24')
        self.assertEqual(s['accounts'], 2)


if __name__ == '__main__':
    unittest.main()
