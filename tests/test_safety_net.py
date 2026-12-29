"""Tests for the Suraksha — Family Safety Net engine (app/safety_net.py).

Run: python3 -m unittest discover tests   (or: pytest tests)
"""
import importlib.util
import os
import unittest

# Load app/safety_net.py directly so these tests don't need Flask installed.
_PATH = os.path.join(os.path.dirname(__file__), '..', 'app', 'safety_net.py')
_spec = importlib.util.spec_from_file_location('safety_net', _PATH)
sn = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sn)


def action_keys(result):
    return [a['key'] for a in result['actions']]


class LoanCostTests(unittest.TestCase):

    def test_per100_vatti(self):
        # "₹3 per ₹100 per month" is 36% a year
        r = sn.per100_loan_cost(3, amount=50000, months=12)
        self.assertEqual(r['annual_rate'], 36.0)
        self.assertEqual(r['interest_total'], 18000)
        self.assertEqual(r['verdict'], 'expensive')

    def test_per100_trap(self):
        self.assertEqual(sn.per100_loan_cost(5)['verdict'], 'trap')   # 60% a year
        self.assertEqual(sn.per100_loan_cost(1)['verdict'], 'fair')   # 12% a year

    def test_daily_finance(self):
        # Receive ₹9,000 in hand, repay ₹100 a day for 100 days
        r = sn.instalment_loan_cost(9000, 100, 'daily', 100)
        self.assertEqual(r['total_paid'], 10000)
        self.assertEqual(r['extra_paid'], 1000)
        self.assertGreater(r['annual_rate'], 70)
        self.assertLess(r['annual_rate'], 90)
        self.assertEqual(r['verdict'], 'trap')

    def test_weekly_microfinance(self):
        # Receive ₹30,000, repay ₹700 a week for 52 weeks (₹36,400)
        r = sn.instalment_loan_cost(30000, 700, 'weekly', 52)
        self.assertGreater(r['annual_rate'], 36)
        self.assertLess(r['annual_rate'], 45)

    def test_monthly_matches_known_emi_rate(self):
        # ₹1,00,000 at 12% for 12 months has EMI ≈ ₹8,884.88
        r = sn.instalment_loan_cost(100000, 8884.88, 'monthly', 12)
        self.assertAlmostEqual(r['annual_rate'], 12.0, delta=0.1)
        self.assertEqual(r['verdict'], 'fair')

    def test_zero_interest(self):
        r = sn.instalment_loan_cost(12000, 1000, 'monthly', 12)
        self.assertEqual(r['annual_rate'], 0)
        self.assertEqual(r['extra_paid'], 0)

    def test_extreme_loan_app(self):
        # Receive ₹3,500 of a ₹5,000 app loan, repay ₹5,000 after 7 days (1 weekly instalment)
        r = sn.instalment_loan_cost(3500, 5000, 'weekly', 1)
        self.assertGreater(r['annual_rate'], 1000)
        self.assertEqual(r['verdict'], 'trap')

    def test_invalid_input(self):
        self.assertIsNone(sn.instalment_loan_cost(0, 100, 'daily', 10))
        self.assertIsNone(sn.instalment_loan_cost(1000, 100, 'yearly', 10))
        self.assertIsNone(sn.instalment_loan_cost(1000, 100, 'daily', 0))


class SafetyNetScoreTests(unittest.TestCase):

    def test_family_with_nothing(self):
        r = sn.compute_safety_net(20000, 15000, 0, age=30)
        self.assertEqual(r['score'], 20)  # only the debt pillar is full
        self.assertEqual(r['level'], 'weak')
        keys = action_keys(r)
        self.assertEqual(keys[:3], ['pmsby', 'pmjjby', 'health_cover'])
        self.assertIn('emergency_starter', keys)
        self.assertIn('apy', keys)

    def test_fully_protected_family(self):
        r = sn.compute_safety_net(
            50000, 30000, 180000,
            policies=[('Health Insurance', 500000), ('Term Life', 6000000), ('Accident Cover', 1000000)],
            has_retirement_savings=True, age=35)
        self.assertEqual(r['score'], 100)
        self.assertEqual(r['level'], 'strong')
        self.assertEqual(r['actions'], [])

    def test_govt_schemes_count_as_cover(self):
        r = sn.compute_safety_net(0, 10000, 0, enrolled=['pmjay', 'pmjjby', 'pmsby', 'apy'], age=30)
        self.assertEqual(r['health_cover'], 500000)
        self.assertEqual(r['life_cover'], 200000)  # meets the no-income basic target
        self.assertTrue(r['has_accident'])
        self.assertTrue(r['has_pension'])
        self.assertNotIn('pmsby', action_keys(r))
        self.assertNotIn('health_cover', action_keys(r))

    def test_trap_loan_is_first_action(self):
        r = sn.compute_safety_net(25000, 15000, 0, loans=[('Local lender', 60, 3000)], age=30)
        self.assertEqual(action_keys(r)[0], 'high_cost_debt')
        self.assertEqual(r['trap_loans'], [{'name': 'Local lender', 'rate': 60.0}])
        debt = next(p for p in r['pillars'] if p['key'] == 'debt')
        self.assertEqual(debt['score'], 5)

    def test_high_emi_ratio(self):
        r = sn.compute_safety_net(20000, 10000, 0, loans=[('Home', 9, 11000)], age=30)
        self.assertEqual(r['emi_ratio'], 55.0)
        self.assertIn('emi_ratio', action_keys(r))
        debt = next(p for p in r['pillars'] if p['key'] == 'debt')
        self.assertEqual(debt['score'], 10)

    def test_age_limits_schemes(self):
        r = sn.compute_safety_net(20000, 15000, 0, age=55)
        keys = action_keys(r)
        self.assertNotIn('pmjjby', keys)  # PMJJBY entry closes at 50
        self.assertNotIn('apy', keys)     # APY entry closes at 40
        self.assertIn('pension', keys)
        self.assertIn('pmsby', keys)      # PMSBY open till 70

    def test_emergency_fund_grow(self):
        r = sn.compute_safety_net(30000, 10000, 30000, age=30)
        self.assertEqual(r['months_covered'], 3.0)
        grow = next(a for a in r['actions'] if a['key'] == 'emergency_grow')
        self.assertEqual(grow['amount'], 30000)

    def test_unknown_expenses_flagged(self):
        r = sn.compute_safety_net(0, 0, 50000, age=30)
        self.assertTrue(r['needs_expenses'])
        self.assertTrue(r['needs_income'])
        self.assertNotIn('emergency_starter', action_keys(r))


if __name__ == '__main__':
    unittest.main()
