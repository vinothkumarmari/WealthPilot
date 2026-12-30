"""
EPF passbook reader.

EPFO has no public API, so balances come from the member's own official
passbook PDF (passbook.epfindia.gov.in). We never ask for the EPFO password.

Privacy rules this module enforces:
* The PDF is read in memory and never written to disk.
* Only yearly totals are kept. Names, date of birth and monthly wage rows are dropped.
* UAN and Member ID are masked to their last 4 digits before they leave this module.
"""
import io
import re

MAX_PDF_BYTES = 5 * 1024 * 1024
MAX_PAGES = 40

# EPF interest rate declared by EPFO for each financial year (start year -> % p.a.)
DECLARED_RATES = {
    2010: 9.50, 2011: 8.25, 2012: 8.50, 2013: 8.75, 2014: 8.75, 2015: 8.80,
    2016: 8.65, 2017: 8.55, 2018: 8.65, 2019: 8.50, 2020: 8.50, 2021: 8.10,
    2022: 8.15, 2023: 8.25, 2024: 8.25, 2025: 8.25,
}

# Free official ways to check the balance (from the UAN-registered mobile)
MISSED_CALL_NUMBER = '9966044425'
SMS_NUMBER = '7738299899'

# A year is "verified" when opening + inflows - outflows + interest matches the
# closing balance printed by EPFO to within this many rupees.
RECONCILE_TOLERANCE = 5.0


class PassbookError(Exception):
    """The file can't be used. The message is safe to show the user."""


def fy_label(start_year):
    return f'{start_year}-{str(start_year + 1)[-2:]}'


def mask_id(value, keep=4):
    """'100123456789' -> 'XXXXXXXX6789'. Keeps only the last `keep` characters."""
    value = re.sub(r'\s+', '', value or '')
    if not value:
        return ''
    if len(value) <= keep:
        return 'X' * len(value)
    return 'X' * (len(value) - keep) + value[-keep:]


_AMOUNT = re.compile(r'(?<![\w/.-])-?\d{1,3}(?:,\d{2,3})*(?:\.\d+)?(?![\w/])|(?<![\w/.-])-?\d+(?:\.\d+)?(?![\w/])')
_DATE = re.compile(r'\d{1,2}[/-]\d{1,2}[/-]\d{4}')
_MARCH_31 = re.compile(r'31[/-]0?3[/-](\d{4})')
_BRACKET_YEAR = re.compile(r'\[\s*\d{4}\s*\]')


def _amounts(line):
    """Numbers on a passbook line after dates and '[2023]' style labels are removed."""
    line = _BRACKET_YEAR.sub(' ', _DATE.sub(' ', line))
    out = []
    for m in _AMOUNT.finditer(line):
        try:
            out.append(float(m.group().replace(',', '')))
        except ValueError:
            pass
    return out


def _shares(line):
    """(employee, employer, pension) from the last numbers on a line; missing ones are 0."""
    nums = _amounts(line)
    if len(nums) >= 3:
        return nums[-3], nums[-2], nums[-1]
    if len(nums) == 2:
        return nums[0], nums[1], 0.0
    if len(nums) == 1:
        return nums[0], 0.0, 0.0
    return None


def _blank_year(start):
    return {
        'fy_start': start,
        'opening_ee': 0.0, 'opening_er': 0.0,
        'contrib_ee': 0.0, 'contrib_er': 0.0, 'contrib_pension': 0.0,
        'transfer_in': 0.0, 'withdrawal': 0.0,
        'interest_ee': 0.0, 'interest_er': 0.0,
        'closing_ee': None, 'closing_er': None,
    }


def parse_passbook_text(text):
    """Parse the text of an EPFO member passbook.

    Returns {'uan_masked', 'member_masked', 'establishment', 'years': [...]}
    with one entry per financial year that has a closing balance.
    Raises PassbookError if the text isn't an EPFO passbook.
    """
    if not text or 'closing balance' not in text.lower() or not re.search(r'\bUAN\b|Member\s*ID', text, re.I):
        raise PassbookError("This doesn't look like an EPFO passbook. Please upload the PDF downloaded from passbook.epfindia.gov.in.")

    uan = re.search(r'\bUAN\b\s*[:\-]?\s*(\d{12})', text)
    member = re.search(r'Member\s*ID(?:\s*/\s*Name)?\s*[:\-]?\s*([A-Z]{5}\d{10,20})', text, re.I)
    est = re.search(r'Establishment\s*ID\s*/\s*Name\s*[:\-]?\s*[A-Z]{5}\d{7,12}\s*/\s*(.+)', text, re.I)

    years = {}

    def year(start):
        return years.setdefault(start, _blank_year(start))

    for raw in text.splitlines():
        line = raw.strip()
        low = line.lower()
        if not line:
            continue
        march = _MARCH_31.search(line)

        if low.startswith('closing balance') and march:
            s = _shares(line)
            if s:
                y = year(int(march.group(1)) - 1)
                y['closing_ee'], y['closing_er'] = s[0], s[1]
        elif ('ob int' in low or low.startswith('ob ') or 'opening balance' in low) and march:
            # Opening balance as on 31/03/YYYY belongs to the year starting YYYY
            s = _shares(line)
            if s:
                y = year(int(march.group(1)))
                y['opening_ee'], y['opening_er'] = s[0], s[1]
        elif low.startswith('int') and march:
            s = _shares(line)
            if s:
                y = year(int(march.group(1)) - 1)
                y['interest_ee'], y['interest_er'] = s[0], s[1]
        elif 'total contributions for the year' in low:
            s = _shares(line)
            m = re.search(r'\[\s*(\d{4})\s*\]', line)
            if s and m:
                y = year(int(m.group(1)))
                y['contrib_ee'], y['contrib_er'], y['contrib_pension'] = s
        elif 'total transfer' in low and 'for the year' in low:
            s = _shares(line)
            m = re.search(r'\[\s*(\d{4})\s*\]', line)
            if s and m:
                year(int(m.group(1)))['transfer_in'] = s[0] + s[1]
        elif 'total withdrawals for the year' in low:
            s = _shares(line)
            m = re.search(r'\[\s*(\d{4})\s*\]', line)
            if s and m:
                year(int(m.group(1)))['withdrawal'] = s[0] + s[1]

    result_years = []
    for start in sorted(years):
        y = years[start]
        if y['closing_ee'] is None:
            continue  # year still running; EPFO hasn't closed it
        expected = (y['opening_ee'] + y['opening_er'] + y['contrib_ee'] + y['contrib_er']
                    + y['transfer_in'] - y['withdrawal'] + y['interest_ee'] + y['interest_er'])
        y['verified'] = abs(expected - (y['closing_ee'] + y['closing_er'])) <= RECONCILE_TOLERANCE
        result_years.append(y)

    if not result_years:
        raise PassbookError('No closed financial year was found in this passbook. EPFO adds the closing balance after interest is credited for the year.')

    return {
        'uan_masked': mask_id(uan.group(1)) if uan else '',
        'member_masked': mask_id(member.group(1)) if member else '',
        'establishment': (est.group(1).strip()[:150] if est else ''),
        'years': result_years,
    }


def read_passbook_pdf(data):
    """Read an uploaded passbook PDF (bytes) in memory and parse it."""
    if not data or len(data) > MAX_PDF_BYTES:
        raise PassbookError('Please upload a PDF smaller than 5 MB.')
    if not data.startswith(b'%PDF'):
        raise PassbookError('Only PDF files are accepted.')
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            if len(pdf.pages) > MAX_PAGES:
                raise PassbookError('This PDF has too many pages for a passbook.')
            text = '\n'.join((page.extract_text() or '') for page in pdf.pages)
    except PassbookError:
        raise
    except Exception:
        raise PassbookError('Could not read this PDF. If it is password-protected, download it again without a password.')
    return parse_passbook_text(text)


def summarise(rows):
    """Totals for the page header from saved year rows (latest year per account)."""
    latest = {}
    for r in rows:
        if r['account'] not in latest or r['fy_start'] > latest[r['account']]['fy_start']:
            latest[r['account']] = r
    return {
        'balance': sum(r['closing_ee'] + r['closing_er'] for r in latest.values()),
        'interest_total': sum(r['interest_ee'] + r['interest_er'] for r in rows),
        'employee_total': sum(r['contrib_ee'] for r in rows),
        'employer_total': sum(r['contrib_er'] for r in rows),
        'as_of': fy_label(max(r['fy_start'] for r in rows)) if rows else None,
        'accounts': len(latest),
    }
