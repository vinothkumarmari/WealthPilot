"""
Personal Inflation Rate engine.

Official CPI measures an average household's basket. A family that spends a
large share on school fees and hospital bills feels much higher inflation than
CPI reports. This module weights category-level inflation by the user's own
spending basket to estimate *their* inflation rate, then translates it into
rupees: what inflation costs them per year, and how fast idle cash is eroding.

Pure Python (no Flask / SQLAlchemy) so it can be unit tested in isolation.
"""
from datetime import date

# Long-run annual inflation estimates (%) per expense category for Indian
# households. These are reference assumptions, not live official data —
# update them periodically against MoSPI CPI category indices.
CATEGORY_INFLATION = {
    'Housing': 6.0,           # rent & maintenance
    'Food & Groceries': 6.5,  # CPI food has historically outpaced headline CPI
    'Transportation': 5.0,    # fuel, fares, vehicle running costs
    'Utilities': 4.5,         # electricity, gas, mobile, internet
    'Healthcare': 12.0,       # medical inflation runs far above CPI
    'Insurance': 10.0,        # health premiums are repriced with medical costs
    'Education': 10.0,        # school & college fees
    'Entertainment': 5.0,
    'Shopping': 4.0,          # clothing, electronics (electronics often deflate)
    'Personal Care': 5.0,
}

# Long-term average headline CPI (approx.), used for comparison and for any
# consumption category without a specific estimate.
NATIONAL_CPI_REFERENCE = 5.0

# Not consumption: EMIs are fixed in nominal terms, savings/investments are
# not prices. These are left out of the inflation basket entirely.
NON_CONSUMPTION_CATEGORIES = {'Loan', 'Debt Payments', 'Savings', 'Investments'}

# Interest assumed for a savings account whose rate the user hasn't entered.
DEFAULT_SAVINGS_RATE = 3.0

# Account types that represent idle cash rather than locked deposits.
IDLE_CASH_ACCOUNT_TYPES = {'Savings', 'Current', 'Salary'}

BASKET_MONTHS = 12


def category_rate(category):
    """Annual inflation estimate (%) for an expense category."""
    return CATEGORY_INFLATION.get(category, NATIONAL_CPI_REFERENCE)


def _month_key(d):
    return (d.year, d.month)


def _shift_month(year, month, delta):
    """Return (year, month) moved by `delta` months."""
    idx = year * 12 + (month - 1) + delta
    return idx // 12, idx % 12 + 1


def _basket_months(expenses, today):
    """Months used for the basket: the last 12 complete months that have data.

    Falls back to the current (partial) month when the user has only just
    started logging, so a new user still gets a result.
    """
    current = _month_key(today)
    oldest = _shift_month(today.year, today.month, -BASKET_MONTHS)
    months = {_month_key(d) for d, _, _ in expenses if oldest <= _month_key(d) < current}
    if not months and any(_month_key(d) == current for d, _, _ in expenses):
        months = {current}
    return months


def _spending_growth(expenses, today):
    """Year-on-year change of the last 3 complete months vs the same months a year earlier.

    Returns None unless both periods have data in all three months, so a half
    logged year doesn't masquerade as a spending drop.
    """
    recent = [_shift_month(today.year, today.month, -i) for i in (1, 2, 3)]
    year_ago = [_shift_month(y, m, -12) for y, m in recent]
    totals = {}
    for d, category, amount in expenses:
        if category in NON_CONSUMPTION_CATEGORIES:
            continue
        totals[_month_key(d)] = totals.get(_month_key(d), 0.0) + amount
    if not all(totals.get(m) for m in recent + year_ago):
        return None
    now_total = sum(totals[m] for m in recent)
    then_total = sum(totals[m] for m in year_ago)
    return round((now_total - then_total) / then_total * 100, 1)


def compute_personal_inflation(expenses, today=None, bank_accounts=()):
    """Estimate a user's personal inflation rate from their own spending.

    Args:
        expenses: iterable of (date, category, amount) tuples.
        today: reference date (defaults to date.today()).
        bank_accounts: iterable of (account_type, balance, interest_rate) tuples.

    Returns a dict, or None when there is no consumption spending to weigh.
    """
    today = today or date.today()
    expenses = [(d, c or 'Miscellaneous', float(a or 0)) for d, c, a in expenses if d]
    months = _basket_months(expenses, today)

    by_category = {}
    for d, category, amount in expenses:
        if _month_key(d) in months and category not in NON_CONSUMPTION_CATEGORIES and amount > 0:
            by_category[category] = by_category.get(category, 0.0) + amount

    basket_total = sum(by_category.values())
    if basket_total <= 0:
        return None

    n_months = len(months)
    categories = []
    personal_rate = 0.0
    for category, total in by_category.items():
        weight = total / basket_total
        rate = category_rate(category)
        contribution = weight * rate
        personal_rate += contribution
        categories.append({
            'category': category,
            'monthly': total / n_months,
            'weight_pct': round(weight * 100, 1),
            'rate': rate,
            'contribution': round(contribution, 2),
        })
    categories.sort(key=lambda c: c['contribution'], reverse=True)
    for c in categories:
        c['contribution_share_pct'] = round(c['contribution'] / personal_rate * 100, 1) if personal_rate else 0

    personal_rate = round(personal_rate, 2)
    basket_monthly = basket_total / n_months
    spending_growth = _spending_growth(expenses, today)

    idle_cash = 0.0
    idle_interest_weighted = 0.0
    for account_type, balance, interest in bank_accounts:
        balance = float(balance or 0)
        if account_type in IDLE_CASH_ACCOUNT_TYPES and balance > 0:
            idle_cash += balance
            idle_interest_weighted += balance * (float(interest) if interest else DEFAULT_SAVINGS_RATE)
    idle_interest = round(idle_interest_weighted / idle_cash, 2) if idle_cash else 0.0

    return {
        'months_of_data': n_months,
        'personal_rate': personal_rate,
        'national_rate': NATIONAL_CPI_REFERENCE,
        'gap': round(personal_rate - NATIONAL_CPI_REFERENCE, 2),
        'basket_monthly': round(basket_monthly),
        'annual_inflation_cost': round(basket_monthly * 12 * personal_rate / 100),
        'extra_monthly_next_year': round(basket_monthly * personal_rate / 100),
        'basket_monthly_5y': round(basket_monthly * (1 + personal_rate / 100) ** 5),
        'categories': categories,
        'top_drivers': [c['category'] for c in categories[:3]],
        'spending_growth': spending_growth,
        # Spending growth beyond price inflation = consuming more, not just paying more.
        'lifestyle_creep': round(spending_growth - personal_rate, 1) if spending_growth is not None else None,
        'idle_cash': round(idle_cash),
        'idle_interest': idle_interest,
        'idle_real_return': round(idle_interest - personal_rate, 2) if idle_cash else 0.0,
        'idle_annual_erosion': round(max(idle_cash * (personal_rate - idle_interest) / 100, 0)),
    }
