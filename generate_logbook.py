import os
from datetime import datetime
from fpdf import FPDF

class logbookPDF(FPDF):
    def header(self):
        # Draw top accent bar
        self.set_fill_color(108, 92, 231)  # #6C5CE7 - Brand Accent
        self.rect(0, 0, 210, 8, 'F')
        
        # Header text
        if self.page_no() > 1:
            self.set_font('Helvetica', 'B', 8)
            self.set_text_color(108, 92, 231)
            self.cell(190, 8, "MYWEALTHPILOT - SYSTEM MANUAL, SPECIFICATIONS & METRICS", new_x="LMARGIN", new_y="NEXT", align='R')
            self.set_draw_color(220, 220, 220)
            self.set_line_width(0.3)
            self.line(10, 14, 200, 14)
            self.ln(3)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font('Helvetica', 'I', 8)
            self.set_text_color(120, 120, 120)
            self.cell(95, 10, "CONFIDENTIAL - PROPERTY OF MYWEALTHPILOT", new_x="RIGHT", new_y="TOP", align='L')
            self.cell(95, 10, f"Page {self.page_no()} of {self.page_no()}", new_x="LMARGIN", new_y="NEXT", align='R')

    def add_chapter_header(self, num, title):
        self.ln(4)
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(45, 52, 54)
        self.cell(190, 10, f"{num}. {title}", new_x="LMARGIN", new_y="NEXT", align='L')
        self.set_draw_color(108, 92, 231)
        self.set_line_width(0.8)
        self.line(self.get_x(), self.get_y(), self.get_x() + 190, self.get_y())
        self.ln(4)

    def add_section_header(self, title):
        self.ln(2.5)
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(108, 92, 231)
        self.cell(190, 8, title, new_x="LMARGIN", new_y="NEXT", align='L')
        self.ln(1)

    def add_text_paragraph(self, text):
        self.set_font('Helvetica', '', 9.5)
        self.set_text_color(60, 60, 60)
        self.multi_cell(190, 5.5, text)
        self.ln(2)

    def add_coded_list_item(self, bold_prefix, text_body):
        self.set_font('Helvetica', 'B', 9)
        self.set_text_color(108, 92, 231)
        self.write(5, f"  * {bold_prefix}: ")
        self.set_font('Helvetica', '', 9)
        self.set_text_color(80, 80, 80)
        self.write(5, f"{text_body}\n")
        self.ln(1.5)

# Ensure folders exist
output_dir = r"D:\vinoth\money_manager"
pdf_path = os.path.join(output_dir, "MyWealthPilot_FullFeatures_LogBook.pdf")

pdf = logbookPDF()
pdf.alias_nb_pages()
pdf.add_page()

# ======================== COVER PAGE ========================
pdf.ln(25)
pdf.set_font('Helvetica', 'B', 24)
pdf.set_text_color(108, 92, 231)
pdf.cell(190, 12, "MyWealthPilot", new_x="LMARGIN", new_y="NEXT", align='C')

pdf.set_font('Helvetica', 'B', 11)
pdf.set_text_color(100, 110, 120)
pdf.cell(190, 8, "ADVANCED AI-DRIVEN PERSONAL & BUSINESS FINANCES ENGINE", new_x="LMARGIN", new_y="NEXT", align='C')

# Drawing decorative frame
pdf.set_draw_color(108, 92, 231)
pdf.set_fill_color(248, 249, 250)
pdf.rect(15, 62, 180, 115, 'DF')

pdf.set_xy(20, 69)
pdf.set_font('Helvetica', 'B', 12)
pdf.set_text_color(45, 52, 54)
pdf.cell(170, 8, "SYSTEM METRICS & SPECIFICATIONS HANDBOOK", new_x="LMARGIN", new_y="NEXT", align='C')
pdf.ln(4)

pdf.set_x(23)
pdf.set_font('Helvetica', '', 9.5)
pdf.set_text_color(60, 60, 60)
pdf.write(5.5, "This official system logbook documents the complete codebase architecture, product feature suites, operational parameters, localization frameworks, and encryption guidelines of the MyWealthPilot financial manager platform.\n\n")

pdf.set_x(23)
pdf.write(5.5, "This logbook details the underlying engineering of our automated bookkeeping pipelines (SMS log syncing), direct-mutual-funds CAGR compounding optimization algorithms, FIDO2 fingerprint WebAuthn authentication models, and real-time point-of-sale invoice modules designed for retail shops, malls, and agricultural communities.\n\n")

pdf.set_xy(20, 190)
pdf.set_font('Helvetica', 'B', 10)
pdf.set_text_color(45, 52, 54)
pdf.cell(170, 6, "PRODUCT REFERENCE SPECIFICATIONS", new_x="LMARGIN", new_y="NEXT", align='C')
pdf.set_font('Helvetica', '', 9)
pdf.set_text_color(80, 80, 80)
pdf.cell(170, 5, "Product Owner: Vinoth Kumar - Founder & CEO", new_x="LMARGIN", new_y="NEXT", align='C')
pdf.cell(170, 5, "Official Host Domain: https://mywealthpilot.in", new_x="LMARGIN", new_y="NEXT", align='C')
pdf.cell(170, 5, "Database Schema Build: DB_V1.3.0 // 33 Tables Mapped", new_x="LMARGIN", new_y="NEXT", align='C')
pdf.cell(170, 5, "Date Compiled: July 15, 2026", new_x="LMARGIN", new_y="NEXT", align='C')

# ======================== PAGE 2: TECH STACK UNDER THE HOOD ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("1", "CORE SYSTEM ARCHITECTURE & TECH STACK")
pdf.add_text_paragraph(
    "MyWealthPilot is built using a highly decoupled, modular application factory pattern. "
    "The application initializes through an app factory constructor (create_app()) that binds key extensions, "
    "defines session security standards, sets HTTP headers, and registers Jinja2 controllers."
)

pdf.add_section_header("1.1 Underlying Language & Libraries")
pdf.add_coded_list_item("Python 3.12/3.14 Framework", "The backend server engine is built on Flask 3.0, taking advantage of secure blueprint routing groups, wrapped exceptions, and thread-pooled operations.")
pdf.add_coded_list_item("In-Memory Math (NumPy)", "Used inside the Financial Recommendation Engine (ml_engine.py) to run localized linear regressions, standard deviation models for gold rate predictions, and probability algorithms.")
pdf.add_coded_list_item("Frontend Stack", "Constructed using PWA standards, supported natively across Android, iOS, and PC. Front-end grids rely on Bootstrap 5.3 markup, jQuery 3.7.1, Chart.js 4.4.1 (charts), and Google Material Icons.")

pdf.add_section_header("1.2 Database Registries & Connection Pool Optimization")
pdf.add_text_paragraph(
    "In development, SQLite 3 is utilized as a local, zero-config relational store. "
    "In production, the platform connects to a high-capacity PostgreSQL 15 database hosted on Supabase (Asia Pacific southeast region). "
    "Because the Supabase free tier utilizes PgBouncer in transaction pooling mode, the SQLAlchemy backend carries custom pool settings:"
)
pdf.add_coded_list_item("Pool Pre-Ping", "The engine runs pool_pre_ping: True to verify active connection channels before dispatching user transactions, gracefully preventing connection dropout exceptions.")
pdf.add_coded_list_item("Strict Size Limits", "Limits connections to pool_size: 2 with max_overflow: 1 to prevent overflowing PgBouncer's concurrent limits during traffic spikes.")
pdf.add_coded_list_item("Disable Prepared Statements", "Sets 'prepare_threshold': None inside connect_args connection parameters, rendering transaction queries fully compatible with PgBouncer transaction configurations.")

# ======================== PAGE 3: SECURITY, SESSIONS & SECURITY HEADERS ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("2", "SECURITY, SESSIONS & CRYPTOGRAPHIC SECTORS")
pdf.add_text_paragraph(
    "Data security and user privacy are prioritized across all operations. "
    "All client-server sessions are protected by modern cryptographic safeguards:"
)

pdf.add_section_header("2.1 Triple-Tier Authentication & Lockouts")
pdf.add_coded_list_item("Salted Hashing (Bcrypt)", "All user passwords undergo PBKDF2-SHA256 iterations with randomized salt parameters via Werkzeug, neutralizing rainbow table attacks.")
pdf.add_coded_list_item("Brute-Force Protection", "Enforces a five-strike rule: after 5 failed login entries, the specific user ID is locked in-database for 15 minutes (locked_until datetime stamp).")
pdf.add_coded_list_item("Dynamic MFA Verification", "Supports multi-factor authentications. Users can opt for Google Authenticator (OTP codes checked via pyotp valid-time windows) or biometric FIDO2 credentials (verified using WebAuthn standard public keys and credential IDs).")
pdf.add_coded_list_item("Double OTP Hardening", "Dual email registration OTP checks are executed with a 3-minute strict expiration window, utilizing secure HMACS on the server.")

pdf.add_section_header("2.2 Session Security & Custom HTTP Security Handlers")
pdf.add_text_paragraph(
    "All session cookies carry rigid server directives to mitigate session high-jacking, cross-site scripting (XSS), and injection vectors:"
)
pdf.add_coded_list_item("SESSION_COOKIE_HTTPONLY = True", "Blocks client-side browser scripts (JavaScript) from accessing session values, entirely preventing cross-site scripting (XSS) cookie theft.")
pdf.add_coded_list_item("SESSION_COOKIE_SECURE = True", "Forces the browser to transmit session cookie packets ONLY over encrypted HTTPS channels (enforced automatically in production).")
pdf.add_coded_list_item("SESSION_COOKIE_SAMESITE = 'Lax'", "Blocks browsers from sending session cookies along with cross-site requests, mitigating Cross-Site Request Forgery (CSRF).")
pdf.add_coded_list_item("Strict Security Headers", "The application factory injects defensive headers: Content-Security-Policy (directing script-sources strictly), X-Content-Type-Options: nosniff, and X-Frame-Options: SAMEORIGIN.")

# ======================== PAGE 4: STARTER FEATURE MODULE DETAILED EXPLANATION ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("3", "STARTER FEATURE SUITE (FREE FOREVER)")
pdf.add_text_paragraph(
    "The basic Starter plan covers core personal money management modules, "
    "enabling users to structure healthy financial habits with zero initial costs."
)

pdf.add_section_header("3.1 Dynamic Cashflow Dashboard & Wealth Score")
pdf.add_text_paragraph(
    "The Dashboard serves as the central control center. It dynamically reads user inputs to calculate a global Wealth Score and personality metric. "
    "A sophisticated in-database query parses monthly salary entries, daily category-wise outgoing expenses, and outstanding liabilities to render interactive visual graphs using Chart.js on the client."
)

pdf.add_section_header("3.2 Income & Expense Ledgers (50/30/20 Rule)")
pdf.add_text_paragraph(
    "The Expense engine automates financial sorting under standard personal budgeting parameters:"
)
pdf.add_coded_list_item("Automatic Salary Synchronization", "When a user logs a monthly transaction under type 'Salary' inside the Income ledger, the backend controller automatically updates their profile configuration, projecting annual figures and scaling financial advice charts.")
pdf.add_coded_list_item("The 50/30/20 Rule", "The algorithm divides expenses into 'Needs' (essential costs like housing, groceries, and utilities), 'Wants' (entertainment, travel, and luxury item purchases), and 'Savings' (investments or loan repayments).")
pdf.add_coded_list_item("Active Warnings", "If needs exceed 50% or discretionary wants surge past 30%, warning cards are rendered to help the user re-adjust their spending habits before interest leaks occur.")

pdf.add_section_header("3.3 Credit Card Outstanding Tracker")
pdf.add_coded_list_item("Utilization Ratios", "Users can track credit limits and active outstandings. If their card utilization ratio exceeds 30%, the system flags a credit-penalization warning card.")
pdf.add_coded_list_item("Billing Statements Cycle", "Input parameters log billing statement dates and payment due days, triggering recurring notifications so users never miss a billing cycle.")

# ======================== PAGE 5: PRO FEATURE DETAILED EXPLANATION ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("4", "PRO SMART MODULE SUITE (Rs. 99 /MONTH)")
pdf.add_text_paragraph(
    "The Pro plan unlocks premium AI insights, automatic parsing engines, "
    "and long-term inflation-adjusted financial calculators."
)

pdf.add_section_header("4.1 CAS Mutual Fund Optimizer (Direct vs Regular)")
pdf.add_text_paragraph(
    "Consolidated Account Statements (CAS) are parsed to identify regular mutual fund plans and project massive direct compound savings:"
)
pdf.add_coded_list_item("Commissions Leakage Detection", "The optimizer parses incoming holdings and identifies 'Regular plans' (where intermediaries pocket trailing commissions of up to 1% - 1.5% annually).")
pdf.add_coded_list_item("Mathematical Compounding Model", "Uses standard compound return projection models: PV * ((1 + R_direct)^N - (1 + R_regular)^N) to calculate how much capital is lost. Over 10-year and 25-year horizons, this trailing leak compound calculation illustrates how users can recoup significant capital by switching plans.")

pdf.add_section_header("4.2 Gold Price Forecasting & Boundary Alerts")
pdf.add_coded_list_item("Historical Volatility Heuristics", "Cross-correlates domestic Indian gold rates, USD/INR conversion rates, and global COMEX/MCX futures index prices to forecast precious commodity trends.")
pdf.add_coded_list_item("Boundary Alert Triggers", "Users can set 'above' or 'below' price target thresholds. Background workers poll active rates, triggering notifications the moment gold crosses the specified boundary.")

pdf.add_section_header("4.3 Tax Planner (Old vs New Regime)")
pdf.add_text_paragraph(
    "Automates professional tax-saving assessments under current Indian Tax laws. "
    "Calculates deduction limits under Section 80C (EPF/PPF/ELSS), 80D (health insurance), and 80CCD (NPS). "
    "The core pricing controller evaluates the user's taxable income and projects their tax liability under both the Old and New regimes, recommending the most tax-efficient structure."
)

# ======================== PAGE 6: SPECIALIZED PACKAGES (FARMER & RETAIL) ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("5", "SPECIALIZED PACKAGE BUNDLES")
pdf.add_text_paragraph(
    "MyWealthPilot stands out by providing highly specialized packages "
    "tailored for agricultural producers and small-scale business merchants."
)

pdf.add_section_header("5.1 Farmer Smart Monthly Package (Rs. 149 /month)")
pdf.add_text_paragraph(
    "An advanced agricultural money manager that empowers farmers to plan and run farm operations with complete financial oversight:"
)
pdf.add_coded_list_item("Cultivation Profiler", "Logs soil types, acreage, primary crops, and irrigation styles to map capital availability.")
pdf.add_coded_list_item("Season Crop Budgeting", "Audits crop costs (seeds, fertilizer, labor, and transport) against revenue projections, calculating precise break-even unit prices and crop yield requirements.")
pdf.add_coded_list_item("wttr.in Weather Advisor", "Pulls live weather summaries. If rain is >60%, it alerts against spraying pesticides. If wind is >20km/h, it advises against foliar sprays to prevent chemical drift.")
pdf.add_coded_list_item("Voice Assistant Helper", "A voice/text-enabled conversational assistant that answers complex crop budgeting, subsidy, and farm loan queries.")

pdf.add_section_header("5.2 Retail Smart POS Billing Package (Rs. 299 /month)")
pdf.add_text_paragraph(
    "A full post-of-sale (POS) cashier and stock inventory tracker designed for malls, grocers, and boutiques:"
)
pdf.add_coded_list_item("Multi-Outlet registries", "Allows business owners to manage multiple shops on one account, using separate GSTIN codes, revenue targets, and localized profiles.")
pdf.add_coded_list_item("POS Billing Terminal", "A touch-friendly billing cart where employees can add inventoried items, select quantities, apply discounts, and instantly generate clean consumer receipts.")
pdf.add_coded_list_item("SGST & CGST Tax Calculators", "Automatically calculates sub-totals, CGST, and SGST segments based on standard tax brackets (0%, 5%, 12%, 18%, 28%).")
pdf.add_coded_list_item("Accounting Auto-Sync", "Settle printed sales bills to auto-record income records onto user ledgers instantly.")
pdf.add_coded_list_item("Automated Inventory Alerts", "Automatically checks and updates stock levels after every sale, triggering low-stock indicators when quantities drop below reorder levels.")

# ======================== PAGE 7: FAMILY SUITE PACKAGE ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("6", "FAMILY MULTI-SUITE PACKAGE (Rs. 199 /MONTH)")
pdf.add_text_paragraph(
    "The Family Plan allows household groups to consolidate their budgets, "
    "save for shared milestones, and safeguard their financial legacy."
)

pdf.add_section_header("6.1 Group Ledger Consolidation & Member Managers")
pdf.add_coded_list_item("5-Member Accounts", "Add and manage up to five independent family member files on a single primary subscription account.")
pdf.add_coded_list_item("Consolidated Family Board", "Renders a master dashboard displaying aggregate monthly income, pooled spending, total family debts, and combined net worth.")
pdf.add_coded_list_item("Joint Goals & Split Ledgers", "Set shared targets (e.g. house purchase, vacation), track contributions from different members, other expenses, and manage shared utility bills.")

pdf.add_section_header("6.2 Estate Planning & Succession Wills")
pdf.add_text_paragraph(
    "Saves households from costly legal inheritance issues through proactive nomination audits and legal draft builders:"
)
pdf.add_coded_list_item("Nominee Coverage Factor (%)", "Scans user assets, saving reserves, life/health policies, and investments to identify entries missing registered nominee details, mapping their overall 'Nominee Coverage Ratio' on the dashboard.")
pdf.add_coded_list_item("Dynamic Legal Will Drafter", "Generates the user's Last Will and Testament dynamically based on active holdings, named legal beneficiaries, and designated executors.")
pdf.add_coded_list_item("Print-Ready Exports", "Instantly compiles and exports Will documents to plain, easily printable `.txt` and `.doc` files, ready for legal verification and signatures.")

# ======================== APPENDED SECTOR: THE COMPREHENSIVE FEATURES USER MANUAL ========================
pdf.add_page()
pdf.ln(5)
pdf.add_chapter_header("7", "APPENDIX: PREMIUM FEATURES USER MANUAL")
pdf.add_text_paragraph(
    "This appended user manual provides clear, step-by-step operating instructions "
    "and system setup guides for all advanced features and newly introduced premium modules."
)

pdf.add_section_header("7.1 Automated Smartphone SMS Syncing")
pdf.add_text_paragraph(
    "Our SMS syncing engine eliminates manual expense entries. To set up: "
    "1. Navigate to your Profile settings and check 'Enable SMS Syncing'. "
    "2. The system will generate a secure, cryptographic 64-character token unique to your device. "
    "3. Enter this token in your Android Wrapper PWA client when prompted. "
    "4. The background task reads native banking credit/debit texts and dispatches transaction payloads to the API endpoint `/api/sync-sms`. "
    "All incoming transaction events are parsed instantly via dynamic card rules, categorized automatically, and synced to your database."
)

pdf.add_section_header("7.2 Optical Character Recognition (OCR) Policy Scanners")
pdf.add_text_paragraph(
    "Never waste time typing policy parameters again. In the Policies tab, click the 'OCR Scan Document' terminal: "
    "1. Upload or snap an image of your LIC, Max Life, HDFC, or Bajaj Allianz statement as a PDF, PNG, or JPG. "
    "2. The system scans the document on-the-fly and automatically detects target fields. "
    "3. Regular expressions match details such as Policy Type, Provider bank, Sum Assured figures, Premium Costs, and Expiry Dates. "
    "4. Select 'Confirm Auto-Extracted Details' to populate your Active Protection Portfolio immediately."
)

pdf.add_section_header("7.3 CAS Mutual Fund Portfolio Optimizer")
pdf.add_text_paragraph(
    "Discover hidden costs in your investments. To audit commission leakages: "
    "1. Upload your Consolidated Account Statement (CAS) PDF file (sent by CDSL/NSDL or downloaded from Karvy/CAMS). "
    "2. The optimizer scans all listed mutual fund schemes and cross-examines their names. "
    "3. Funds categorized as 'Regular' are marked, and their expense ratio is compared head-to-head with their zero-commission 'Direct' counterparts. "
    "4. An interactive timeline shows the savings compounding curve over 10-year and 25-year investment horizons. This visual model clearly illustrates how much you save on the Direct Plan."
)

pdf.add_section_header("7.4 Succession & Wills Estate Planner")
pdf.add_text_paragraph(
    "Draft your legacy with total legal and operational confidence: "
    "1. Check your overall Nominee Coverage Factor (%) on the dashboard. The system audits your bank accounts, assets, sips, and investments, highlighting which holdings lack a named nominee. "
    "2. If the coverage is low, click 'Begin Drafting Last Will'. "
    "3. Fill in details for your Primary Heirs, Designated Will Executor, and any custom assets distribution splits. "
    "4. The system automatically structures your selections into a formal, legal document. "
    "5. Click 'Download Will Copy' to export a clean, formatted plain text draft ready for print, registration, and signatures."
)

pdf.add_section_header("7.5 Retail POS Billing Terminal & Shop Inventories")
pdf.add_text_paragraph(
    "A full billing terminal and inventory management setup tailored for retailers: "
    "1. Click 'Register Business' and fill in your Shop Name, category description, and Indian GSTIN identification. "
    "2. To stock your inventory, enter items with cost prices, retail selling rates, quantities, reorder thresholds, and GST brackets (0% to 28%). "
    "3. The interactive POS Billing tab loads items instantly upon clicking. "
    "4. On-the-fly cart selectors calculate CGST/SGST sums, apply discount codes, and adjust stock quantities. "
    "5. Settle receipts to auto-sync daily totals as business income entries on your primary MyWealthPilot Income sheet!"
)

# Save file
pdf.output(pdf_path)
print("SUCCESS: Full Features Logbook created under money_manager folder successfully.")
