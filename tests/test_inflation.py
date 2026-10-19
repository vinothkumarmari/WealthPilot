"""Tests for the Personal Inflation Rate engine (app/inflation.py).

Run: python3 -m unittest discover tests   (or: pytest tests)
"""
import importlib.util
import os
import unittest
from datetime import date

# Load app/inflation.py directly so these tests don't need Flask installed
# (importing the `app` package runs the Flask app factory).
_PATH = os.path.join(os.path.dirname(__file__), '..', 'app', 'inflation.py')
_spec = importlib.util.spec_from_file_location('inflation', _PATH)
inflation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(inflation)

TODAY = date(2026, 10, 19)


def monthly(category, amount, months, day=5):
    """One expense of `amount` in each of the given (year, month) pairs."""
    return [(date(y, m, day), category, amount) for y, m in months]


LAST_12 = [(2025, m) for m in (10, 11, 12)] + [(2026, m) for m in range(1, 10)]


class PersonalRateTests(unittest.TestCase):

    def test_no_expenses_returns_none(self):
        self.assertIsNone(inflation.compute_personal_inflation([], TODAY))

    def test_only_non_consumption_returns_none(self):
        exps = monthly('Loan', 20000, LAST_12) + monthly('Investments', 10000, LAST_12)
        self.assertIsNone(inflation.compute_personal_inflation(exps, TODAY))

    def test_single_category_rate_equals_category_rate(self):
        r = inflation.compute_personal_inflation(monthly('Healthcare', 5000, LAST_12), TODAY)
        self.assertEqual(r['personal_rate'], inflation.CATEGORY_INFLATION['Healthcare'])
        self.assertEqual(r['months_of_data'], 12)
        self.assertEqual(r['basket_monthly'], 5000)

    def test_weighted_average(self):
        # 75% food (6.5%) + 25% education (10%) = 7.375%
        exps = monthly('Food & Groceries', 30000, LAST_12) + monthly('Education', 10000, LAST_12)
        r = inflation.compute_personal_inflation(exps, TODAY)
        self.assertAlmostEqual(r['personal_rate'], 7.38, places=2)
        self.assertEqual(r['top_drivers'][0], 'Food & Groceries')
        self.assertAlmostEqual(r['gap'], 7.38 - inflation.NATIONAL_CPI_REFERENCE, places=2)

    def test_emis_excluded_from_basket(self):
        base = monthly('Healthcare', 5000, LAST_12)
        with_emi = base + monthly('Loan', 50000, LAST_12)
        self.assertEqual(
            inflation.compute_personal_inflation(base, TODAY)['personal_rate'],
            inflation.compute_personal_inflation(with_emi, TODAY)['personal_rate'],
        )

    def test_unknown_category_uses_national_rate(self):
        r = inflation.compute_personal_inflation(monthly('Pets', 2000, LAST_12), TODAY)
        self.assertEqual(r['personal_rate'], inflation.NATIONAL_CPI_REFERENCE)

    def test_rupee_impact(self):
        r = inflation.compute_personal_inflation(monthly('Education', 10000, LAST_12), TODAY)
        self.assertEqual(r['annual_inflation_cost'], 12000)   # 1.2L/yr x 10%
        self.assertEqual(r['extra_monthly_next_year'], 1000)
        self.assertEqual(r['basket_monthly_5y'], round(10000 * 1.1 ** 5))


class BasketWindowTests(unittest.TestCase):

    def test_ignores_data_older_than_12_months(self):
        exps = monthly('Healthcare', 5000, LAST_12) + monthly('Shopping', 99999, [(2024, 6)])
        r = inflation.compute_personal_inflation(exps, TODAY)
        self.assertEqual([c['category'] for c in r['categories']], ['Healthcare'])

    def test_current_partial_month_excluded_when_history_exists(self):
        exps = monthly('Healthcare', 5000, LAST_12) + [(date(2026, 10, 2), 'Shopping', 99999)]
        r = inflation.compute_personal_inflation(exps, TODAY)
        self.assertEqual(r['personal_rate'], 12.0)

    def test_new_user_with_only_current_month_gets_result(self):
        r = inflation.compute_personal_inflation([(date(2026, 10, 2), 'Education', 8000)], TODAY)
        self.assertEqual(r['months_of_data'], 1)
        self.assertEqual(r['personal_rate'], 10.0)

    def test_monthly_average_uses_months_with_data(self):
        r = inflation.compute_personal_inflation(monthly('Healthcare', 6000, [(2026, 8), (2026, 9)]), TODAY)
        self.assertEqual(r['basket_monthly'], 6000)


class SpendingGrowthTests(unittest.TestCase):

    def test_growth_and_lifestyle_creep(self):
        year_ago = monthly('Food & Groceries', 10000, [(2025, 7), (2025, 8), (2025, 9)])
        recent = monthly('Food & Groceries', 12000, [(2026, 7), (2026, 8), (2026, 9)])
        r = inflation.compute_personal_inflation(year_ago + recent, TODAY)
        self.assertEqual(r['spending_growth'], 20.0)
        self.assertEqual(r['lifestyle_creep'], round(20.0 - r['personal_rate'], 1))

    def test_growth_none_without_year_ago_data(self):
        r = inflation.compute_personal_inflation(monthly('Healthcare', 5000, [(2026, 8), (2026, 9)]), TODAY)
        self.assertIsNone(r['spending_growth'])
        self.assertIsNone(r['lifestyle_creep'])


class IdleCashTests(unittest.TestCase):

    def test_savings_account_erosion(self):
        exps = monthly('Education', 10000, LAST_12)  # personal rate 10%
        accounts = [('Savings', 200000, 3.0), ('FD', 500000, 7.0)]
        r = inflation.compute_personal_inflation(exps, TODAY, accounts)
        self.assertEqual(r['idle_cash'], 200000)          # FD is not idle cash
        self.assertEqual(r['idle_real_return'], -7.0)
        self.assertEqual(r['idle_annual_erosion'], 14000)  # 2L x (10% - 3%)

    def test_missing_interest_uses_default(self):
        r = inflation.compute_personal_inflation(
            monthly('Healthcare', 5000, LAST_12), TODAY, [('Savings', 100000, 0)])
        self.assertEqual(r['idle_interest'], inflation.DEFAULT_SAVINGS_RATE)

    def test_no_erosion_when_interest_beats_inflation(self):
        r = inflation.compute_personal_inflation(
            monthly('Shopping', 5000, LAST_12), TODAY, [('Savings', 100000, 7.0)])
        self.assertEqual(r['idle_annual_erosion'], 0)


if __name__ == '__main__':
    unittest.main()
