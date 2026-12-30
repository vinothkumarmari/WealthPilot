from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timezone
import json

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(150))
    mobile = db.Column(db.String(15))
    age = db.Column(db.Integer)
    monthly_salary = db.Column(db.Float, default=0)
    annual_salary = db.Column(db.Float, default=0)
    risk_appetite = db.Column(db.String(20), default='moderate')  # low, moderate, high
    budget_needs_pct = db.Column(db.Float, default=50)
    budget_wants_pct = db.Column(db.Float, default=30)
    budget_savings_pct = db.Column(db.Float, default=20)
    enable_grocery_offers = db.Column(db.Boolean, default=False)  # legacy, unused
    enable_price_tracker = db.Column(db.Boolean, default=True)
    future_target_year = db.Column(db.Integer, default=2040)
    enable_future_monthly_reminders = db.Column(db.Boolean, default=True)
    enable_future_quarterly_reminders = db.Column(db.Boolean, default=True)
    enable_only_critical_notifications = db.Column(db.Boolean, default=False)
    enable_sms_sync = db.Column(db.Boolean, default=False)  # Auto-read SMS from mobile
    sms_sync_token = db.Column(db.String(64))  # Token for SMS sync API auth
    profession = db.Column(db.String(100))  # IT, Doctor, Teacher, Farmer, etc.
    state = db.Column(db.String(50))  # Indian state for state-specific schemes
    language = db.Column(db.String(5), default='en')  # en, ta, hi, te
    is_admin = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    is_active_user = db.Column(db.Boolean, default=True)  # Admin can disable login
    skip_otp = db.Column(db.Boolean, default=False)  # Admin can skip OTP for this user

    @property
    def is_active(self):
        """Flask-Login checks this; disabled users cannot log in."""
        return bool(self.is_active_user)
    otp_code = db.Column(db.String(64))
    otp_expiry = db.Column(db.DateTime)
    otp_attempts = db.Column(db.Integer, default=0)
    otp_locked_until = db.Column(db.DateTime)
    pending_email = db.Column(db.String(120))
    profile_photo = db.Column(db.String(255))
    profile_photo_data = db.Column(db.LargeBinary)
    profile_photo_mime = db.Column(db.String(100))
    profile_photo_updated_at = db.Column(db.DateTime)
    active_session_nonce = db.Column(db.String(64))
    active_session_updated_at = db.Column(db.DateTime)
    failed_login_count = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime)
    last_activity = db.Column(db.DateTime)
    # MFA fields
    mfa_method = db.Column(db.String(10))  # None, 'totp', 'webauthn'
    totp_secret = db.Column(db.String(64))
    totp_confirmed = db.Column(db.Boolean, default=False)
    webauthn_credential_id = db.Column(db.Text)
    webauthn_public_key = db.Column(db.Text)
    webauthn_sign_count = db.Column(db.Integer, default=0)
    mfa_recovery_codes = db.Column(db.Text)  # JSON list of hashed codes
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    incomes = db.relationship('Income', backref='user', lazy=True, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='user', lazy=True, cascade='all, delete-orphan')
    investments = db.relationship('Investment', backref='user', lazy=True, cascade='all, delete-orphan')
    assets = db.relationship('Asset', backref='user', lazy=True, cascade='all, delete-orphan')
    policies = db.relationship('InsurancePolicy', backref='user', lazy=True, cascade='all, delete-orphan')
    schemes = db.relationship('Scheme', backref='user', lazy=True, cascade='all, delete-orphan')
    goals = db.relationship('FinancialGoal', backref='user', lazy=True, cascade='all, delete-orphan')
    sips = db.relationship('SIP', backref='user', lazy=True, cascade='all, delete-orphan')
    budgets = db.relationship('Budget', backref='user', lazy=True, cascade='all, delete-orphan')
    loans = db.relationship('Loan', backref='user', lazy=True, cascade='all, delete-orphan')
    bank_accounts = db.relationship('BankAccount', backref='user', lazy=True, cascade='all, delete-orphan')
    provident_funds = db.relationship('ProvidentFund', backref='user', lazy=True, cascade='all, delete-orphan')
    feedbacks = db.relationship('Feedback', backref='user', lazy=True, cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy=True, cascade='all, delete-orphan')
    gold_alerts = db.relationship('GoldPriceAlert', backref='user', lazy=True, cascade='all, delete-orphan')
    payment_transactions = db.relationship('PaymentTransaction', backref='user', lazy=True, cascade='all, delete-orphan')
    farmer_profile = db.relationship('FarmerProfile', backref='user', uselist=False, lazy=True, cascade='all, delete-orphan')
    farmer_logs = db.relationship('FarmerLog', backref='user', lazy=True, cascade='all, delete-orphan')
    farmer_season_plans = db.relationship('FarmerSeasonPlan', backref='user', lazy=True, cascade='all, delete-orphan')
    safety_net_profile = db.relationship('SafetyNetProfile', backref='user', uselist=False, lazy=True, cascade='all, delete-orphan')
    epf_years = db.relationship('EpfPassbookYear', backref='user', lazy=True, cascade='all, delete-orphan')


class Income(db.Model):
    __table_args__ = (
        db.Index('ix_income_user_date', 'user_id', 'date'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    source = db.Column(db.String(100), nullable=False)
    income_type = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    frequency = db.Column(db.String(20), default='monthly')  # monthly, annual, one-time
    date = db.Column(db.Date, default=lambda: datetime.now(timezone.utc).date())
    description = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Expense(db.Model):
    __table_args__ = (
        db.Index('ix_expense_user_date', 'user_id', 'date'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, default=lambda: datetime.now(timezone.utc).date())
    description = db.Column(db.String(300))
    is_recurring = db.Column(db.Boolean, default=False)
    member = db.Column(db.String(100), default='Self')  # family member
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    investment_type = db.Column(db.String(50), nullable=False)  # FD, RD, MF, Stocks, Gold, Silver, PPF, NPS, etc.
    platform = db.Column(db.String(100))  # Groww, Zerodha, SBI, etc.
    name = db.Column(db.String(150), nullable=False)
    amount_invested = db.Column(db.Float, nullable=False)
    current_value = db.Column(db.Float, default=0)
    expected_return_rate = db.Column(db.Float, default=0)
    start_date = db.Column(db.Date)
    maturity_date = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True)
    member = db.Column(db.String(100), default='Self')  # family member
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    asset_type = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    purchase_price = db.Column(db.Float, nullable=False)
    current_value = db.Column(db.Float, default=0)
    purchase_date = db.Column(db.Date)
    emi_amount = db.Column(db.Float, default=0)
    emi_remaining_months = db.Column(db.Integer, default=0)
    loan_amount = db.Column(db.Float, default=0)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class InsurancePolicy(db.Model):
    __table_args__ = (
        db.Index('ix_policy_user_status', 'user_id', 'status'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    policy_type = db.Column(db.String(50), nullable=False)  # Life, Term, Health, ULIP, Endowment, etc.
    provider = db.Column(db.String(100), nullable=False)  # TATA AIA, AXIS Max Life, Bajaj Allianz, LIC, etc.
    policy_name = db.Column(db.String(200), nullable=False)
    policy_number = db.Column(db.String(100))
    sum_assured = db.Column(db.Float, default=0)
    premium_amount = db.Column(db.Float, nullable=False)
    premium_frequency = db.Column(db.String(20), default='monthly')  # monthly, quarterly, half-yearly, yearly
    premium_due_day = db.Column(db.Integer, default=0)  # day of month the premium is due (1-31)
    start_date = db.Column(db.Date)
    maturity_date = db.Column(db.Date)
    nominee = db.Column(db.String(150))
    member = db.Column(db.String(100), default='Self')  # family member
    status = db.Column(db.String(20), default='active')  # active, matured, surrendered, lapsed
    total_paid = db.Column(db.Float, default=0)
    maturity_value = db.Column(db.Float, default=0)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    payments = db.relationship('PremiumPayment', backref='policy', lazy=True, cascade='all, delete-orphan')


class PremiumPayment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    policy_id = db.Column(db.Integer, db.ForeignKey('insurance_policy.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_date = db.Column(db.Date, nullable=False)
    note = db.Column(db.String(200))
    expense_id = db.Column(db.Integer, db.ForeignKey('expense.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Scheme(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    scheme_type = db.Column(db.String(50), nullable=False)  # Gold Scheme, Chit Fund, RD, Bonds, etc.
    provider = db.Column(db.String(100), nullable=False)  # Jeweler name, Bank, NBFC, etc.
    scheme_name = db.Column(db.String(200), nullable=False)
    installment_amount = db.Column(db.Float, nullable=False)
    installment_frequency = db.Column(db.String(20), default='monthly')
    total_installments = db.Column(db.Integer, default=0)
    paid_installments = db.Column(db.Integer, default=0)
    total_paid = db.Column(db.Float, default=0)
    maturity_value = db.Column(db.Float, default=0)
    bonus_benefit = db.Column(db.String(200))  # e.g. "1 month free gold", "5% bonus"
    start_date = db.Column(db.Date)
    maturity_date = db.Column(db.Date)
    member = db.Column(db.String(100), default='Self')  # family member
    status = db.Column(db.String(20), default='active')  # active, completed, cancelled
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class FinancialGoal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    goal_name = db.Column(db.String(150), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_saved = db.Column(db.Float, default=0)
    target_date = db.Column(db.Date)
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    category = db.Column(db.String(50))  # house, car, education, retirement, etc.
    member = db.Column(db.String(100), default='Self')  # family member
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class SIP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    fund_name = db.Column(db.String(200), nullable=False)
    platform = db.Column(db.String(100))  # Groww, Zerodha, etc.
    sip_amount = db.Column(db.Float, nullable=False)
    frequency = db.Column(db.String(20), default='monthly')
    sip_date = db.Column(db.Integer, default=1)  # day of month
    start_date = db.Column(db.Date)
    expected_return = db.Column(db.Float, default=12.0)
    total_invested = db.Column(db.Float, default=0)
    current_value = db.Column(db.Float, default=0)
    member = db.Column(db.String(100), default='Self')
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    month = db.Column(db.String(7), nullable=False)  # YYYY-MM format
    category = db.Column(db.String(50), nullable=False)
    planned_amount = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Loan(db.Model):
    __table_args__ = (
        db.Index('ix_loan_user_active', 'user_id', 'is_active'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    loan_type = db.Column(db.String(50), nullable=False)  # Home, Car, Personal, Education, Credit Card, Gold, Two Wheeler
    lender = db.Column(db.String(150), nullable=False)  # Bank/NBFC name
    loan_name = db.Column(db.String(150), nullable=False)
    principal_amount = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, nullable=False)  # Annual %
    tenure_months = db.Column(db.Integer, nullable=False)
    emi_amount = db.Column(db.Float, nullable=False)
    paid_months = db.Column(db.Integer, default=0)
    total_paid = db.Column(db.Float, default=0)
    outstanding_balance = db.Column(db.Float, default=0)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    emi_day = db.Column(db.Integer, default=5)  # Day of month EMI is deducted
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class BankAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bank_name = db.Column(db.String(150), nullable=False)
    account_type = db.Column(db.String(50), nullable=False)  # Savings, Current, Salary, FD, RD
    account_number_last4 = db.Column(db.String(4))  # last 4 digits only for security
    balance = db.Column(db.Float, default=0)
    interest_rate = db.Column(db.Float, default=0)  # annual %
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class ProvidentFund(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    pf_type = db.Column(db.String(20), nullable=False)  # EPF, VPF, GPF, PPF
    uan_number = db.Column(db.String(20))
    employer = db.Column(db.String(150))
    employee_contribution = db.Column(db.Float, default=0)  # monthly
    employer_contribution = db.Column(db.Float, default=0)  # monthly
    total_balance = db.Column(db.Float, default=0)
    interest_rate = db.Column(db.Float, default=8.25)  # current EPF rate
    start_date = db.Column(db.Date)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    category = db.Column(db.String(50), default='General')  # General, UI, Features, Bug, Suggestion
    message = db.Column(db.String(1000), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class CrisisAlert(db.Model):
    """Global crisis alerts that trigger financial suggestions for users."""
    id = db.Column(db.Integer, primary_key=True)
    crisis_type = db.Column(db.String(50), nullable=False)  # pandemic, war, oil_shock, elnino, recession, inflation, market_crash
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(1000))
    severity = db.Column(db.String(20), default='moderate')  # low, moderate, high, critical
    financial_impact = db.Column(db.String(500))  # Brief impact description
    suggestions = db.Column(db.Text)  # JSON list of financial suggestions
    affected_sectors = db.Column(db.String(500))  # comma-separated: healthcare, fuel, food, markets
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = db.Column(db.DateTime)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))  # admin who created it


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(50), default='info')  # info, warning, success, danger
    icon = db.Column(db.String(50), default='notifications')
    is_read = db.Column(db.Boolean, default=False)
    link = db.Column(db.String(200))  # optional URL to navigate to
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class GoldPriceAlert(db.Model):
    """User-defined gold price boundary alerts. Triggers notification when gold crosses threshold."""
    __table_args__ = (
        db.Index('ix_goldalert_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    karat = db.Column(db.String(10), default='24K')  # 24K, 22K, 18K, Silver
    direction = db.Column(db.String(10), nullable=False)  # 'above' or 'below'
    target_price = db.Column(db.Float, nullable=False)  # INR per gram
    is_active = db.Column(db.Boolean, default=True)
    triggered = db.Column(db.Boolean, default=False)
    triggered_at = db.Column(db.DateTime)
    triggered_price = db.Column(db.Float)  # price when triggered
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class PaymentTransaction(db.Model):
    __table_args__ = (
        db.Index('ix_payment_user_status', 'user_id', 'status'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plan_code = db.Column(db.String(20), nullable=False)  # pro_monthly, family_monthly
    amount = db.Column(db.Integer, nullable=False)  # paise
    currency = db.Column(db.String(10), default='INR')
    status = db.Column(db.String(20), default='created')  # created, paid, failed
    razorpay_order_id = db.Column(db.String(80), unique=True)
    razorpay_payment_id = db.Column(db.String(80), unique=True)
    razorpay_signature = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    paid_at = db.Column(db.DateTime)
    expires_at = db.Column(db.DateTime)  # subscription end date


class FarmerProfile(db.Model):
    __table_args__ = (
        db.Index('ix_farmer_profile_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    location_name = db.Column(db.String(150))
    district = db.Column(db.String(100))
    state_name = db.Column(db.String(100))
    land_size_acres = db.Column(db.Float, default=0)
    irrigation_type = db.Column(db.String(50))
    soil_type = db.Column(db.String(50))
    main_crop = db.Column(db.String(100))
    annual_farm_income = db.Column(db.Float, default=0)
    annual_household_income = db.Column(db.Float, default=0)
    available_cash = db.Column(db.Float, default=0)
    available_credit = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class FarmerSeasonPlan(db.Model):
    __table_args__ = (
        db.Index('ix_farmer_plan_user_date', 'user_id', 'created_at'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    crop_name = db.Column(db.String(100), nullable=False)
    season_name = db.Column(db.String(50))
    acreage = db.Column(db.Float, default=0)
    sowing_date = db.Column(db.Date)
    expected_yield = db.Column(db.Float, default=0)
    expected_price = db.Column(db.Float, default=0)
    seed_cost = db.Column(db.Float, default=0)
    fertilizer_cost = db.Column(db.Float, default=0)
    pesticide_cost = db.Column(db.Float, default=0)
    labor_cost = db.Column(db.Float, default=0)
    irrigation_cost = db.Column(db.Float, default=0)
    machinery_cost = db.Column(db.Float, default=0)
    transport_cost = db.Column(db.Float, default=0)
    interest_cost = db.Column(db.Float, default=0)
    misc_cost = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class FarmerLog(db.Model):
    __table_args__ = (
        db.Index('ix_farmer_log_user_date', 'user_id', 'entry_date'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    entry_type = db.Column(db.String(30), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Float, default=0)
    quantity = db.Column(db.Float, default=0)
    notes = db.Column(db.String(400))
    entry_date = db.Column(db.Date, default=lambda: datetime.now(timezone.utc).date())
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class FamilyMember(db.Model):
    __table_args__ = (
        db.Index('ix_family_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    relationship = db.Column(db.String(50), nullable=False)  # Spouse, Son, Daughter, Father, Mother, etc.
    age = db.Column(db.Integer)
    occupation = db.Column(db.String(100))
    monthly_income = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('family_members', lazy=True, cascade='all, delete-orphan'))


class TrackedProduct(db.Model):
    """User-tracked e-commerce products for price monitoring."""
    __table_args__ = (
        db.Index('ix_tracked_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    url = db.Column(db.String(2048), nullable=False)
    platform = db.Column(db.String(50))
    name = db.Column(db.String(500))
    image_url = db.Column(db.String(2048))
    current_price = db.Column(db.Float)
    mrp = db.Column(db.Float)
    discount_pct = db.Column(db.Integer)
    min_price = db.Column(db.Float)
    max_price = db.Column(db.Float)
    target_price = db.Column(db.Float)  # alert when price drops below
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    last_checked = db.Column(db.DateTime)
    # AI-extracted fields
    rating = db.Column(db.Float)
    rating_count = db.Column(db.Integer)
    brand = db.Column(db.String(200))
    category = db.Column(db.String(100))
    specs_json = db.Column(db.Text)  # JSON array of "key: value" strings
    ai_extracted = db.Column(db.Boolean, default=False)
    price_history = db.relationship('PriceHistory', backref='product', lazy=True, cascade='all, delete-orphan')
    owner = db.relationship('User', backref=db.backref('tracked_products', lazy=True, cascade='all, delete-orphan'))

    @property
    def specs(self):
        """Parse specs_json into a list."""
        if self.specs_json:
            try:
                return json.loads(self.specs_json)
            except (json.JSONDecodeError, TypeError):
                pass
        return []


class PriceHistory(db.Model):
    """Price snapshots for tracked products."""
    __table_args__ = (
        db.Index('ix_pricehist_product', 'product_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('tracked_product.id', ondelete='CASCADE'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class GlobalPriceSnapshot(db.Model):
    """Shared price cache across all users. Stores every price seen for a product
    across all e-commerce platforms. Enables cross-user, cross-platform history."""
    __table_args__ = (
        db.Index('ix_gps_product_key', 'product_key'),
        db.Index('ix_gps_key_platform', 'product_key', 'platform'),
    )
    id = db.Column(db.Integer, primary_key=True)
    product_key = db.Column(db.String(200), nullable=False)  # normalized product name
    product_name = db.Column(db.String(500))  # display name
    platform = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    url = db.Column(db.String(2048))
    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


# ======================== GAMIFICATION ========================

class UserStreak(db.Model):
    """Tracks daily/weekly engagement streaks per user."""
    __table_args__ = (
        db.Index('ix_streak_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    expense_streak = db.Column(db.Integer, default=0)       # consecutive days with expense entry
    login_streak = db.Column(db.Integer, default=0)          # consecutive days logged in
    budget_streak = db.Column(db.Integer, default=0)         # consecutive months with budget set
    best_expense_streak = db.Column(db.Integer, default=0)   # all-time best
    best_login_streak = db.Column(db.Integer, default=0)
    last_expense_date = db.Column(db.Date)
    last_login_date = db.Column(db.Date)
    last_budget_month = db.Column(db.String(7))              # YYYY-MM
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('streak', uselist=False, lazy=True, cascade='all, delete-orphan'))


class UserBadge(db.Model):
    """Badges earned by users for financial milestones."""
    __table_args__ = (
        db.Index('ix_badge_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    badge_key = db.Column(db.String(50), nullable=False)     # unique badge identifier
    badge_name = db.Column(db.String(100), nullable=False)   # display name
    badge_icon = db.Column(db.String(50), default='emoji_events')  # material icon
    badge_color = db.Column(db.String(20), default='#FFD700')
    category = db.Column(db.String(30), default='general')   # tracking, saving, investing, streak
    earned_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('badges', lazy=True, cascade='all, delete-orphan'))


class WealthCard(db.Model):
    """Financial Trust Score card - shareable, verifiable financial identity."""
    __table_args__ = (
        db.Index('ix_wealthcard_user', 'user_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    card_id = db.Column(db.String(20), unique=True, nullable=False)
    trust_score = db.Column(db.Integer, default=0)
    grade = db.Column(db.String(5), default='D')
    personality = db.Column(db.String(30), default='Starter')
    savings_score = db.Column(db.Integer, default=0)
    debt_score = db.Column(db.Integer, default=0)
    investment_score = db.Column(db.Integer, default=0)
    insurance_score = db.Column(db.Integer, default=0)
    emergency_score = db.Column(db.Integer, default=0)
    discipline_score = db.Column(db.Integer, default=0)
    is_public = db.Column(db.Boolean, default=False)
    verification_token = db.Column(db.String(64), unique=True)
    last_calculated = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('wealth_card', uselist=False, lazy=True, cascade='all, delete-orphan'))


# ======================== PREMIUM UPGRADE BUNDLES ========================

class CreditCard(db.Model):
    """Premium feature: Dedicated credit card tracker for bills and repayment analytics."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    card_name = db.Column(db.String(100), nullable=False)      # e.g. SBI SimplyClick, HDFC Regalia
    bank_name = db.Column(db.String(100), nullable=False)      # e.g. SBI, HDFC bank
    credit_limit = db.Column(db.Float, default=0.0)
    outstanding_amount = db.Column(db.Float, default=0.0)
    billing_day = db.Column(db.Integer, default=15)            # Day of the month billing statement is cut
    due_day = db.Column(db.Integer, default=5)                 # Day of the month due
    interest_rate = db.Column(db.Float, default=42.0)          # Typical annual % (APR)
    notes = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('credit_cards', lazy=True, cascade='all, delete-orphan'))


class SmsSyncLog(db.Model):
    """Premium feature: Logs of SMS-to-ledger matching and parsing outputs."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sender = db.Column(db.String(50))
    message_body = db.Column(db.Text, nullable=False)
    parsed_amount = db.Column(db.Float)
    parsed_type = db.Column(db.String(25))                     # 'debit' or 'credit'
    is_processed = db.Column(db.Boolean, default=True)
    notes = db.Column(db.String(300))
    received_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('sms_sync_logs', lazy=True, cascade='all, delete-orphan'))


class CasHolding(db.Model):
    """Premium feature: Consolidated Account Statement mutual fund holdings for Direct vs Regular tracking."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amfi_code = db.Column(db.String(20))
    scheme_name = db.Column(db.String(250), nullable=False)
    scheme_type = db.Column(db.String(50))                     # Equity, Debt, Hybrid
    is_direct = db.Column(db.Boolean, default=False)
    units = db.Column(db.Float, default=0.0)
    nav_value = db.Column(db.Float, default=0.0)
    holding_value = db.Column(db.Float, default=0.0)
    expense_ratio = db.Column(db.Float, default=0.0)           # Annual %
    regular_expense_ratio_est = db.Column(db.Float, default=0.0)
    annual_potential_savings = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('cas_holdings', lazy=True, cascade='all, delete-orphan'))


class EstateWill(db.Model):
    """Premium feature: Estate Planning wills & nomination draft tracker."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    will_title = db.Column(db.String(150), nullable=False)
    will_text = db.Column(db.Text, nullable=False)
    draft_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('estate_wills', lazy=True, cascade='all, delete-orphan'))


# ======================== RETAIL BUSINESS & SHOP OVERVIEW ========================

class RetailShop(db.Model):
    """Business Premium Package: Retailer and shopping mall registries."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    shop_name = db.Column(db.String(150), nullable=False)
    business_type = db.Column(db.String(100), default='General Store') # Grocery, Apparel, Mall Outlet, Food, etc.
    gstin = db.Column(db.String(15))
    contact_phone = db.Column(db.String(20))
    address = db.Column(db.String(300))
    revenue_target = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    owner = db.relationship('User', backref=db.backref('retail_shops', lazy=True, cascade='all, delete-orphan'))
    inventories = db.relationship('RetailInventory', backref='shop', lazy=True, cascade='all, delete-orphan')
    invoices = db.relationship('RetailInvoice', backref='shop', lazy=True, cascade='all, delete-orphan')


class RetailInventory(db.Model):
    """Business Premium Package: Product item registers."""
    __table_args__ = (
        db.Index('ix_retail_inv_sku', 'sku'),
    )
    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('retail_shop.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    sku = db.Column(db.String(100))                            # Barcode/SKU string
    category = db.Column(db.String(100))                       # Goods type classification
    cost_price = db.Column(db.Float, default=0.0)
    retail_price = db.Column(db.Float, default=0.0)
    stock_quantity = db.Column(db.Integer, default=0)
    reorder_level = db.Column(db.Integer, default=5)
    tax_rate_pct = db.Column(db.Float, default=18.0)           # GST tax allocation %
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class RetailInvoice(db.Model):
    """Business Premium Package: POS Bill registries."""
    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('retail_shop.id'), nullable=False)
    invoice_number = db.Column(db.String(100), unique=True, nullable=False)
    customer_name = db.Column(db.String(150), default='Walk-in Customer')
    customer_phone = db.Column(db.String(20))
    payment_mode = db.Column(db.String(25), default='Cash')   # Cash, UPI, Card, NetBanking
    sub_total = db.Column(db.Float, default=0.0)
    cgst_amount = db.Column(db.Float, default=0.0)
    sgst_amount = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    grand_total = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    invoice_items = db.relationship('RetailInvoiceItem', backref='invoice', lazy=True, cascade='all, delete-orphan')


class RetailInvoiceItem(db.Model):
    """Business Premium Package: Itemized quantities inside bills."""
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('retail_invoice.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    total_tax = db.Column(db.Float, default=0.0)
    subtotal = db.Column(db.Float, nullable=False)




class SafetyNetProfile(db.Model):
    """Suraksha — Family Safety Net: government safety schemes the user has joined."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    has_pmsby = db.Column(db.Boolean, default=False)   # PM Suraksha Bima Yojana
    has_pmjjby = db.Column(db.Boolean, default=False)  # PM Jeevan Jyoti Bima Yojana
    has_apy = db.Column(db.Boolean, default=False)     # Atal Pension Yojana
    has_pmjay = db.Column(db.Boolean, default=False)   # Ayushman Bharat PM-JAY
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))


class EpfPassbookYear(db.Model):
    """One financial year of an EPF account, read from the member's EPFO passbook PDF.

    Only yearly totals are stored. UAN and Member ID are kept masked (last 4 digits).
    """
    __table_args__ = (
        db.UniqueConstraint('user_id', 'account', 'fy_start', name='uq_epf_year'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    account = db.Column(db.String(40), nullable=False)      # masked Member ID, e.g. XXXXXXXXXXXXXXXXXX2345
    uan_masked = db.Column(db.String(20))
    establishment = db.Column(db.String(150))
    fy_start = db.Column(db.Integer, nullable=False)        # 2023 = FY 2023-24
    opening_ee = db.Column(db.Float, default=0)
    opening_er = db.Column(db.Float, default=0)
    contrib_ee = db.Column(db.Float, default=0)
    contrib_er = db.Column(db.Float, default=0)
    contrib_pension = db.Column(db.Float, default=0)
    transfer_in = db.Column(db.Float, default=0)
    withdrawal = db.Column(db.Float, default=0)
    interest_ee = db.Column(db.Float, default=0)
    interest_er = db.Column(db.Float, default=0)
    closing_ee = db.Column(db.Float, default=0)
    closing_er = db.Column(db.Float, default=0)
    verified = db.Column(db.Boolean, default=False)         # totals reconcile with EPFO's closing balance
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))


class RateSnapshot(db.Model):
    """Last successfully fetched market rates per source (e.g. 'ibja').

    Survives restarts, so when a source is down the app can show the last real
    rates marked as offline instead of simulated numbers.
    """
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(50), unique=True, nullable=False)
    data = db.Column(db.Text, nullable=False)  # JSON
    saved_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                         onupdate=lambda: datetime.now(timezone.utc))


class NewsArticle(db.Model):
    """Daily Money News: a headline from a public RSS feed (title, short summary, link only)."""
    __table_args__ = (
        db.Index('ix_news_published', 'published_at'),
    )
    id = db.Column(db.Integer, primary_key=True)
    link = db.Column(db.String(1000), unique=True, nullable=False)
    title = db.Column(db.String(500), nullable=False)
    summary = db.Column(db.String(400))
    source = db.Column(db.String(100))
    feed_id = db.Column(db.String(50))
    scope = db.Column(db.String(20))   # international, national, government, state
    topic = db.Column(db.String(20))   # profession topic of the feed, if any
    published_at = db.Column(db.DateTime, nullable=False)  # naive UTC
    fetched_at = db.Column(db.DateTime)
