"""
Suraksha — Family Safety Net engine.

The biggest money gap for lower and middle income Indian families is not
investing, it is the cycle: a shock (illness, accident, job loss) hits a
family with no buffer and no cover, so they borrow from a moneylender or loan
app at 36–120% a year and spend years repaying it.

This module:
  * scores a family's safety net (0–100) across five pillars,
  * turns the gaps into a short, ordered action plan,
  * reveals the true annual interest of informal loan quotes
    ("₹3 per ₹100 per month", "₹100 a day for 100 days").

Pure Python (no Flask / SQLAlchemy) so it can be unit tested in isolation.
"""

# ── Thresholds ────────────────────────────────────────────────────────

EMERGENCY_TARGET_MONTHS = 6
HEALTH_COVER_TARGET = 500000         # ₹5 lakh family cover (same as PM-JAY)
LIFE_COVER_INCOME_MULTIPLE = 10      # term cover = 10x yearly income
LIFE_COVER_MIN_TARGET = 200000       # basic target when there is no income on record
FAIR_RATE = 18.0                     # up to this annual % is a normal formal-credit rate
TRAP_RATE = 36.0                     # above this annual % a loan is a debt trap

# ── Government safety schemes (verify current premiums with the bank) ──

SCHEMES = {
    'pmsby': {'name': 'PM Suraksha Bima Yojana (PMSBY)', 'premium': '₹20 / year',
              'benefit': '₹2 lakh accidental death or disability cover', 'min_age': 18, 'max_age': 70,
              'cover': 200000},
    'pmjjby': {'name': 'PM Jeevan Jyoti Bima Yojana (PMJJBY)', 'premium': '₹436 / year',
               'benefit': '₹2 lakh life cover for death due to any cause', 'min_age': 18, 'max_age': 50,
               'cover': 200000},
    'apy': {'name': 'Atal Pension Yojana (APY)', 'premium': 'From ₹42 / month (depends on age)',
            'benefit': 'Guaranteed pension of ₹1,000–₹5,000 a month after 60', 'min_age': 18, 'max_age': 40,
            'cover': 0},
    'pmjay': {'name': 'Ayushman Bharat PM-JAY', 'premium': 'Free for eligible families',
              'benefit': '₹5 lakh hospital cover per family per year', 'min_age': 0, 'max_age': 200,
              'cover': 500000},
}

HEALTH_POLICY_TYPES = {'Health Insurance', 'Critical Illness', 'Group Insurance'}
LIFE_POLICY_TYPES = {'Term Life', 'Whole Life', 'Endowment', 'ULIP', 'Money Back', 'Child Plan'}
ACCIDENT_POLICY_TYPES = {'Accident Cover'}
PENSION_POLICY_TYPES = {'Pension Plan'}

PERIODS_PER_YEAR = {'daily': 365, 'weekly': 52, 'monthly': 12}


# ── Loan true cost ────────────────────────────────────────────────────

def rate_verdict(annual_rate):
    """'fair', 'expensive' or 'trap' for an annual interest rate (%)."""
    if annual_rate <= FAIR_RATE:
        return 'fair'
    if annual_rate <= TRAP_RATE:
        return 'expensive'
    return 'trap'


def per100_loan_cost(rate_per_100, amount=0, months=12):
    """True cost of a quote like "₹3 interest per ₹100 per month" (vatti).

    The lender charges `rate_per_100` rupees every month for each ₹100 borrowed.
    """
    monthly = float(rate_per_100)
    annual = monthly * 12
    interest = float(amount) * monthly / 100 * months
    return {
        'monthly_rate': round(monthly, 2),
        'annual_rate': round(annual, 1),
        'interest_total': round(interest),
        'verdict': rate_verdict(annual),
    }


def instalment_loan_cost(received, instalment, frequency, count):
    """True annual rate of an instalment loan: daily finance, weekly microfinance, loan apps.

    Args:
        received: money actually received in hand (after any upfront deduction or fee).
        instalment: amount repaid each period.
        frequency: 'daily', 'weekly' or 'monthly'.
        count: number of instalments.

    Returns None for invalid input. The annual rate is the periodic rate found
    by IRR (bisection) times periods per year, i.e. the comparable "APR".
    """
    received, instalment, count = float(received), float(instalment), int(count)
    periods = PERIODS_PER_YEAR.get(frequency)
    if not periods or received <= 0 or instalment <= 0 or count <= 0:
        return None
    total_paid = instalment * count
    extra = total_paid - received
    if extra <= 0:
        periodic = 0.0
    else:
        def present_value(r):
            return instalment * (1 - (1 + r) ** -count) / r

        lo, hi = 1e-9, 1.0
        while present_value(hi) > received and hi < 1e6:  # widen for extreme quotes
            hi *= 2
        for _ in range(200):
            mid = (lo + hi) / 2
            if present_value(mid) > received:
                lo = mid
            else:
                hi = mid
        periodic = (lo + hi) / 2
    annual = periodic * periods * 100
    return {
        'total_paid': round(total_paid),
        'extra_paid': round(max(extra, 0)),
        'annual_rate': round(annual, 1),
        'verdict': rate_verdict(annual),
    }


# ── Safety net score ──────────────────────────────────────────────────

def eligible_schemes(age):
    """Scheme keys the user's age qualifies for (PM-JAY eligibility is family based, so always shown)."""
    if not age:
        return list(SCHEMES)
    return [k for k, s in SCHEMES.items() if s['min_age'] <= age <= s['max_age']]


def compute_safety_net(monthly_income, monthly_expenses, liquid_savings, policies=(),
                       loans=(), has_retirement_savings=False, enrolled=(), age=None):
    """Score a family's safety net and build an ordered action plan.

    Args:
        monthly_income: household monthly income (0 if unknown).
        monthly_expenses: average monthly spending (0 if unknown).
        liquid_savings: money in savings / current / salary accounts.
        policies: iterable of (policy_type, sum_assured) for active policies.
        loans: iterable of (name, annual_interest_rate, emi_amount) for active loans.
        has_retirement_savings: True if the user has EPF / PPF / NPS etc.
        enrolled: scheme keys the user says they have joined.
        age: user's age, used for scheme eligibility.
    """
    enrolled = set(enrolled)
    monthly_income = float(monthly_income or 0)
    monthly_expenses = float(monthly_expenses or 0)
    liquid_savings = float(liquid_savings or 0)

    health_cover = sum(float(sa or 0) for t, sa in policies if t in HEALTH_POLICY_TYPES)
    life_cover = sum(float(sa or 0) for t, sa in policies if t in LIFE_POLICY_TYPES)
    has_accident_policy = any(t in ACCIDENT_POLICY_TYPES for t, _ in policies)
    has_pension_policy = any(t in PENSION_POLICY_TYPES for t, _ in policies)
    if 'pmjay' in enrolled:
        health_cover += SCHEMES['pmjay']['cover']
    if 'pmjjby' in enrolled:
        life_cover += SCHEMES['pmjjby']['cover']

    # 1. Emergency fund
    months_covered = liquid_savings / monthly_expenses if monthly_expenses else 0.0
    emergency = min(months_covered / EMERGENCY_TARGET_MONTHS, 1) * 20

    # 2. Health cover
    health = min(health_cover / HEALTH_COVER_TARGET, 1) * 20

    # 3. Life cover
    life_target = max(monthly_income * 12 * LIFE_COVER_INCOME_MULTIPLE, LIFE_COVER_MIN_TARGET)
    life = min(life_cover / life_target, 1) * 20

    # 4. Accident cover + pension
    has_accident = has_accident_policy or 'pmsby' in enrolled
    has_pension = has_retirement_savings or has_pension_policy or 'apy' in enrolled
    accident_pension = (10 if has_accident else 0) + (10 if has_pension else 0)

    # 5. Debt health
    loans = [(n, float(r or 0), float(e or 0)) for n, r, e in loans]
    trap_loans = [l for l in loans if rate_verdict(l[1]) == 'trap']
    costly_loans = [l for l in loans if rate_verdict(l[1]) == 'expensive']
    total_emi = sum(e for _, _, e in loans)
    emi_ratio = total_emi / monthly_income * 100 if monthly_income else 0.0
    debt = 20.0
    if trap_loans:
        debt -= 15
    elif costly_loans:
        debt -= 8
    if emi_ratio > 50:
        debt -= 10
    elif emi_ratio > 30:
        debt -= 5
    debt = max(debt, 0)

    pillars = [
        {'key': 'emergency', 'score': round(emergency, 1)},
        {'key': 'health', 'score': round(health, 1)},
        {'key': 'life', 'score': round(life, 1)},
        {'key': 'accident_pension', 'score': accident_pension},
        {'key': 'debt', 'score': round(debt, 1)},
    ]
    score = round(sum(p['score'] for p in pillars))

    # Ordered by urgency: stop the bleeding, then cheap cover, then buffers.
    eligible = set(eligible_schemes(age))
    actions = []
    if trap_loans or costly_loans:
        actions.append({'key': 'high_cost_debt', 'loans': [n for n, _, _ in trap_loans + costly_loans]})
    if not has_accident and 'pmsby' in eligible:
        actions.append({'key': 'pmsby'})
    if life_cover < life_target and 'pmjjby' in eligible and 'pmjjby' not in enrolled:
        actions.append({'key': 'pmjjby'})
    if health_cover < HEALTH_COVER_TARGET:
        actions.append({'key': 'health_cover'})
    if monthly_expenses and months_covered < 1:
        actions.append({'key': 'emergency_starter', 'amount': round(monthly_expenses)})
    elif monthly_expenses and months_covered < EMERGENCY_TARGET_MONTHS:
        actions.append({'key': 'emergency_grow',
                        'amount': round(monthly_expenses * EMERGENCY_TARGET_MONTHS - liquid_savings)})
    if monthly_income and life_cover < life_target:
        actions.append({'key': 'term_cover', 'amount': round(life_target)})
    if not has_pension:
        actions.append({'key': 'apy' if 'apy' in eligible else 'pension'})
    if emi_ratio > 40:
        actions.append({'key': 'emi_ratio', 'pct': round(emi_ratio)})

    return {
        'score': score,
        'level': 'strong' if score >= 75 else ('fair' if score >= 45 else 'weak'),
        'pillars': pillars,
        'actions': actions,
        'months_covered': round(months_covered, 1),
        'health_cover': round(health_cover),
        'life_cover': round(life_cover),
        'life_target': round(life_target),
        'has_accident': has_accident,
        'has_pension': has_pension,
        'emi_ratio': round(emi_ratio, 1),
        'trap_loans': [{'name': n, 'rate': r} for n, r, _ in trap_loans],
        'costly_loans': [{'name': n, 'rate': r} for n, r, _ in costly_loans],
        'needs_expenses': not monthly_expenses,
        'needs_income': not monthly_income,
    }
