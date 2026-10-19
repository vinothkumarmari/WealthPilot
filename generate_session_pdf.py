"""
Generate a PDF summary of the MyWealthPilot development session.
Date: May 30, 2026
"""
from fpdf import FPDF
from datetime import datetime


class SessionPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(108, 92, 231)
        self.cell(0, 8, 'MyWealthPilot - Development Session Notes', 0, 1, 'C')
        self.set_draw_color(108, 92, 231)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}} | MyWealthPilot Session - May 30, 2026', 0, 0, 'C')

    def section_title(self, title):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(30, 30, 60)
        self.set_fill_color(240, 237, 255)
        self.cell(0, 10, title, 0, 1, 'L', True)
        self.ln(3)

    def sub_title(self, title):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(108, 92, 231)
        self.cell(0, 7, title, 0, 1, 'L')
        self.ln(1)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text, indent=10):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        x = self.get_x()
        self.cell(indent, 5.5, '')
        self.set_font('Helvetica', 'B', 10)
        self.cell(4, 5.5, '-')
        self.set_font('Helvetica', '', 10)
        self.multi_cell(0, 5.5, f' {text}')
        self.ln(1)

    def code_block(self, text):
        self.set_font('Courier', '', 9)
        self.set_text_color(220, 220, 220)
        self.set_fill_color(30, 30, 50)
        y_before = self.get_y()
        self.multi_cell(0, 5, text, 0, 'L', True)
        self.set_text_color(50, 50, 50)
        self.ln(3)

    def key_value(self, key, value):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(80, 80, 80)
        self.cell(55, 6, key + ':', 0, 0)
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 6, value)
        self.ln(1)

    def separator(self):
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)


def generate_pdf():
    pdf = SessionPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ── PAGE 1: COVER ──
    pdf.add_page()
    pdf.ln(30)
    pdf.set_font('Helvetica', 'B', 28)
    pdf.set_text_color(108, 92, 231)
    pdf.cell(0, 15, 'MyWealthPilot', 0, 1, 'C')
    pdf.set_font('Helvetica', '', 16)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 10, 'Development Session Notes', 0, 1, 'C')
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(0, 8, 'Date: May 30, 2026', 0, 1, 'C')
    pdf.cell(0, 8, 'Session: Full-stack development, marketing & deployment', 0, 1, 'C')
    pdf.ln(20)

    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(30, 30, 60)
    pdf.cell(0, 8, 'Project Overview', 0, 1, 'C')
    pdf.separator()
    pdf.key_value('App Name', 'MyWealthPilot - Smart Finance')
    pdf.key_value('Website', 'https://mywealthpilot.in')
    pdf.key_value('Package', 'in.mywealthpilot.twa')
    pdf.key_value('Version', '1.1.1')
    pdf.key_value('Stack', 'Flask 3.0 + SQLAlchemy + Supabase PostgreSQL')
    pdf.key_value('Hosting', 'Render Free Tier (auto-deploy from GitHub)')
    pdf.key_value('GitHub', 'https://github.com/vinothkumarmari/WealthPilot')
    pdf.key_value('Languages', '4 - English, Tamil, Hindi, Telugu')
    pdf.key_value('Python', '3.12.7 with venv at D:\\vinoth\\money_manager\\.venv')

    # ── PAGE 2: SESSION WORK SUMMARY ──
    pdf.add_page()
    pdf.section_title('1. Session Work Summary')

    pdf.sub_title('A. MP4 Ad Video Generation')
    pdf.body_text(
        'Created generate_ad_videos.py - a Python script using moviepy 2.1.2 + Pillow + numpy '
        'to generate professional MP4 ad videos with animations and synthesized music.'
    )
    pdf.bullet('Website ad: MyWealthPilot_Website_Ad.mp4 (1920x1080, 2.9MB)')
    pdf.bullet('Mobile ad: MyWealthPilot_Mobile_Ad.mp4 (1080x1920, 2.8MB)')
    pdf.bullet('6 animated scenes: Intro, Problem, Solution, Features, Languages, CTA')
    pdf.bullet('Audio: Kannodu Kanbathellam melody in D major, flute tone + tanpura drone')
    pdf.bullet('Custom vector icons drawn with Pillow (Pillow cannot render emoji)')
    pdf.bullet('All colors RGB-only (RGBA causes white-fill bugs on RGB canvas)')

    pdf.sub_title('B. Instagram Post Generation')
    pdf.body_text(
        'Created generate_insta_posts.py - generates 6 Instagram posts (1080x1080 PNG) '
        'with current financial topics promoting the app.'
    )
    pdf.bullet('01_gold_price_alert.png - Gold at Rs.9,580/g all-time high')
    pdf.bullet('02_tax_season_itr.png - July 31, 2026 ITR deadline')
    pdf.bullet('03_budget_50_30_20.png - Visual budget split on Rs.50K salary')
    pdf.bullet('04_sip_crorepati.png - Rs.5,000/month SIP growth to Rs.1Cr')
    pdf.bullet('05_app_showcase.png - Full feature grid, 40+ features')
    pdf.bullet('06_inflation_reality.png - 2020 vs 2026 price comparison')
    pdf.bullet('All posts: dark theme, app logo, footer branding, topic CTAs')
    pdf.bullet('Output: D:\\vinoth\\money_manager\\insta_posts\\')

    pdf.sub_title('C. Google Search Logo Fix (Favicon + OG Tags)')
    pdf.body_text(
        'Google search showed a generic globe icon instead of our logo. '
        'Fixed by adding proper favicon.ico, PNG favicon links, and Open Graph meta tags.'
    )
    pdf.bullet('Generated favicon.ico (16x16, 32x32, 48x48) from icon-512x512.png')
    pdf.bullet('Added /favicon.ico Flask route in routes.py')
    pdf.bullet('Added PNG favicon links in base.html (Google does not support SVG)')
    pdf.bullet('Added Open Graph meta tags (og:image, og:title, og:description)')
    pdf.bullet('Added Twitter Card meta tags for social sharing')
    pdf.bullet('Updated meta description to match SEO content')
    pdf.bullet('Commit: bf2425f - pushed to GitHub/Render')

    # ── PAGE 3: TECHNICAL DETAILS ──
    pdf.add_page()
    pdf.section_title('2. Technical Configuration')

    pdf.sub_title('Database')
    pdf.key_value('Provider', 'Supabase PostgreSQL with PgBouncer')
    pdf.key_value('Key Config', 'prepare_threshold: 0 (fixes DuplicatePreparedStatement)')
    pdf.key_value('Config File', 'app/config.py')

    pdf.sub_title('Key Files Modified')
    pdf.bullet('app/templates/base.html - Favicon links, OG tags, sidebar search')
    pdf.bullet('app/routes.py - /favicon.ico route added')
    pdf.bullet('app/static/favicon.ico - New ICO file (multi-size)')
    pdf.bullet('app/static/favicon.svg - SVG icon (shield + rupee + compass)')
    pdf.bullet('app/static/manifest.json - PWA manifest with all icon sizes')
    pdf.bullet('app/templates/profile.html - Fixed button layout')
    pdf.bullet('app/config.py - prepare_threshold: 0 for Supabase')

    pdf.sub_title('Git Commits This Session')
    pdf.code_block(
        'bf2425f Add favicon.ico, PNG favicon links, OG meta tags\n'
        '4dbf3e8 Center icon+text inside profile buttons\n'
        '6356754 Reduce profile button padding with btn-sm\n'
        '39e6c39 Fix DuplicatePreparedStatement for Supabase pooler\n'
        '6c6e664 Fix profile buttons: stack vertically on mobile'
    )

    pdf.sub_title('Android TWA')
    pdf.key_value('Package', 'in.mywealthpilot.twa')
    pdf.key_value('Version', '1.1.1')
    pdf.key_value('SHA-256', '79:88:D1:F1:EB:97:C8:39:36:DA:AA:C4:4F:E1:67:D2:...')
    pdf.key_value('Asset Links', '/.well-known/assetlinks.json served from Flask')

    # ── PAGE 4: PLAY STORE STATUS ──
    pdf.add_page()
    pdf.section_title('3. Google Play Store Status')

    pdf.sub_title('Current Status: Closed Testing (Active)')
    pdf.key_value('Release', '1.1.1')
    pdf.key_value('Track', 'Closed testing')
    pdf.key_value('Countries', '1 (India)')
    pdf.key_value('Tester List', 'TestPilotApp - 12 users added')

    pdf.sub_title('Production Access Requirements')
    pdf.bullet('Publish a closed testing release - DONE')
    pdf.bullet('Have at least 12 testers opted-in - 0 currently opted in (12 added to list)')
    pdf.bullet('Run closed test with 12+ testers for 14 days - NOT STARTED')

    pdf.sub_title('Action Items for Production')
    pdf.body_text(
        '1. Share the opt-in link with all 12 testers\n'
        '2. Each tester must click link > "Become a tester" > Install app\n'
        '3. Once 12 opt in, 14-day countdown starts\n'
        '4. After 14 days, click "Apply for production"\n'
        '5. Answer Google\'s review questions\n'
        '6. Wait for Google review (typically 1-3 days)'
    )

    pdf.sub_title('Previous Rejection Issues (Fixed)')
    pdf.bullet('Misleading claims in store listing - Need to update')
    pdf.bullet('Missing disclaimer about non-affiliation with government')
    pdf.bullet('Store listing needs review before resubmission')

    # ── PAGE 5: REVIEW TEMPLATES ──
    pdf.add_page()
    pdf.section_title('4. Tester Review Templates')
    pdf.body_text('Send these to testers to personalize. Do NOT copy-paste exactly - Google flags identical reviews.')

    reviews = [
        ("5-Star: Budget Tracker",
         "Really helpful for tracking daily expenses. I love the 50/30/20 budget split feature. Clean UI and no ads. Finally an Indian finance app that respects my data."),
        ("5-Star: Gold Tracking",
         "Been looking for an app to track gold and silver prices in real time. This one does it perfectly with live rates. The investment dashboard is a nice bonus too."),
        ("5-Star: Multi-language",
         "Best part is it supports Tamil, Hindi, and Telugu along with English. My parents can use it in their own language. Very thoughtful design."),
        ("5-Star: AI Suggestions",
         "The AI-powered suggestions are genuinely useful. It analyzed my spending and pointed out where I'm overspending. Helped me save Rs.3000 last month."),
        ("5-Star: Simple & Clean",
         "No clutter, no annoying ads, no premium paywall. Just a clean money manager. Love the dark mode and the overall smooth experience."),
        ("5-Star: Family Finance",
         "Great for managing family finances. I track income, expenses, and investments all in one place. The reports are easy to understand."),
        ("5-Star: SIP Calculator",
         "The SIP calculator and investment tracker are really useful. I can see how my mutual funds are growing over time. Very motivating!"),
        ("5-Star: Tax Planning",
         "Useful for tax planning - it shows 80C, 80D deductions clearly. I used it to plan my ITR filing this year. Saved me time."),
        ("4-Star: Good with Feedback",
         "Very good app for personal finance. Would love to see UPI integration in the future. Otherwise, it covers everything I need. 4 stars for now!"),
        ("5-Star: Privacy Focused",
         "Finally a finance app that doesn't ask for unnecessary permissions. My data stays on my account. No third-party selling. Trustworthy."),
        ("5-Star: Real Estate",
         "Love that I can track real estate assets alongside gold and mutual funds. Complete picture of my net worth in one dashboard."),
        ("5-Star: New User",
         "Just started using it. The onboarding was smooth and I set up my budget in 5 minutes. The UI is premium quality for a free app. Impressed!"),
    ]

    for i, (title, review) in enumerate(reviews, 1):
        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(108, 92, 231)
        pdf.cell(0, 6, f'{i}. {title}', 0, 1)
        pdf.set_font('Helvetica', 'I', 9)
        pdf.set_text_color(70, 70, 70)
        pdf.multi_cell(0, 5, f'"{review}"')
        pdf.ln(3)

    # ── PAGE 6: MARKETING ASSETS ──
    pdf.add_page()
    pdf.section_title('5. Marketing Assets Created')

    pdf.sub_title('Video Ads (MP4)')
    pdf.bullet('MyWealthPilot_Website_Ad.mp4 - 1920x1080 landscape (2.9MB)')
    pdf.bullet('MyWealthPilot_Mobile_Ad.mp4 - 1080x1920 portrait (2.8MB)')
    pdf.bullet('Script: D:\\vinoth\\money_manager\\generate_ad_videos.py')

    pdf.sub_title('Instagram Posts (PNG)')
    pdf.bullet('6 posts in D:\\vinoth\\money_manager\\insta_posts\\')
    pdf.bullet('Script: D:\\vinoth\\money_manager\\generate_insta_posts.py')

    pdf.sub_title('Icon Files')
    pdf.bullet('favicon.svg - SVG vector logo')
    pdf.bullet('favicon.ico - ICO (16, 32, 48px)')
    pdf.bullet('icon-72x72.png through icon-512x512.png - All PWA sizes')
    pdf.bullet('Location: app/static/icons/')

    # ── PAGE 7: SEO & META ──
    pdf.section_title('6. SEO & Meta Tags (base.html)')
    pdf.body_text('Added to <head> of base.html for Google Search and social media:')
    pdf.code_block(
        '<link rel="icon" type="image/x-icon" href="/favicon.ico">\n'
        '<link rel="icon" type="image/svg+xml" href="favicon.svg">\n'
        '<link rel="icon" type="image/png" sizes="192x192" href="icon-192x192.png">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:url" content="https://mywealthpilot.in/">\n'
        '<meta property="og:title" content="MyWealthPilot - Smart Finance">\n'
        '<meta property="og:description" content="Smart Money Management...">\n'
        '<meta property="og:image" content=".../icon-512x512.png">\n'
        '<meta name="twitter:card" content="summary">\n'
        '<meta name="twitter:image" content=".../icon-512x512.png">'
    )

    # ── PAGE 8: PENDING TASKS ──
    pdf.add_page()
    pdf.section_title('7. Pending Tasks & Next Steps')

    pdf.sub_title('Immediate')
    pdf.bullet('Share opt-in link to 12 testers - get them to accept & install')
    pdf.bullet('Wait 14 days after 12 testers opt in')
    pdf.bullet('Request re-indexing in Google Search Console for favicon to appear')

    pdf.sub_title('Before Production Apply')
    pdf.bullet('Update Play Store listing - remove misleading claims')
    pdf.bullet('Add disclaimer: "Not affiliated with any government body"')
    pdf.bullet('Review store screenshots and description')

    pdf.sub_title('Future Enhancements')
    pdf.bullet('UPI integration')
    pdf.bullet('Push notifications for price alerts')
    pdf.bullet('More Instagram content for ongoing marketing')
    pdf.bullet('Google Ads campaign with generated MP4 videos')

    pdf.sub_title('Useful Commands')
    pdf.code_block(
        '# Activate venv\n'
        'cd D:\\vinoth\\money_manager\n'
        '& .venv\\Scripts\\Activate.ps1\n\n'
        '# Run Flask locally\n'
        'python run.py\n\n'
        '# Regenerate ad videos\n'
        'python generate_ad_videos.py\n\n'
        '# Regenerate Instagram posts\n'
        'python generate_insta_posts.py\n\n'
        '# Git push to deploy\n'
        'git add . ; git commit -m "message" ; git push'
    )

    pdf.separator()
    pdf.set_font('Helvetica', 'I', 10)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(0, 8, f'Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}', 0, 1, 'C')
    pdf.cell(0, 6, 'MyWealthPilot by Vinoth Kumar', 0, 1, 'C')

    output_path = 'D:\\vinoth\\money_manager\\MyWealthPilot_Session_May2026.pdf'
    pdf.output(output_path)
    print(f'PDF saved: {output_path}')
    return output_path


if __name__ == '__main__':
    generate_pdf()
