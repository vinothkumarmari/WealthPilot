"""Tests for live market rate parsing helpers (app/ibja_rates.py, app/mcx_comex.py).

Run: python3 -m unittest discover tests   (or: pytest tests)
"""
import importlib.util
import os
import unittest
from datetime import date


def _load(name):
    # Load the module file directly so these tests don't need Flask installed.
    path = os.path.join(os.path.dirname(__file__), '..', 'app', f'{name}.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ibja = _load('ibja_rates')
mcx = _load('mcx_comex')


def row(d, gold, silver, platinum):
    return {'date': d, 'gold_999': gold, 'gold_995': gold, 'gold_916': gold, 'gold_750': gold,
            'gold_585': gold, 'silver_999': silver, 'platinum_999': platinum}


# Newest first, as IBJA lists them
AM = [row('28/12/2026', 124728, 146750, 51525), row('24/12/2026', 125720, 147000, 51000)]
PM = [row('28/12/2026', 124745, 146864, 52250), row('24/12/2026', 125700, 147100, 51200)]


class SelectRateRowsTests(unittest.TestCase):

    def test_table_lags_headline(self):
        # Headline is 29 Dec but the tables stop at 28 Dec (what IBJA showed on 29 Dec 2026)
        r = ibja._select_rate_rows(AM, PM, date(2026, 12, 29))
        self.assertIsNone(r['current'])
        self.assertEqual(r['previous']['date'], '28/12/2026')  # yesterday's close, not today's
        self.assertEqual(r['previous']['silver_999'], 146864)  # PM preferred over AM
        # Platinum only exists in the tables: its change is 24 Dec -> 28 Dec, not zero
        self.assertEqual(r['platinum_current']['date'], '28/12/2026')
        self.assertEqual(r['platinum_previous']['date'], '24/12/2026')

    def test_table_has_todays_row(self):
        am = [row('29/12/2026', 124500, 148000, 52300)] + AM
        r = ibja._select_rate_rows(am, PM, date(2026, 12, 29))
        self.assertEqual(r['current']['date'], '29/12/2026')   # only the AM session so far
        self.assertEqual(r['previous']['date'], '28/12/2026')  # not the same row as current
        self.assertEqual(r['platinum_previous']['date'], '28/12/2026')

    def test_no_ref_date_uses_newest_row(self):
        r = ibja._select_rate_rows(AM, PM)
        self.assertEqual(r['current']['date'], '28/12/2026')
        self.assertEqual(r['previous']['date'], '24/12/2026')

    def test_empty_tables(self):
        r = ibja._select_rate_rows([], [], date(2026, 12, 29))
        self.assertEqual(set(r.values()), {None})


class PreviousCloseTests(unittest.TestCase):

    def chart(self, closes):
        return {'indicators': {'quote': [{'close': closes}]}}

    def test_uses_second_last_close(self):
        self.assertEqual(mcx._previous_close(self.chart([100.0, 101.0, None, 102.5, 103.0])), 102.5)

    def test_not_enough_data(self):
        self.assertEqual(mcx._previous_close(self.chart([103.0])), 0)
        self.assertEqual(mcx._previous_close({}), 0)


if __name__ == '__main__':
    unittest.main()
