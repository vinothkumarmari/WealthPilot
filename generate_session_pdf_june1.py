"""Generate PDF summary of June 1, 2026 development session."""
from datetime import datetime

HTML = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page {{ margin: 30px 40px; size: A4; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1a1a2e; line-height: 1.6; margin: 0; padding: 20px; }}
  .header {{ background: linear-gradient(135deg, #6C5CE7, #00b894); color: white; padding: 30px; border-radius: 12px; margin-bottom: 25px; }}
  .header h1 {{ margin: 0 0 5px 0; font-size: 26px; }}
  .header p {{ margin: 0; opacity: 0.9; font-size: 13px; }}
  .badge {{ display: inline-block; background: rgba(255,255,255,0.2); padding: 3px 10px; border-radius: 12px; font-size: 11px; margin-top: 8px; }}
  .section {{ background: #fff; border: 1px solid #e0e0e0; border-radius: 10px; margin-bottom: 18px; overflow: hidden; }}
  .section-header {{ background: #f8f9fa; padding: 12px 18px; border-bottom: 1px solid #e0e0e0; font-weight: 700; font-size: 15px; }}
  .section-body {{ padding: 15px 18px; font-size: 13px; }}
  .section-body ul {{ margin: 5px 0; padding-left: 20px; }}
  .section-body li {{ margin-bottom: 6px; }}
  .commit {{ display: inline-block; background: #e8f5e9; color: #2e7d32; padding: 2px 8px; border-radius: 4px; font-family: monospace; font-size: 12px; }}
  .file {{ color: #6C5CE7; font-family: monospace; font-size: 12px; }}
  .tag {{ display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; margin-right: 4px; }}
  .tag-new {{ background: #d4edda; color: #155724; }}
  .tag-update {{ background: #fff3cd; color: #856404; }}
  .tag-fix {{ background: #cce5ff; color: #004085; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th {{ background: #f1f3f5; text-align: left; padding: 8px 12px; border: 1px solid #dee2e6; }}
  td {{ padding: 8px 12px; border: 1px solid #dee2e6; vertical-align: top; }}
  .footer {{ text-align: center; color: #999; font-size: 11px; margin-top: 30px; padding-top: 15px; border-top: 1px solid #eee; }}
  .highlight {{ background: linear-gradient(135deg, #6C5CE715, #00b89408); border-left: 4px solid #6C5CE7; padding: 12px 15px; border-radius: 0 8px 8px 0; margin: 10px 0; font-size: 13px; }}
</style>
</head>
<body>

<div class="header">
  <h1>MyWealthPilot — Development Session Report</h1>
  <p>Session Date: June 1, 2026 &nbsp;|&nbsp; Developer: Vinoth Kumar &nbsp;|&nbsp; Agent: GitHub Copilot (Claude Opus 4.6)</p>
  <span class="badge">Repository: github.com/vinothkumarmari/WealthPilot</span>
  <span class="badge">Branch: main</span>
  <span class="badge">Hosting: Render (mywealthpilot.in)</span>
</div>

<!-- Session Overview -->
<div class="section">
  <div class="section-header">📋 Session Overview</div>
  <div class="section-body">
    <p>This session focused on building <strong>3 demographic-specific features</strong> targeting underserved users — daily wage workers, farmers, gig workers, and middle-class families. Additionally, app naming brainstorming and the flagship <strong>Wealth Pulse</strong> feature were completed.</p>
    <div class="highlight">
      <strong>Key Theme:</strong> "Any feature missing which actually needs or solves problems for particular workers like middle classes, farmers?" — This drove the creation of all 3 new features.
    </div>
  </div>
</div>

<!-- Commits -->
<div class="section">
  <div class="section-header">🔀 Git Commits This Session</div>
  <div class="section-body">
    <table>
      <tr><th>Commit</th><th>Message</th><th>Files Changed</th></tr>
      <tr>
        <td><span class="commit">b45e701</span></td>
        <td>Add Wealth Pulse financial health engine with animated dashboard widget</td>
        <td>3 files (ml_engine.py, dashboard.html, translations.py)</td>
      </tr>
      <tr>
        <td><span class="commit">bcbb7c9</span></td>
        <td>Add Daily Earnings Logger, EMI Affordability Calculator, Subsidy Eligibility Checker</td>
        <td>4 files, +422 lines</td>
      </tr>
      <tr>
        <td><span class="commit">c453d7b</span></td>
        <td>Update help guide with Daily Earnings Logger, EMI Affordability, Subsidy Eligibility docs</td>
        <td>1 file, +3 entries</td>
      </tr>
    </table>
  </div>
</div>

<!-- Feature 1: Wealth Pulse -->
<div class="section">
  <div class="section-header"><span class="tag tag-new">NEW</span> Feature 1: Wealth Pulse (Flagship)</div>
  <div class="section-body">
    <p><strong>Purpose:</strong> Comprehensive financial health scoring system replacing the basic health score.</p>
    <p><strong>Files Modified:</strong></p>
    <ul>
      <li><span class="file">app/ml_engine.py</span> — Added <code>calculate_wealth_pulse()</code> method (~200 lines)</li>
      <li><span class="file">app/templates/dashboard.html</span> — Animated SVG ring widget with pulse glow</li>
      <li><span class="file">app/translations.py</span> — 16 translation keys (ta/hi/te)</li>
    </ul>
    <p><strong>9 Scoring Dimensions (max 100):</strong></p>
    <table>
      <tr><th>Dimension</th><th>Weight</th><th>What It Measures</th></tr>
      <tr><td>Savings Rate</td><td>15</td><td>% of income saved monthly</td></tr>
      <tr><td>Spending Discipline</td><td>15</td><td>Budget adherence & consistency</td></tr>
      <tr><td>Emergency Fund</td><td>12</td><td>Months of expenses covered</td></tr>
      <tr><td>Debt Health</td><td>12</td><td>EMI-to-income ratio</td></tr>
      <tr><td>Investment Growth</td><td>15</td><td>Portfolio returns & allocation</td></tr>
      <tr><td>Insurance Shield</td><td>10</td><td>Coverage adequacy</td></tr>
      <tr><td>Goal Progress</td><td>10</td><td>Financial goals on track</td></tr>
      <tr><td>Net Worth</td><td>6</td><td>Assets minus liabilities trend</td></tr>
      <tr><td>Diversification</td><td>5</td><td>Investment type spread</td></tr>
    </table>
    <p><strong>Grades:</strong> Excellent (85+) → Strong (70+) → Steady (55+) → Building (40+) → Fragile (25+) → Critical (&lt;25)</p>
    <p><strong>UI:</strong> Animated SVG ring with pulse glow animation, score counter (0→final), 9 mini dimension bars, top 3 actionable advice tips.</p>
  </div>
</div>

<!-- Feature 2: Daily Earnings Logger -->
<div class="section">
  <div class="section-header"><span class="tag tag-new">NEW</span> Feature 2: Daily Earnings Logger</div>
  <div class="section-body">
    <p><strong>Target Users:</strong> Daily wage workers, farmers, gig/delivery workers, freelancers, shop owners</p>
    <p><strong>Location:</strong> Income page → "Daily Log" button in header</p>
    <p><strong>File:</strong> <span class="file">app/templates/income.html</span></p>
    <p><strong>Features:</strong></p>
    <ul>
      <li><strong>Quick Amount Buttons:</strong> ₹200, ₹300, ₹500, ₹700, ₹1,000, ₹1,500, ₹2,000</li>
      <li><strong>Source Quick-Select:</strong> Daily Wage, Farm Work, Gig/Delivery, Freelance, Shop/Business, Other</li>
      <li><strong>Smart Defaults:</strong> Today's date pre-filled, income_type="Other", frequency="one-time"</li>
      <li><strong>One-Tap Logging:</strong> Select amount → select source → tap "Log Earning" → done</li>
    </ul>
    <p><strong>How It Works:</strong> Modal popup with quick-tap buttons. POSTs to existing <code>/income</code> route with CSRF protection. No new backend code needed.</p>
  </div>
</div>

<!-- Feature 3: EMI Affordability Calculator -->
<div class="section">
  <div class="section-header"><span class="tag tag-new">NEW</span> Feature 3: EMI Affordability Calculator ("Can I Afford?")</div>
  <div class="section-body">
    <p><strong>Target Users:</strong> Middle-class families considering loans (home/car/personal/education)</p>
    <p><strong>Location:</strong> Calculators page → new "Can I Afford?" tab</p>
    <p><strong>File:</strong> <span class="file">app/templates/calculators.html</span></p>
    <p><strong>Inputs:</strong></p>
    <ul>
      <li>Monthly income (pre-filled from user's salary)</li>
      <li>Existing monthly EMIs</li>
      <li>New loan amount (quick buttons: ₹5L, 10L, 15L, 25L, 50L)</li>
      <li>Interest rate &amp; tenure</li>
    </ul>
    <p><strong>Output — DTI-Based Verdict:</strong></p>
    <table>
      <tr><th>DTI Ratio</th><th>Verdict</th><th>Color</th></tr>
      <tr><td>≤ 30%</td><td>✅ Easily Affordable</td><td>Green</td></tr>
      <tr><td>≤ 40%</td><td>⚠️ Affordable with Caution</td><td>Yellow</td></tr>
      <tr><td>≤ 50%</td><td>🔶 Risky — Tight Budget</td><td>Orange</td></tr>
      <tr><td>&gt; 50%</td><td>❌ Not Affordable</td><td>Red</td></tr>
    </table>
    <p><strong>Extra:</strong> Monthly breakdown (Income → Existing EMIs → New EMI → Remaining for Living), total interest over tenure, and if DTI &gt; 40%, suggests maximum affordable loan at 35% DTI.</p>
  </div>
</div>

<!-- Feature 4: Subsidy Eligibility Checker -->
<div class="section">
  <div class="section-header"><span class="tag tag-new">NEW</span> Feature 4: Subsidy Eligibility Checker</div>
  <div class="section-body">
    <p><strong>Target Users:</strong> Farmers, daily wage workers, low-income families, self-employed</p>
    <p><strong>Location:</strong> Government Schemes page → top card</p>
    <p><strong>File:</strong> <span class="file">app/templates/govt_schemes.html</span></p>
    <p><strong>Inputs:</strong> Monthly income, Age, Category (General/OBC/SC/ST/Minority), Occupation (Salaried/Farmer/Daily Wage/Self-Employed/Student/Senior/Homemaker)</p>
    <p><strong>14+ Schemes Matched:</strong></p>
    <table>
      <tr><th>Scheme</th><th>Benefit</th><th>Who Qualifies</th></tr>
      <tr><td>🌾 PM Kisan</td><td>₹6,000/year</td><td>All farmers</td></tr>
      <tr><td>🏥 Ayushman Bharat</td><td>₹5L free health cover</td><td>Income &lt; ₹5 lakh</td></tr>
      <tr><td>🧓 Atal Pension (APY)</td><td>₹1K-5K/month pension</td><td>Age 18-40</td></tr>
      <tr><td>🏠 PM Awas</td><td>₹1.5-2.67L subsidy</td><td>EWS/LIG income</td></tr>
      <tr><td>💼 PM Mudra</td><td>Up to ₹10L collateral-free</td><td>Self-employed, farmers</td></tr>
      <tr><td>🚀 Stand Up India</td><td>₹10L-1Cr loan</td><td>SC/ST entrepreneurs</td></tr>
      <tr><td>🔨 PM Vishwakarma</td><td>₹3L loan at 5%</td><td>Artisans & craftspeople</td></tr>
      <tr><td>⛏️ MGNREGA</td><td>100 days guaranteed work</td><td>Rural daily wage/farmers</td></tr>
      <tr><td>📊 NPS</td><td>₹50K extra tax deduction</td><td>Age 18-65</td></tr>
      <tr><td>👧 Sukanya Samriddhi</td><td>8.2% interest, tax free</td><td>Parents of girls (0-10)</td></tr>
      <tr><td>📜 KVP</td><td>Money doubles in 115 months</td><td>Any citizen</td></tr>
      <tr><td>🔥 PM Ujjwala</td><td>Free LPG connection</td><td>BPL households</td></tr>
      <tr><td>🧡 PM Vaya Vandana</td><td>7.4% guaranteed returns</td><td>Age 60+</td></tr>
      <tr><td>🏦 SCSS</td><td>8.2% quarterly payout</td><td>Age 60+</td></tr>
    </table>
    <p><strong>Implementation:</strong> Pure client-side JS — no API calls. Instant results with scheme cards showing benefit, eligibility criteria, and how to apply.</p>
  </div>
</div>

<!-- Translations -->
<div class="section">
  <div class="section-header"><span class="tag tag-update">UPDATE</span> Translations Added</div>
  <div class="section-body">
    <p><strong>File:</strong> <span class="file">app/translations.py</span> — 25+ new keys in Tamil, Hindi, Telugu</p>
    <ul>
      <li><strong>Daily Earnings:</strong> Daily Log, Daily Wage, Farm Work, Gig/Delivery, Shop/Business, Log Earning, Amount Earned Today, Quick daily earnings entry</li>
      <li><strong>EMI Affordability:</strong> Can I Afford?, Your Monthly Income, Existing Monthly EMIs, New Loan Amount, Check Affordability, Affordability Result, New EMI, Total EMI Load, DTI Ratio</li>
      <li><strong>Subsidy Checker:</strong> Check Your Eligibility, Find My Schemes, Enter your details to find which govt schemes you qualify for</li>
    </ul>
  </div>
</div>

<!-- Help Guide -->
<div class="section">
  <div class="section-header"><span class="tag tag-update">UPDATE</span> Help Guide Documentation</div>
  <div class="section-body">
    <p><strong>File:</strong> <span class="file">app/templates/help_guide.html</span></p>
    <ul>
      <li><strong>Income section:</strong> Added Daily Earnings Logger description</li>
      <li><strong>Calculators section:</strong> Added EMI Affordability ("Can I Afford?") description</li>
      <li><strong>Govt Schemes section:</strong> Added Subsidy Eligibility Checker description</li>
    </ul>
  </div>
</div>

<!-- App Naming -->
<div class="section">
  <div class="section-header">💡 App Naming Brainstorm (Research Only)</div>
  <div class="section-body">
    <p>User requested non-religious (no Sanskrit/Hindu references) app name alternatives. Top secular candidates with both .com and .in domains FREE:</p>
    <table>
      <tr><th>Name</th><th>Origin</th><th>.com</th><th>.in</th></tr>
      <tr><td>Pecunara</td><td>Latin (pecunia = money)</td><td>✅ Free</td><td>✅ Free</td></tr>
      <tr><td>Aurivyn</td><td>Latin (aurum = gold)</td><td>✅ Free</td><td>✅ Free</td></tr>
      <tr><td>Crescael</td><td>Latin (crescere = grow)</td><td>✅ Free</td><td>✅ Free</td></tr>
      <tr><td>Thrivael</td><td>Old English (thrive)</td><td>✅ Free</td><td>✅ Free</td></tr>
      <tr><td>Lucraeth</td><td>Latin (lucrum = profit)</td><td>✅ Free</td><td>✅ Free</td></tr>
      <tr><td>Numivyn</td><td>Latin (nummus = coin)</td><td>✅ Free</td><td>✅ Free</td></tr>
    </table>
    <p><em>No action taken — research only. Current name: MyWealthPilot</em></p>
  </div>
</div>

<!-- Technical Summary -->
<div class="section">
  <div class="section-header">🔧 Technical Summary</div>
  <div class="section-body">
    <table>
      <tr><th>Metric</th><th>Value</th></tr>
      <tr><td>Total Lines Added</td><td>~425+</td></tr>
      <tr><td>Files Modified</td><td>5 (income.html, calculators.html, govt_schemes.html, translations.py, help_guide.html)</td></tr>
      <tr><td>New Backend Routes</td><td>0 (all features use existing routes or client-side JS)</td></tr>
      <tr><td>New Dependencies</td><td>0</td></tr>
      <tr><td>Translation Keys Added</td><td>25+ (Tamil, Hindi, Telugu)</td></tr>
      <tr><td>Commits</td><td>3 (b45e701, bcbb7c9, c453d7b)</td></tr>
      <tr><td>Deployment</td><td>Auto-deployed via Render from GitHub main</td></tr>
    </table>
  </div>
</div>

<div class="footer">
  Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')} &nbsp;|&nbsp; MyWealthPilot Development Session &nbsp;|&nbsp; github.com/vinothkumarmari/WealthPilot
</div>

</body>
</html>"""

import os

html_path = os.path.join(os.path.dirname(__file__), "MyWealthPilot_Session_June1_2026.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(HTML)

# Try to convert to PDF
try:
    import subprocess
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not os.path.exists(edge):
        edge = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    pdf_path = html_path.replace(".html", ".pdf")
    subprocess.run([edge, "--headless", "--disable-gpu", f"--print-to-pdf={pdf_path}", f"file:///{html_path.replace(os.sep, '/')}"], timeout=30, capture_output=True)
    if os.path.exists(pdf_path):
        print(f"PDF generated: {pdf_path}")
    else:
        print(f"HTML generated (open in browser and print to PDF): {html_path}")
except Exception as e:
    print(f"HTML generated (open in browser and print to PDF): {html_path}")
    print(f"Note: {e}")
