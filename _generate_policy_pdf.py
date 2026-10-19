"""Generate Google Play SMS Permission Policy Compliance PDF"""
from fpdf import FPDF
from datetime import date


class PolicyPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(108, 92, 231)
        self.cell(0, 8, 'MyWealthPilot - Google Play Policy Compliance Guide', align='R')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

    def section_title(self, title):
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(26, 26, 46)
        self.set_fill_color(108, 92, 231)
        self.set_draw_color(108, 92, 231)
        self.cell(4, 8, '', fill=True)
        self.cell(0, 8, f'  {title}')
        self.ln(12)

    def sub_title(self, title):
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(50, 50, 80)
        self.cell(0, 7, title)
        self.ln(8)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(60, 60, 60)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text, indent=10):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(60, 60, 60)
        self.set_x(self.l_margin + indent)
        self.multi_cell(self.w - self.l_margin - self.r_margin - indent, 5.5, '- ' + text)

    def check_item(self, text, checked=False):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(60, 60, 60)
        mark = '[X] ' if checked else '[ ] '
        self.set_x(self.l_margin + 8)
        self.multi_cell(self.w - self.l_margin - self.r_margin - 8, 6, mark + text)

    def table_header(self, cols, widths):
        self.set_font('Helvetica', 'B', 9)
        self.set_fill_color(108, 92, 231)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(cols):
            self.cell(widths[i], 7, col, border=1, fill=True, align='C')
        self.ln()

    def table_row(self, cols, widths, fill=False):
        self.set_font('Helvetica', '', 9)
        self.set_text_color(60, 60, 60)
        if fill:
            self.set_fill_color(240, 240, 250)
        else:
            self.set_fill_color(255, 255, 255)
        max_h = 7
        x_start = self.l_margin
        y_start = self.get_y()
        for i, col in enumerate(cols):
            self.set_xy(x_start + sum(widths[:i]), y_start)
            self.cell(widths[i], max_h, col, border=1, fill=fill, align='L')
        self.set_xy(x_start, y_start + max_h)

    def highlight_box(self, text, color='warning'):
        if color == 'warning':
            self.set_fill_color(255, 243, 205)
            self.set_text_color(133, 100, 4)
        elif color == 'danger':
            self.set_fill_color(248, 215, 218)
            self.set_text_color(114, 28, 36)
        elif color == 'info':
            self.set_fill_color(209, 236, 241)
            self.set_text_color(13, 110, 142)
        elif color == 'success':
            self.set_fill_color(212, 237, 218)
            self.set_text_color(21, 87, 36)
        self.set_font('Helvetica', 'B', 10)
        self.cell(0, 8, f'  {text}', fill=True, border=1)
        self.ln(10)
        self.set_text_color(60, 60, 60)


pdf = PolicyPDF()
pdf.alias_nb_pages()
pdf.set_auto_page_break(auto=True, margin=20)

# ─── COVER PAGE ───
pdf.add_page()
pdf.ln(40)
pdf.set_font('Helvetica', 'B', 28)
pdf.set_text_color(108, 92, 231)
pdf.cell(0, 15, 'MyWealthPilot', align='C')
pdf.ln(18)
pdf.set_font('Helvetica', 'B', 18)
pdf.set_text_color(26, 26, 46)
pdf.cell(0, 12, 'Google Play Policy Compliance Guide', align='C')
pdf.ln(14)
pdf.set_font('Helvetica', '', 13)
pdf.set_text_color(100, 100, 100)
pdf.cell(0, 8, 'SMS Permission Declaration & Republishing Checklist', align='C')
pdf.ln(8)
pdf.cell(0, 8, f'Prepared: {date.today().strftime("%B %d, %Y")}', align='C')
pdf.ln(8)
pdf.cell(0, 8, 'App: in.mywealthpilot.twa', align='C')
pdf.ln(30)

pdf.set_draw_color(108, 92, 231)
pdf.line(30, pdf.get_y(), 180, pdf.get_y())
pdf.ln(10)

pdf.set_font('Helvetica', 'I', 10)
pdf.set_text_color(120, 120, 120)
pdf.multi_cell(0, 6, 'This document outlines every step required to pass Google Play\'s policy review '
    'when publishing an Android app that uses READ_SMS and RECEIVE_SMS permissions. '
    'Follow each section carefully before uploading your AAB to Play Console.')

# ─── 1. THE BIG RISK ───
pdf.add_page()
pdf.section_title('1. The Critical Risk: SMS is a Restricted Permission')

pdf.highlight_box('WARNING: READ_SMS & RECEIVE_SMS are "Restricted Permissions" on Google Play', 'danger')

pdf.body_text(
    'Google Play heavily restricts SMS and Call Log permissions. Apps using these permissions '
    'undergo an EXTENDED REVIEW (2-6 weeks) and must submit a Permissions Declaration Form. '
    'Apps that fail to meet policy requirements will be REJECTED or REMOVED from Google Play.'
)

pdf.body_text(
    'Your app (MyWealthPilot) uses these SMS permissions to read bank transaction SMS for '
    'automatic expense tracking. This CAN qualify as a permitted use, but ONLY if you complete '
    'all the steps in this document.'
)

pdf.ln(3)
pdf.sub_title('Permissions in Your App')
w = [60, 60, 70]
pdf.table_header(['Permission', 'Purpose', 'Required For'], w)
pdf.table_row(['RECEIVE_SMS', 'Detect new incoming SMS', 'Real-time bank SMS detection'], w, True)
pdf.table_row(['READ_SMS', 'Read SMS inbox', 'Scan recent bank transactions'], w)
pdf.table_row(['POST_NOTIFICATIONS', 'Show notifications', 'Standard Android 13+ requirement'], w, True)

# ─── 2. PLAY CONSOLE STEPS ───
pdf.add_page()
pdf.section_title('2. Play Console Configuration (Before Upload)')

pdf.body_text('Go to: Play Console > Your App > Policy and programs > App content')
pdf.body_text('Complete ALL of the following sections:')
pdf.ln(2)

w = [50, 70, 70]
pdf.table_header(['Section', 'What to Fill', 'Notes'], w)
pdf.table_row(['Privacy policy', 'URL to privacy policy page', 'Must mention SMS data collection'], w, True)
pdf.table_row(['App access', 'Test login credentials', 'Google reviewers need to test your app'], w)
pdf.table_row(['Data safety', 'SMS data declaration', 'See Section 3 below'], w, True)
pdf.table_row(['Permissions declaration', 'SMS declaration form', 'See Section 4 below'], w)
pdf.table_row(['Ads declaration', 'Declare if app has ads', 'Select No if no ads'], w, True)
pdf.table_row(['Target audience', 'NOT for children', 'Important for finance app'], w)
pdf.table_row(['Content rating', 'Complete questionnaire', 'IARC rating required'], w, True)
pdf.table_row(['Financial features', 'Yes if applicable', 'May trigger additional review'], w)

# ─── 3. DATA SAFETY ───
pdf.add_page()
pdf.section_title('3. Data Safety Form - SMS Declaration')

pdf.body_text('In Play Console > Data Safety, you must accurately declare what data your app collects:')
pdf.ln(2)

w = [40, 30, 30, 45, 45]
pdf.table_header(['Data Type', 'Collected?', 'Shared?', 'Purpose', 'Processing'], w)
pdf.table_row(['SMS messages', 'Yes', 'No', 'App functionality', 'Processed ephemerally'], w, True)
pdf.table_row(['Financial info', 'Yes', 'No', 'App functionality', 'Stored on server'], w)
pdf.table_row(['Personal info', 'Yes', 'No', 'Account management', 'Stored on server'], w, True)
pdf.table_row(['Email address', 'Yes', 'No', 'Account / Login', 'Stored on server'], w)

pdf.ln(4)
pdf.sub_title('Key Declarations to Make:')
pdf.check_item('Data is encrypted in transit (HTTPS)', True)
pdf.check_item('Raw SMS text is NOT permanently stored - only extracted amounts/dates', True)
pdf.check_item('SMS data is NOT shared with any third parties', True)
pdf.check_item('Users can request data deletion (account deletion)', True)
pdf.check_item('Users can disable SMS feature at any time from Profile settings', True)

# ─── 4. PERMISSIONS DECLARATION FORM ───
pdf.add_page()
pdf.section_title('4. Permissions Declaration Form - Exact Answers')

pdf.highlight_box('This form appears during the release process when SMS permissions are detected', 'info')

pdf.ln(2)
pdf.sub_title('Q1: Which restricted permissions does your app use?')
pdf.bullet('RECEIVE_SMS - to detect incoming bank transaction SMS in real-time')
pdf.bullet('READ_SMS - to read recent bank SMS from inbox for expense tracking')

pdf.ln(4)
pdf.sub_title('Q2: What is the core functionality that requires this permission?')
pdf.highlight_box('Copy this text into the form:', 'success')
pdf.body_text(
    '"MyWealthPilot is a personal finance manager. The core SMS feature automatically reads '
    'bank/UPI transaction SMS (debited/credited notifications from SBI, HDFC, ICICI, Axis, '
    'Kotak, and 20+ Indian banks) to auto-track expenses and income. Only financial transaction '
    'SMS are processed - personal messages are filtered out using pattern matching and are never '
    'read or accessed. Raw SMS content is never stored permanently; only the extracted transaction '
    'amount, date, merchant name, and category are saved to the user\'s expense tracker."'
)

pdf.ln(2)
pdf.sub_title('Q3: Why can\'t you use an alternative API?')
pdf.highlight_box('Copy this text into the form:', 'success')
pdf.body_text(
    '"The SMS Retriever API (recommended alternative) only works for app-specific verification '
    'codes sent by your own server. It cannot be used to read bank transaction SMS from third-party '
    'senders (banks). The Consent API requires user interaction for each SMS, which defeats the '
    'purpose of automatic expense tracking. There is no alternative Google API that provides access '
    'to bank transaction SMS for financial tracking purposes. READ_SMS is the minimum permission '
    'required to scan the inbox for recent bank transactions, and RECEIVE_SMS is required to detect '
    'new incoming bank SMS in real-time without user intervention."'
)

# ─── 5. PRIVACY POLICY ───
pdf.add_page()
pdf.section_title('5. Privacy Policy Requirements')

pdf.highlight_box('Your privacy policy page MUST include ALL of the following points', 'warning')

pdf.ln(2)
pdf.body_text('Your privacy policy must be hosted at a public URL (e.g., https://mywealthpilot.in/privacy) '
    'and must explicitly address SMS data handling:')
pdf.ln(2)

pdf.check_item('What SMS data is accessed: Only bank/UPI transaction SMS (debit/credit notifications)')
pdf.check_item('What data is extracted: Transaction amount, date, merchant name, category, account number (last 4 digits)')
pdf.check_item('Raw SMS text is NOT stored permanently on our servers')
pdf.check_item('SMS data is NOT shared with any third parties')
pdf.check_item('SMS data is transmitted securely over HTTPS (encrypted in transit)')
pdf.check_item('User can disable SMS sync at any time from Profile settings')
pdf.check_item('User can delete their account and all associated data')
pdf.check_item('App only processes SMS matching bank/financial patterns - personal messages are never accessed')
pdf.check_item('SMS reading requires explicit user consent (runtime permission prompt)')
pdf.check_item('Contact information for privacy inquiries')

pdf.ln(4)
pdf.sub_title('Sample Privacy Policy Section for SMS:')
pdf.set_font('Helvetica', 'I', 9)
pdf.set_text_color(80, 80, 80)
pdf.set_fill_color(245, 245, 245)
pdf.multi_cell(0, 5, 
    'SMS Data Collection and Use\n\n'
    'MyWealthPilot offers an optional feature to automatically track your expenses by reading '
    'bank transaction SMS messages on your device. This feature requires the READ_SMS and '
    'RECEIVE_SMS Android permissions, which you can grant or revoke at any time.\n\n'
    'When enabled, our app:\n'
    '- Only reads SMS from known bank sender IDs (e.g., SBI, HDFC, ICICI, Axis, Kotak, etc.)\n'
    '- Filters messages using financial keywords (debited, credited, Rs., INR, etc.)\n'
    '- Extracts only: transaction amount, date, merchant name, and category\n'
    '- Never reads, stores, or transmits personal, promotional, or non-financial SMS\n'
    '- Transmits extracted financial data securely over HTTPS to your personal account\n'
    '- Never shares your SMS data with any third party\n\n'
    'You can disable this feature at any time from your Profile page. You can also delete your '
    'account and all associated data by contacting us.', fill=True, border=1)

# ─── 6. STORE LISTING ───
pdf.add_page()
pdf.section_title('6. Store Listing Requirements')

pdf.body_text('Your Play Store listing MUST prominently mention SMS reading as a core feature. '
    'Google reviewers check that the Store Listing matches the Permissions Declaration.')

pdf.ln(2)
pdf.sub_title('App Description - Add This Text:')
pdf.set_font('Helvetica', '', 9)
pdf.set_fill_color(245, 245, 245)
pdf.multi_cell(0, 5.5,
    'AUTOMATIC EXPENSE TRACKING FROM BANK SMS\n'
    'Tired of manually entering every expense? MyWealthPilot can automatically read your bank '
    'SMS messages to track expenses and income. Supports SBI, HDFC, ICICI, Axis, Kotak, PNB, '
    'BOB, and 20+ Indian banks.\n\n'
    'How it works:\n'
    '- Grant SMS permission in the app\n'
    '- Bank transaction SMS are automatically detected\n'
    '- Expenses and income are added to your tracker instantly\n'
    '- Only bank/UPI SMS are processed - personal messages are never read\n'
    '- Disable anytime from your Profile settings\n\n'
    'Your privacy is our priority. Raw SMS is never stored. Only the transaction amount, date, '
    'and category are saved to your account.', fill=True, border=1)

pdf.ln(6)
pdf.sub_title('"What\'s New" Section:')
pdf.set_font('Helvetica', '', 9)
pdf.set_fill_color(245, 245, 245)
pdf.multi_cell(0, 5.5,
    'NEW in v1.2.0:\n'
    '- Auto-read bank SMS to track expenses automatically\n'
    '- Supports 20+ Indian banks (SBI, HDFC, ICICI, Axis, Kotak, etc.)\n'
    '- Real-time detection of new bank SMS\n'
    '- Scan recent SMS inbox for missed transactions\n'
    '- SMS data is never stored or shared - only transaction details are extracted',
    fill=True, border=1)

# ─── 7. VIDEO DEMO ───
pdf.add_page()
pdf.section_title('7. Video Demonstration (REQUIRED)')

pdf.highlight_box('Google REQUIRES a video showing the SMS permission flow. Without it, your app WILL be rejected.', 'danger')

pdf.ln(2)
pdf.body_text('Record a 30-60 second screen recording showing:')
pdf.ln(2)

pdf.set_font('Helvetica', 'B', 10)
pdf.set_text_color(60, 60, 60)
steps = [
    '1. Open the app and navigate to SMS Sync Setup',
    '2. App shows clear explanation of WHY SMS permission is needed',
    '3. User taps "Save & Enable" - Android permission dialog appears',
    '4. User grants RECEIVE_SMS and READ_SMS permissions',
    '5. User taps "Scan SMS Inbox" - bank SMS are detected',
    '6. Navigate to Expenses page - transactions from SMS appear',
    '7. Navigate to Profile - show the toggle to disable SMS sync',
    '8. Toggle OFF - show that the feature is disabled',
]
for step in steps:
    pdf.cell(10)
    pdf.cell(0, 7, step)
    pdf.ln()

pdf.ln(4)
pdf.sub_title('Video Upload:')
pdf.bullet('Upload to YouTube as UNLISTED (not public, not private)')
pdf.bullet('Paste the YouTube URL into the Permissions Declaration Form')
pdf.bullet('Video must show the actual app (not mockups or slides)')
pdf.bullet('Keep it under 60 seconds - reviewers watch many videos')

# ─── 8. REVIEW CREDENTIALS ───
pdf.ln(6)
pdf.section_title('8. App Review Credentials')

pdf.body_text('If your app requires login, you MUST provide Google reviewers with test credentials:')
pdf.ln(2)

w = [50, 140]
pdf.table_header(['Field', 'Value'], w)
pdf.table_row(['Test Email', 'googlereview@mywealthpilot.in (create this account)'], w, True)
pdf.table_row(['Test Password', 'A safe password for review only'], w)
pdf.table_row(['Instructions', 'Login > Profile > Enable SMS Sync > Copy token > Open SMS Setup'], w, True)
pdf.table_row(['Access Type', 'Full access - no subscription required for review'], w)

# ─── 9. TECHNICAL COMPLIANCE ───
pdf.add_page()
pdf.section_title('9. Technical Compliance Checklist')

pdf.body_text('Google checks these technical requirements during review:')
pdf.ln(2)

w = [80, 60, 50]
pdf.table_header(['Requirement', 'Your App Status', 'Result'], w)
pdf.table_row(['Runtime permission prompt', 'requestPermissions() used', 'PASS'], w, True)
pdf.table_row(['Explains WHY before asking', 'Setup screen has explanation', 'PASS'], w)
pdf.table_row(['Works without SMS permission', 'Web app fully functional', 'PASS'], w, True)
pdf.table_row(['Handles permission denial', 'Disables feature gracefully', 'PASS'], w)
pdf.table_row(['Minimum data access', 'Only bank SMS filtered', 'PASS'], w, True)
pdf.table_row(['targetSdkVersion >= 35', 'targetSdkVersion 35', 'PASS'], w)
pdf.table_row(['HTTPS for data transmission', 'All API calls over HTTPS', 'PASS'], w, True)
pdf.table_row(['No SMS shared with 3rd parties', 'Server-side only', 'PASS'], w)
pdf.table_row(['Privacy policy URL set', 'CHECK - must be set', 'VERIFY'], w, True)
pdf.table_row(['Data safety form complete', 'CHECK - must fill', 'VERIFY'], w)

# ─── 10. BUILD & RELEASE ───
pdf.add_page()
pdf.section_title('10. Build & Release Checklist')

pdf.sub_title('Version Bump (in app/build.gradle):')
w = [50, 50, 50, 40]
pdf.table_header(['Field', 'Current Value', 'New Value', 'Note'], w)
pdf.table_row(['versionCode', '7', '8', 'Must increment'], w, True)
pdf.table_row(['versionName', '1.1.2', '1.2.0', 'Semantic version'], w)

pdf.ln(6)
pdf.sub_title('Build Commands:')
pdf.set_font('Courier', '', 9)
pdf.set_fill_color(30, 30, 50)
pdf.set_text_color(200, 200, 200)
pdf.multi_cell(0, 5.5,
    '# Navigate to TWA directory\n'
    'cd D:\\vinoth\\money_manager\\android\\twa\n\n'
    '# Clean and build release AAB\n'
    '.\\gradlew.bat clean bundleRelease\n\n'
    '# Output AAB location:\n'
    '# app\\build\\outputs\\bundle\\release\\app-release.aab',
    fill=True, border=1)

pdf.set_text_color(60, 60, 60)
pdf.ln(6)

pdf.sub_title('Upload to Play Console:')
pdf.set_font('Helvetica', '', 10)
steps = [
    '1. Go to Play Console > Production > Create new release',
    '2. Upload app-release.aab',
    '3. Add release notes (What\'s New text from Section 6)',
    '4. The Permissions Declaration Form will appear - fill it (Section 4)',
    '5. Review and roll out',
    '6. App enters PENDING PUBLICATION status (extended review)',
    '7. Wait 2-6 weeks for Google team review',
]
for step in steps:
    pdf.cell(10)
    pdf.cell(0, 7, step)
    pdf.ln()

# ─── FINAL SUMMARY ───
pdf.add_page()
pdf.section_title('FINAL SUMMARY: Action Items in Order')

pdf.highlight_box('Complete these steps IN ORDER before uploading to Play Console', 'warning')
pdf.ln(2)

items = [
    ('Add/Update Privacy Policy', 'Add SMS sections to https://mywealthpilot.in/privacy'),
    ('Update Store Listing', 'Add SMS auto-tracking text to app description'),
    ('Record Video Demo', '30-60 sec screen recording of SMS permission flow'),
    ('Upload Video', 'Upload to YouTube as Unlisted, copy URL'),
    ('Create Test Account', 'Create googlereview@mywealthpilot.in for Google reviewers'),
    ('Fill Data Safety Form', 'Play Console > App Content > Data Safety'),
    ('Bump Version', 'versionCode 8, versionName 1.2.0 in build.gradle'),
    ('Build Signed AAB', 'gradlew.bat clean bundleRelease'),
    ('Upload AAB', 'Play Console > Production > Create new release'),
    ('Fill Permissions Declaration', 'Form appears during release - use answers from Section 4'),
    ('Submit for Review', 'Expect 2-6 weeks review time'),
    ('Monitor Email', 'Google sends approval/rejection to Account Owner email'),
]

for i, (title, desc) in enumerate(items, 1):
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(108, 92, 231)
    pdf.cell(8, 7, f'{i}.')
    pdf.set_text_color(26, 26, 46)
    pdf.cell(60, 7, title)
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 7, desc)
    pdf.ln(8)

pdf.ln(6)
pdf.set_draw_color(108, 92, 231)
pdf.line(30, pdf.get_y(), 180, pdf.get_y())
pdf.ln(6)

pdf.set_font('Helvetica', 'I', 10)
pdf.set_text_color(120, 120, 120)
pdf.multi_cell(0, 6, 
    'Important: Do NOT override the pending publication with a new release during the review period. '
    'This will restart the review process and cause additional delays. If you need an urgent release, '
    'remove the SMS permissions and submit a version without them.')

# Save
output_path = r'D:\vinoth\money_manager\Google_Play_SMS_Policy_Compliance_Guide.pdf'
pdf.output(output_path)
print(f'PDF saved to: {output_path}')
