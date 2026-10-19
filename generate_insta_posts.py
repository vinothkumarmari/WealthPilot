"""
MyWealthPilot Instagram Post Generator
Creates trending, topical Instagram posts (1080x1080) related to
current financial situations that promote the app.
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "app", "static", "icons", "icon-512x512.png")
OUT_DIR = os.path.join(BASE_DIR, "insta_posts")
os.makedirs(OUT_DIR, exist_ok=True)

# ─── Colours ───
BG_DARK = (10, 10, 26)
PURPLE = (108, 92, 231)
PURPLE_LIGHT = (162, 155, 254)
TEAL = (0, 206, 201)
PINK = (253, 121, 168)
GOLD = (253, 203, 110)
WHITE = (255, 255, 255)
WHITE_DIM = (200, 200, 215)
WHITE_MUTED = (140, 140, 165)
GREEN = (0, 184, 148)
RED = (214, 48, 49)
ORANGE = (225, 112, 85)
CARD_BG = (22, 22, 45)
CARD_BORDER = (50, 50, 80)

W = H = 1080


def get_font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for f in candidates:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def draw_rounded_rect(draw, xy, radius, fill, outline=None, ow=1):
    x0, y0, x1, y1 = [int(v) for v in xy]
    if x1 <= x0 + 2 or y1 <= y0 + 2:
        return
    r = min(radius, (x1 - x0) // 2, (y1 - y0) // 2)
    if r < 1:
        draw.rectangle([x0, y0, x1, y1], fill=fill)
        return
    draw.pieslice([x0, y0, x0 + 2*r, y0 + 2*r], 180, 270, fill=fill)
    draw.pieslice([x1 - 2*r, y0, x1, y0 + 2*r], 270, 360, fill=fill)
    draw.pieslice([x0, y1 - 2*r, x0 + 2*r, y1], 90, 180, fill=fill)
    draw.pieslice([x1 - 2*r, y1 - 2*r, x1, y1], 0, 90, fill=fill)
    draw.rectangle([x0 + r, y0, x1 - r, y1], fill=fill)
    draw.rectangle([x0, y0 + r, x1, y1 - r], fill=fill)
    if outline:
        draw.arc([x0, y0, x0+2*r, y0+2*r], 180, 270, fill=outline, width=ow)
        draw.arc([x1-2*r, y0, x1, y0+2*r], 270, 360, fill=outline, width=ow)
        draw.arc([x0, y1-2*r, x0+2*r, y1], 90, 180, fill=outline, width=ow)
        draw.arc([x1-2*r, y1-2*r, x1, y1], 0, 90, fill=outline, width=ow)
        draw.line([x0+r, y0, x1-r, y0], fill=outline, width=ow)
        draw.line([x0+r, y1, x1-r, y1], fill=outline, width=ow)
        draw.line([x0, y0+r, x0, y1-r], fill=outline, width=ow)
        draw.line([x1, y0+r, x1, y1-r], fill=outline, width=ow)


def draw_gradient_bg(img, c1=(10, 10, 26), c2=(26, 15, 40)):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    for y in range(h):
        t = y / h
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))


def add_orb(img, cx_pct, cy_pct, r_pct, color, alpha=22):
    w, h = img.size
    orb = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    cx, cy, r = int(w * cx_pct), int(h * cy_pct), int(min(w, h) * r_pct)
    od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*color[:3], alpha))
    orb = orb.filter(ImageFilter.GaussianBlur(radius=r // 2))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, orb).convert("RGB"))


def load_logo(size):
    if os.path.exists(LOGO_PATH):
        logo = Image.open(LOGO_PATH).convert("RGBA")
        return logo.resize((size, size), Image.LANCZOS)
    logo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    draw_rounded_rect(d, [0, 0, size, size], size // 5, PURPLE)
    f = get_font(size // 2, bold=True)
    d.text((size // 4, size // 4), "M", fill=WHITE, font=f)
    return logo


def tw(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0]


def tcx(draw, text, font, canvas_w):
    return (canvas_w - tw(draw, text, font)) // 2


def draw_check(draw, cx, cy, size, color=TEAL):
    s = size // 2
    w = max(2, size // 4)
    draw.line([cx - s, cy, cx - s // 3, cy + s], fill=color, width=w)
    draw.line([cx - s // 3, cy + s, cx + s, cy - s], fill=color, width=w)


def draw_star(draw, cx, cy, size, color=GOLD):
    s = size // 2
    inner = s // 2
    points = []
    for i in range(5):
        a = math.radians(i * 72 - 90)
        points.append((cx + int(s * math.cos(a)), cy + int(s * math.sin(a))))
        a2 = math.radians(i * 72 - 90 + 36)
        points.append((cx + int(inner * math.cos(a2)), cy + int(inner * math.sin(a2))))
    draw.polygon(points, fill=color)


def add_footer(img, draw):
    """Common footer: logo + app name + domain + handle"""
    logo = load_logo(52)
    img.paste(logo, (70, H - 100), logo)
    f_name = get_font(22, bold=True)
    f_dom = get_font(16)
    draw.text((132, H - 98), "My", fill=WHITE, font=f_name)
    mw = tw(draw, "My", f_name)
    draw.text((132 + mw, H - 98), "WealthPilot", fill=PURPLE_LIGHT, font=f_name)
    draw.text((132, H - 72), "mywealthpilot.in", fill=TEAL, font=f_dom)
    # Handle
    f_handle = get_font(18, bold=True)
    handle = "@mywealthpilot"
    hw = tw(draw, handle, f_handle)
    draw.text((W - 80 - hw, H - 88), handle, fill=WHITE_MUTED, font=f_handle)
    # Top line
    draw.line([60, H - 115, W - 60, H - 115], fill=CARD_BORDER, width=1)


def add_swipe_cta(draw, text="Swipe to learn more"):
    f = get_font(14)
    tx = tcx(draw, text, f, W)
    draw.text((tx, H - 38), text, fill=WHITE_MUTED, font=f)


# ══════════════════════════════════════════════════
# POST 1: Gold Price Alert
# ══════════════════════════════════════════════════
def post_gold_price():
    img = Image.new("RGB", (W, H), BG_DARK)
    draw_gradient_bg(img, (10, 10, 26), (30, 20, 10))
    add_orb(img, 0.8, 0.2, 0.35, GOLD, 28)
    add_orb(img, 0.2, 0.7, 0.3, PURPLE, 18)
    draw = ImageDraw.Draw(img)

    # Top badge
    f_badge = get_font(14, bold=True)
    badge = "LIVE GOLD TRACKER"
    bw = tw(draw, badge, f_badge) + 28
    bx = (W - bw) // 2
    draw_rounded_rect(draw, [bx, 60, bx + bw, 90], 15, fill=GOLD)
    draw.text((bx + 14, 64), badge, fill=BG_DARK, font=f_badge)

    # Headline
    f_h1 = get_font(52, bold=True)
    f_h2 = get_font(52, bold=True)
    draw.text((tcx(draw, "Gold Hits", f_h1, W), 120), "Gold Hits", fill=WHITE, font=f_h1)
    draw.text((tcx(draw, "All-Time High!", f_h2, W), 182), "All-Time High!", fill=GOLD, font=f_h2)

    # Price card
    draw_rounded_rect(draw, [100, 270, W - 100, 500], 20, fill=CARD_BG, outline=(80, 65, 30), ow=2)

    # Today's price
    f_label = get_font(16)
    f_price = get_font(64, bold=True)
    f_change = get_font(22, bold=True)
    draw.text((140, 290), "24K Gold (per gram)", fill=WHITE_MUTED, font=f_label)
    draw.text((140, 320), "Rs.9,580", fill=GOLD, font=f_price)

    # Change indicator
    draw_rounded_rect(draw, [140, 400, 310, 435], 18, fill=(0, 50, 40))
    # Arrow up
    draw.polygon([(160, 425), (170, 405), (180, 425)], fill=GREEN)
    draw.text((188, 405), "+Rs.240 today", fill=GREEN, font=get_font(18, bold=True))

    # 22K row
    draw.line([140, 455, W - 140, 455], fill=CARD_BORDER, width=1)
    draw.text((140, 465), "22K Gold", fill=WHITE_MUTED, font=f_label)
    f_22k = get_font(24, bold=True)
    draw.text((W - 140 - tw(draw, "Rs.8,782/g", f_22k), 462), "Rs.8,782/g", fill=WHITE, font=f_22k)

    # Feature callout
    f_feat = get_font(20)
    f_feat_b = get_font(20, bold=True)
    cy = 540
    features = [
        ("Live gold prices updated every hour", GOLD),
        ("Track your gold investment portfolio", TEAL),
        ("Get price alerts on your phone", PURPLE_LIGHT),
    ]
    for txt, color in features:
        draw_rounded_rect(draw, [100, cy, W - 100, cy + 52], 12, fill=CARD_BG, outline=CARD_BORDER, ow=1)
        draw.ellipse([120, cy + 18, 134, cy + 32], fill=color)
        draw.text((148, cy + 14), txt, fill=WHITE_DIM, font=f_feat)
        cy += 64

    # CTA
    f_cta = get_font(22, bold=True)
    cta = "Track Gold Free on MyWealthPilot"
    cw = tw(draw, cta, f_cta) + 48
    cx = (W - cw) // 2
    draw_rounded_rect(draw, [cx, 760, cx + cw, 810], 25, fill=PURPLE)
    draw.text((cx + 24, 768), cta, fill=WHITE, font=f_cta)

    # Star decorations
    for sx, sy in [(180, 140), (850, 160), (900, 400), (120, 750)]:
        draw_star(draw, sx, sy, 16, GOLD)

    add_footer(img, draw)
    img.save(os.path.join(OUT_DIR, "01_gold_price_alert.png"), quality=95)
    print("  01_gold_price_alert.png")


# ══════════════════════════════════════════════════
# POST 2: Tax Season / ITR Filing
# ══════════════════════════════════════════════════
def post_tax_season():
    img = Image.new("RGB", (W, H), BG_DARK)
    draw_gradient_bg(img, (10, 10, 26), (26, 10, 20))
    add_orb(img, 0.3, 0.3, 0.35, ORANGE, 20)
    add_orb(img, 0.7, 0.8, 0.3, TEAL, 18)
    draw = ImageDraw.Draw(img)

    # Badge
    f_badge = get_font(14, bold=True)
    badge = "TAX SEASON 2026"
    bw = tw(draw, badge, f_badge) + 28
    bx = (W - bw) // 2
    draw_rounded_rect(draw, [bx, 55, bx + bw, 85], 15, fill=ORANGE)
    draw.text((bx + 14, 59), badge, fill=WHITE, font=f_badge)

    # Headline
    f_h = get_font(46, bold=True)
    draw.text((tcx(draw, "ITR Filing Deadline", f_h, W), 115), "ITR Filing Deadline", fill=WHITE, font=f_h)
    f_date = get_font(56, bold=True)
    draw.text((tcx(draw, "July 31, 2026", f_date, W), 172), "July 31, 2026", fill=ORANGE, font=f_date)

    # Countdown card
    draw_rounded_rect(draw, [120, 260, W - 120, 370], 18, fill=CARD_BG, outline=(80, 50, 40), ow=2)
    f_count_label = get_font(14)
    f_count_num = get_font(44, bold=True)
    f_count_unit = get_font(14, bold=True)

    days_left = 62  # approx from May 30 to July 31
    boxes = [("Days", str(days_left)), ("Hours", "14"), ("Min", "32")]
    bx_start = 180
    for i, (unit, val) in enumerate(boxes):
        bx = bx_start + i * 250
        draw_rounded_rect(draw, [bx, 278, bx + 180, 352], 12, fill=(30, 20, 18))
        draw.text((bx + (180 - tw(draw, val, f_count_num)) // 2, 282), val, fill=ORANGE, font=f_count_num)
        draw.text((bx + (180 - tw(draw, unit, f_count_unit)) // 2, 334), unit, fill=WHITE_MUTED, font=f_count_unit)

    # Deductions section
    f_section = get_font(24, bold=True)
    draw.text((100, 395), "Save Tax with Smart Planning", fill=WHITE, font=f_section)

    deductions = [
        ("Section 80C", "Up to Rs.1,50,000", "PPF, ELSS, LIC, FD", PURPLE_LIGHT),
        ("Section 80D", "Up to Rs.75,000", "Health Insurance Premium", TEAL),
        ("Section 24(b)", "Up to Rs.2,00,000", "Home Loan Interest", GOLD),
    ]
    f_sec_name = get_font(20, bold=True)
    f_sec_amt = get_font(16, bold=True)
    f_sec_desc = get_font(14)
    cy = 435
    for name, amt, desc, color in deductions:
        draw_rounded_rect(draw, [100, cy, W - 100, cy + 75], 12, fill=CARD_BG, outline=CARD_BORDER, ow=1)
        # Color bar
        draw.rectangle([100, cy + 12, 106, cy + 63], fill=color)
        draw.text((124, cy + 10), name, fill=WHITE, font=f_sec_name)
        draw.text((124, cy + 36), desc, fill=WHITE_MUTED, font=f_sec_desc)
        # Amount
        aw = tw(draw, amt, f_sec_amt)
        draw_rounded_rect(draw, [W - 120 - aw - 20, cy + 22, W - 120, cy + 52], 14, fill=(40, 30, 25))
        draw.text((W - 120 - aw - 10, cy + 26), amt, fill=color, font=f_sec_amt)
        cy += 88

    # CTA
    f_cta = get_font(20, bold=True)
    cta = "Plan Your Taxes Free on MyWealthPilot"
    cw = tw(draw, cta, f_cta) + 48
    cx = (W - cw) // 2
    draw_rounded_rect(draw, [cx, 730, cx + cw, 776], 23, fill=PURPLE)
    draw.text((cx + 24, 737), cta, fill=WHITE, font=f_cta)

    # Disclaimer
    f_disc = get_font(11)
    disc = "Source: incometax.gov.in | Not tax advice"
    draw.text((tcx(draw, disc, f_disc, W), 785), disc, fill=WHITE_MUTED, font=f_disc)

    add_footer(img, draw)
    img.save(os.path.join(OUT_DIR, "02_tax_season_itr.png"), quality=95)
    print("  02_tax_season_itr.png")


# ══════════════════════════════════════════════════
# POST 3: 50/30/20 Budget Rule
# ══════════════════════════════════════════════════
def post_budget_rule():
    img = Image.new("RGB", (W, H), BG_DARK)
    draw_gradient_bg(img, (10, 10, 26), (10, 26, 30))
    add_orb(img, 0.5, 0.4, 0.4, TEAL, 18)
    add_orb(img, 0.2, 0.8, 0.3, PURPLE, 15)
    draw = ImageDraw.Draw(img)

    # Badge
    f_badge = get_font(14, bold=True)
    badge = "MONEY TIP"
    bw = tw(draw, badge, f_badge) + 28
    bx = (W - bw) // 2
    draw_rounded_rect(draw, [bx, 55, bx + bw, 85], 15, fill=TEAL)
    draw.text((bx + 14, 59), badge, fill=BG_DARK, font=f_badge)

    # Headline
    f_h = get_font(44, bold=True)
    draw.text((tcx(draw, "The 50/30/20 Rule", f_h, W), 110), "The 50/30/20 Rule", fill=WHITE, font=f_h)
    f_sub = get_font(22)
    draw.text((tcx(draw, "Budget Like a Pro", f_sub, W), 165), "Budget Like a Pro", fill=TEAL, font=f_sub)

    # Salary input visual
    draw_rounded_rect(draw, [140, 220, W - 140, 280], 16, fill=CARD_BG, outline=CARD_BORDER, ow=2)
    f_sal_label = get_font(16)
    f_sal = get_font(28, bold=True)
    draw.text((170, 230), "Monthly Salary", fill=WHITE_MUTED, font=f_sal_label)
    sal_text = "Rs.50,000"
    draw.text((W - 170 - tw(draw, sal_text, f_sal), 236), sal_text, fill=WHITE, font=f_sal)

    # Three segments
    segments = [
        ("50%", "Needs", "Rs.25,000", ["Rent / EMI", "Groceries", "Bills & Utilities", "Transport"], TEAL, (15, 40, 38)),
        ("30%", "Wants", "Rs.15,000", ["Shopping", "Eating Out", "Entertainment", "Subscriptions"], PURPLE_LIGHT, (25, 20, 42)),
        ("20%", "Savings", "Rs.10,000", ["SIP / Mutual Funds", "Emergency Fund", "PPF / FD", "Gold"], GOLD, (35, 28, 12)),
    ]

    f_pct = get_font(42, bold=True)
    f_cat = get_font(22, bold=True)
    f_amt = get_font(18, bold=True)
    f_item = get_font(14)

    sx = 70
    seg_w = (W - 140 - 24) // 3
    for i, (pct, cat, amt, items, color, bg_tint) in enumerate(segments):
        cx = sx + i * (seg_w + 12)
        draw_rounded_rect(draw, [cx, 310, cx + seg_w, 700], 16, fill=bg_tint, outline=color, ow=2)

        # Percentage
        draw.text((cx + (seg_w - tw(draw, pct, f_pct)) // 2, 325), pct, fill=color, font=f_pct)
        # Category
        draw.text((cx + (seg_w - tw(draw, cat, f_cat)) // 2, 378), cat, fill=WHITE, font=f_cat)
        # Amount
        draw_rounded_rect(draw, [cx + 16, 412, cx + seg_w - 16, 448], 12, fill=(0, 0, 0, 50))
        draw.text((cx + (seg_w - tw(draw, amt, f_amt)) // 2, 418), amt, fill=color, font=f_amt)

        # Items
        iy = 470
        for item in items:
            draw_check(draw, cx + 28, iy + 7, 12, color)
            draw.text((cx + 42, iy), item, fill=WHITE_DIM, font=f_item)
            iy += 28

    # Separator line
    draw.line([100, 720, W - 100, 720], fill=CARD_BORDER, width=1)

    # CTA
    f_cta = get_font(18, bold=True)
    cta = "Auto-budget with MyWealthPilot -- FREE"
    draw.text((tcx(draw, cta, f_cta, W), 735), cta, fill=TEAL, font=f_cta)

    # Save icon text
    f_save = get_font(16, bold=True)
    draw.text((tcx(draw, "Save this post!", f_save, W), 770), "Save this post!", fill=WHITE_MUTED, font=f_save)

    add_footer(img, draw)
    img.save(os.path.join(OUT_DIR, "03_budget_50_30_20.png"), quality=95)
    print("  03_budget_50_30_20.png")


# ══════════════════════════════════════════════════
# POST 4: SIP vs Lump Sum
# ══════════════════════════════════════════════════
def post_sip_vs_lumpsum():
    img = Image.new("RGB", (W, H), BG_DARK)
    draw_gradient_bg(img, (10, 10, 26), (15, 26, 20))
    add_orb(img, 0.7, 0.3, 0.35, GREEN, 20)
    add_orb(img, 0.3, 0.7, 0.3, PURPLE, 18)
    draw = ImageDraw.Draw(img)

    # Badge
    f_badge = get_font(14, bold=True)
    badge = "INVESTMENT INSIGHT"
    bw = tw(draw, badge, f_badge) + 28
    bx = (W - bw) // 2
    draw_rounded_rect(draw, [bx, 55, bx + bw, 85], 15, fill=GREEN)
    draw.text((bx + 14, 59), badge, fill=BG_DARK, font=f_badge)

    # Headline
    f_h = get_font(46, bold=True)
    draw.text((tcx(draw, "Rs.5,000/month SIP", f_h, W), 110), "Rs.5,000/month SIP", fill=WHITE, font=f_h)
    f_sub = get_font(36, bold=True)
    draw.text((tcx(draw, "Can Make You a Crorepati!", f_sub, W), 168), "Can Make You a Crorepati!", fill=GREEN, font=f_sub)

    # Growth visualization - bar chart
    bars = [
        ("5 yr", "Rs.4.4L", 0.09, GREEN),
        ("10 yr", "Rs.11.6L", 0.23, (0, 200, 168)),
        ("15 yr", "Rs.25.2L", 0.50, TEAL),
        ("20 yr", "Rs.49.4L", 0.75, PURPLE_LIGHT),
        ("25 yr", "Rs.1.0 Cr", 1.0, PURPLE),
    ]

    f_bar_label = get_font(16, bold=True)
    f_bar_val = get_font(16, bold=True)
    bar_area_top = 240
    bar_area_bottom = 580
    bar_area_h = bar_area_bottom - bar_area_top
    bar_w = 120
    gap = 30
    start_x = (W - (len(bars) * bar_w + (len(bars) - 1) * gap)) // 2

    # Background grid lines
    for i in range(5):
        gy = bar_area_top + i * bar_area_h // 4
        draw.line([start_x - 20, gy, start_x + len(bars) * (bar_w + gap), gy], fill=(30, 30, 55), width=1)

    for i, (label, val, pct, color) in enumerate(bars):
        bx = start_x + i * (bar_w + gap)
        bar_h = max(30, int(bar_area_h * pct * 0.85))
        by = bar_area_bottom - bar_h

        draw_rounded_rect(draw, [bx, by, bx + bar_w, bar_area_bottom], 10, fill=color)

        # Value on top
        draw.text((bx + (bar_w - tw(draw, val, f_bar_val)) // 2, by - 24), val, fill=color, font=f_bar_val)
        # Label below
        draw.text((bx + (bar_w - tw(draw, label, f_bar_label)) // 2, bar_area_bottom + 8), label, fill=WHITE_DIM, font=f_bar_label)

    # Assumption note
    f_note = get_font(13)
    note = "Assuming 12% annual returns (historical Nifty 50 average)"
    draw.text((tcx(draw, note, f_note, W), 615), note, fill=WHITE_MUTED, font=f_note)

    # Key takeaway card
    draw_rounded_rect(draw, [100, 650, W - 100, 750], 16, fill=CARD_BG, outline=(0, 100, 80), ow=2)
    f_key = get_font(18, bold=True)
    f_key_desc = get_font(16)
    draw.text((130, 665), "Start Early = Earn More", fill=GREEN, font=f_key)
    draw.text((130, 695), "Even Rs.5,000/month can build serious wealth", fill=WHITE_DIM, font=f_key_desc)
    draw.text((130, 718), "with the power of compounding!", fill=WHITE_DIM, font=f_key_desc)

    # CTA
    f_cta = get_font(18, bold=True)
    cta = "Calculate your SIP returns on MyWealthPilot"
    draw.text((tcx(draw, cta, f_cta, W), 770), cta, fill=TEAL, font=f_cta)

    add_footer(img, draw)
    img.save(os.path.join(OUT_DIR, "04_sip_crorepati.png"), quality=95)
    print("  04_sip_crorepati.png")


# ══════════════════════════════════════════════════
# POST 5: App Feature Showcase - Carousel Cover
# ══════════════════════════════════════════════════
def post_app_showcase():
    img = Image.new("RGB", (W, H), BG_DARK)
    draw_gradient_bg(img, (10, 10, 26), (26, 10, 35))
    add_orb(img, 0.5, 0.3, 0.4, PURPLE, 25)
    add_orb(img, 0.3, 0.8, 0.3, TEAL, 15)
    add_orb(img, 0.8, 0.7, 0.25, PINK, 12)
    draw = ImageDraw.Draw(img)

    # Logo large
    logo = load_logo(120)
    img.paste(logo, ((W - 120) // 2, 55), logo)

    # App name
    f_name = get_font(40, bold=True)
    my_w = tw(draw, "My", f_name)
    full_w = tw(draw, "MyWealthPilot", f_name)
    nx = (W - full_w) // 2
    draw.text((nx, 190), "My", fill=WHITE, font=f_name)
    draw.text((nx + my_w, 190), "WealthPilot", fill=PURPLE_LIGHT, font=f_name)

    # Tagline
    f_tag = get_font(20)
    tag = "Your Complete Financial Command Center"
    draw.text((tcx(draw, tag, f_tag, W), 240), tag, fill=WHITE_MUTED, font=f_tag)

    # Feature grid - 2x4
    features = [
        ("Income & Expense", "Track every rupee", TEAL),
        ("Gold & Silver", "Live prices hourly", GOLD),
        ("SIP Calculator", "Plan investments", GREEN),
        ("Tax Planner", "Save under 80C/80D", ORANGE),
        ("Budget Planner", "50/30/20 auto split", PINK),
        ("AI Suggestions", "Smart money tips", PURPLE_LIGHT),
        ("Family Finance", "Multi-member tracking", (116, 185, 255)),
        ("WealthCard Score", "Financial health 0-900", (85, 239, 196)),
    ]

    f_feat_name = get_font(17, bold=True)
    f_feat_desc = get_font(13)
    cols = 2
    pad = 70
    gap_x = 16
    gap_y = 12
    card_w = (W - 2 * pad - gap_x) // 2
    card_h = 72
    start_y = 290

    for i, (name, desc, color) in enumerate(features):
        col = i % cols
        row = i // cols
        cx = pad + col * (card_w + gap_x)
        cy = start_y + row * (card_h + gap_y)

        draw_rounded_rect(draw, [cx, cy, cx + card_w, cy + card_h], 12, fill=CARD_BG, outline=CARD_BORDER, ow=1)
        # Color dot
        draw.ellipse([cx + 16, cy + card_h // 2 - 6, cx + 28, cy + card_h // 2 + 6], fill=color)
        # Text
        draw.text((cx + 38, cy + 14), name, fill=WHITE, font=f_feat_name)
        draw.text((cx + 38, cy + 38), desc, fill=WHITE_MUTED, font=f_feat_desc)

    # Stats row
    stats_y = start_y + 4 * (card_h + gap_y) + 20
    stats = [("40+", "Features"), ("4", "Languages"), ("FREE", "Forever"), ("0", "Ads")]
    f_stat_num = get_font(36, bold=True)
    f_stat_label = get_font(14)
    stat_w = (W - 140) // 4
    for i, (num, label) in enumerate(stats):
        sx = 70 + i * stat_w
        draw.text((sx + (stat_w - tw(draw, num, f_stat_num)) // 2, stats_y), num, fill=PURPLE_LIGHT, font=f_stat_num)
        draw.text((sx + (stat_w - tw(draw, label, f_stat_label)) // 2, stats_y + 42), label, fill=WHITE_MUTED, font=f_stat_label)

    # CTA buttons
    btn_y = stats_y + 85
    f_btn = get_font(20, bold=True)
    b1 = "Download Free"
    bw1 = tw(draw, b1, f_btn) + 48
    b2 = "mywealthpilot.in"
    bw2 = tw(draw, b2, f_btn) + 48
    total_btn = bw1 + bw2 + 20
    bx1 = (W - total_btn) // 2
    draw_rounded_rect(draw, [bx1, btn_y, bx1 + bw1, btn_y + 48], 24, fill=PURPLE)
    draw.text((bx1 + 24, btn_y + 11), b1, fill=WHITE, font=f_btn)
    bx2 = bx1 + bw1 + 20
    draw_rounded_rect(draw, [bx2, btn_y, bx2 + bw2, btn_y + 48], 24, fill=CARD_BG, outline=TEAL, ow=2)
    draw.text((bx2 + 24, btn_y + 11), b2, fill=TEAL, font=f_btn)

    # Available in
    f_lang = get_font(14, bold=True)
    langs = "Available in English | Tamil | Hindi | Telugu"
    draw.text((tcx(draw, langs, f_lang, W), btn_y + 62), langs, fill=WHITE_MUTED, font=f_lang)

    add_footer(img, draw)
    img.save(os.path.join(OUT_DIR, "05_app_showcase.png"), quality=95)
    print("  05_app_showcase.png")


# ══════════════════════════════════════════════════
# POST 6: Cost of Living Rising
# ══════════════════════════════════════════════════
def post_inflation():
    img = Image.new("RGB", (W, H), BG_DARK)
    draw_gradient_bg(img, (10, 10, 26), (30, 12, 12))
    add_orb(img, 0.7, 0.25, 0.35, RED, 20)
    add_orb(img, 0.3, 0.75, 0.3, TEAL, 15)
    draw = ImageDraw.Draw(img)

    # Badge
    f_badge = get_font(14, bold=True)
    badge = "REALITY CHECK"
    bw = tw(draw, badge, f_badge) + 28
    bx = (W - bw) // 2
    draw_rounded_rect(draw, [bx, 55, bx + bw, 85], 15, fill=RED)
    draw.text((bx + 14, 59), badge, fill=WHITE, font=f_badge)

    # Headline
    f_h = get_font(44, bold=True)
    draw.text((tcx(draw, "Your Rs.100 in 2020", f_h, W), 110), "Your Rs.100 in 2020", fill=WHITE, font=f_h)
    f_h2 = get_font(44, bold=True)
    draw.text((tcx(draw, "is Worth Rs.72 Today", f_h2, W), 165), "is Worth Rs.72 Today", fill=RED, font=f_h2)

    # Inflation items
    items = [
        ("Milk (1L)", "Rs.52", "Rs.68", "+31%", RED),
        ("Petrol (1L)", "Rs.84", "Rs.108", "+29%", ORANGE),
        ("Rice (1kg)", "Rs.40", "Rs.56", "+40%", PINK),
        ("School Fees", "Rs.45K", "Rs.65K", "+44%", RED),
        ("Movie Ticket", "Rs.200", "Rs.300", "+50%", ORANGE),
    ]

    f_item_name = get_font(20, bold=True)
    f_price = get_font(18)
    f_pct = get_font(16, bold=True)
    f_col_header = get_font(14, bold=True)

    # Column headers
    cy = 235
    draw.text((120, cy), "Item", fill=WHITE_MUTED, font=f_col_header)
    draw.text((420, cy), "2020", fill=WHITE_MUTED, font=f_col_header)
    draw.text((580, cy), "2026", fill=WHITE_MUTED, font=f_col_header)
    draw.text((740, cy), "Rise", fill=WHITE_MUTED, font=f_col_header)
    draw.line([100, cy + 22, W - 100, cy + 22], fill=CARD_BORDER, width=1)

    cy = 268
    for name, old, new, pct, color in items:
        draw_rounded_rect(draw, [100, cy, W - 100, cy + 60], 10, fill=CARD_BG, outline=CARD_BORDER, ow=1)
        draw.text((130, cy + 17), name, fill=WHITE, font=f_item_name)
        draw.text((420, cy + 19), old, fill=WHITE_MUTED, font=f_price)
        draw.text((580, cy + 19), new, fill=WHITE, font=f_price)
        # Pct badge
        pw = tw(draw, pct, f_pct) + 16
        draw_rounded_rect(draw, [730, cy + 16, 730 + pw, cy + 44], 12, fill=(60, 20, 20))
        # Up arrow
        draw.polygon([(738, cy + 38), (744, cy + 24), (750, cy + 38)], fill=color)
        draw.text((754, cy + 20), pct, fill=color, font=f_pct)
        cy += 72

    # Solution card
    draw_rounded_rect(draw, [100, 650, W - 100, 770], 16, fill=(15, 25, 35), outline=TEAL, ow=2)
    f_sol = get_font(22, bold=True)
    f_sol_desc = get_font(16)
    draw.text((130, 665), "Beat Inflation with Smart Planning", fill=TEAL, font=f_sol)
    draw.text((130, 695), "Track expenses, invest wisely, plan budgets", fill=WHITE_DIM, font=f_sol_desc)
    draw.text((130, 718), "all free on MyWealthPilot", fill=WHITE_DIM, font=f_sol_desc)
    # Arrow
    f_arrow = get_font(24, bold=True)
    draw.text((W - 160, 690), "-->", fill=TEAL, font=f_arrow)

    add_footer(img, draw)
    img.save(os.path.join(OUT_DIR, "06_inflation_reality.png"), quality=95)
    print("  06_inflation_reality.png")


# ══════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════
if __name__ == "__main__":
    print("MyWealthPilot Instagram Post Generator")
    print("=" * 45)
    print(f"Output: {OUT_DIR}\n")

    post_gold_price()
    post_tax_season()
    post_budget_rule()
    post_sip_vs_lumpsum()
    post_app_showcase()
    post_inflation()

    print(f"\n6 Instagram posts saved to {OUT_DIR}/")
    print("Ready to upload!")
