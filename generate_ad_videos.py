"""
MyWealthPilot Ad Video Generator v2
Generates professional MP4 ad videos (mobile 9:16 + website 16:9)
with actual logo, smooth animations, and Kannodu Kanbathellam melody.

Fixes: proper RGBA compositing, drawn icons instead of emoji,
full-screen content distribution, visible feature labels.
"""

import numpy as np
import wave
import io
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy import VideoClip, AudioFileClip

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "app", "static", "icons", "icon-512x512.png")

# ─── Colours (RGB only for drawing on RGB canvas) ───
BG_DARK = (10, 10, 26)
PURPLE = (108, 92, 231)
PURPLE_LIGHT = (162, 155, 254)
TEAL = (0, 206, 201)
PINK = (253, 121, 168)
GOLD = (253, 203, 110)
WHITE = (255, 255, 255)
WHITE_DIM = (180, 180, 200)
WHITE_MUTED = (130, 130, 160)
GREEN = (0, 184, 148)
RED_SOFT = (220, 80, 80)
CARD_BG = (22, 22, 45)
CARD_BORDER = (45, 45, 75)
CARD_BG_PINK = (40, 18, 28)
CARD_BORDER_PINK = (80, 40, 55)


# ─── Font helper ───
def get_font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for f in candidates:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


# ─── Draw helpers ───
def draw_rounded_rect(draw, xy, radius, fill, outline=None, outline_width=1):
    x0, y0, x1, y1 = [int(v) for v in xy]
    if x1 <= x0 + 2 or y1 <= y0 + 2:
        return
    r = min(radius, (x1 - x0) // 2, (y1 - y0) // 2)
    if r < 1:
        draw.rectangle([x0, y0, x1, y1], fill=fill)
        return
    draw.pieslice([x0, y0, x0 + 2 * r, y0 + 2 * r], 180, 270, fill=fill)
    draw.pieslice([x1 - 2 * r, y0, x1, y0 + 2 * r], 270, 360, fill=fill)
    draw.pieslice([x0, y1 - 2 * r, x0 + 2 * r, y1], 90, 180, fill=fill)
    draw.pieslice([x1 - 2 * r, y1 - 2 * r, x1, y1], 0, 90, fill=fill)
    draw.rectangle([x0 + r, y0, x1 - r, y1], fill=fill)
    draw.rectangle([x0, y0 + r, x1, y1 - r], fill=fill)
    if outline:
        draw.arc([x0, y0, x0 + 2 * r, y0 + 2 * r], 180, 270, fill=outline, width=outline_width)
        draw.arc([x1 - 2 * r, y0, x1, y0 + 2 * r], 270, 360, fill=outline, width=outline_width)
        draw.arc([x0, y1 - 2 * r, x0 + 2 * r, y1], 90, 180, fill=outline, width=outline_width)
        draw.arc([x1 - 2 * r, y1 - 2 * r, x1, y1], 0, 90, fill=outline, width=outline_width)
        draw.line([x0 + r, y0, x1 - r, y0], fill=outline, width=outline_width)
        draw.line([x0 + r, y1, x1 - r, y1], fill=outline, width=outline_width)
        draw.line([x0, y0 + r, x0, y1 - r], fill=outline, width=outline_width)
        draw.line([x1, y0 + r, x1, y1 - r], fill=outline, width=outline_width)


def draw_gradient_bg(img):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    for y in range(h):
        r = int(10 + 16 * y / h)
        g = int(10 + 5 * y / h)
        b = int(26 + 14 * y / h)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    # Purple orb top-right
    orb = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    od.ellipse([int(w * 0.55), int(-h * 0.1), int(w * 1.15), int(h * 0.4)], fill=(108, 92, 231, 22))
    orb = orb.filter(ImageFilter.GaussianBlur(radius=min(w, h) // 8))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, orb).convert("RGB"))
    # Teal orb bottom-left
    orb2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od2 = ImageDraw.Draw(orb2)
    od2.ellipse([int(-w * 0.15), int(h * 0.6), int(w * 0.45), int(h * 1.15)], fill=(0, 206, 201, 18))
    orb2 = orb2.filter(ImageFilter.GaussianBlur(radius=min(w, h) // 8))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, orb2).convert("RGB"))


def load_logo(size):
    if os.path.exists(LOGO_PATH):
        logo = Image.open(LOGO_PATH).convert("RGBA")
        logo = logo.resize((size, size), Image.LANCZOS)
        return logo
    logo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    draw_rounded_rect(d, [0, 0, size, size], size // 5, PURPLE)
    f = get_font(size // 2, bold=True)
    d.text((size // 4, size // 4), "M", fill=WHITE, font=f)
    return logo


def ease_out(t):
    return 1 - (1 - min(max(t, 0), 1)) ** 3


def text_center_x(draw, text, font, canvas_width):
    bbox = draw.textbbox((0, 0), text, font=font)
    return (canvas_width - (bbox[2] - bbox[0])) // 2


def text_width(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def S(base, w, h):
    """Scale a base-1080 value to current canvas."""
    return int(base * min(w, h) / 1080)


# ─── Icon drawers (no emoji - all vector) ───
def draw_x_icon(draw, cx, cy, size, color=RED_SOFT):
    s = size // 2
    wid = max(2, size // 5)
    draw.line([cx - s, cy - s, cx + s, cy + s], fill=color, width=wid)
    draw.line([cx - s, cy + s, cx + s, cy - s], fill=color, width=wid)


def draw_check_icon(draw, cx, cy, size, color=TEAL):
    s = size // 2
    wid = max(2, size // 4)
    draw.line([cx - s, cy, cx - s // 3, cy + s], fill=color, width=wid)
    draw.line([cx - s // 3, cy + s, cx + s, cy - s], fill=color, width=wid)


def draw_lock_icon(draw, cx, cy, size, color=TEAL):
    s = size // 2
    bx0, by0 = cx - s, cy - s // 3
    bx1, by1 = cx + s, cy + s
    draw_rounded_rect(draw, [bx0, by0, bx1, by1], s // 4, fill=color)
    draw.arc([cx - s * 2 // 3, cy - s, cx + s * 2 // 3, cy], 180, 360, fill=color, width=max(2, s // 4))


def draw_shield_icon(draw, cx, cy, size, color=TEAL):
    s = size // 2
    points = [
        (cx, cy - s), (cx + s, cy - s // 3), (cx + s, cy + s // 4),
        (cx, cy + s), (cx - s, cy + s // 4), (cx - s, cy - s // 3),
    ]
    draw.polygon(points, fill=color)


def draw_circle_dot(draw, cx, cy, size, color):
    draw.ellipse([cx - size, cy - size, cx + size, cy + size], fill=color)


def draw_star_icon(draw, cx, cy, size, color=GOLD):
    s = size // 2
    inner = s // 2
    points = []
    for i in range(5):
        a = math.radians(i * 72 - 90)
        points.append((cx + int(s * math.cos(a)), cy + int(s * math.sin(a))))
        a2 = math.radians(i * 72 - 90 + 36)
        points.append((cx + int(inner * math.cos(a2)), cy + int(inner * math.sin(a2))))
    draw.polygon(points, fill=color)


def draw_arrow_up(draw, cx, cy, size, color):
    s = size // 2
    points = [(cx, cy - s), (cx + s, cy + s // 2), (cx + s // 3, cy + s // 2),
              (cx + s // 3, cy + s), (cx - s // 3, cy + s), (cx - s // 3, cy + s // 2),
              (cx - s, cy + s // 2)]
    draw.polygon(points, fill=color)


def draw_calc_icon(draw, cx, cy, size, color):
    s = size // 2
    draw_rounded_rect(draw, [cx - s, cy - s, cx + s, cy + s], s // 4, fill=color)
    # screen area
    draw.rectangle([cx - s + 3, cy - s + 3, cx + s - 3, cy - 1], fill=(255, 255, 255, 80))


def draw_people_icon(draw, cx, cy, size, color):
    s = size // 2
    # Two heads
    r = s // 3
    draw.ellipse([cx - s // 2 - r, cy - s - r, cx - s // 2 + r, cy - s + r], fill=color)
    draw.ellipse([cx + s // 2 - r, cy - s - r, cx + s // 2 + r, cy - s + r], fill=color)
    # Bodies
    draw.arc([cx - s, cy - s // 2, cx, cy + s], 200, 340, fill=color, width=max(2, s // 3))
    draw.arc([cx, cy - s // 2, cx + s, cy + s], 200, 340, fill=color, width=max(2, s // 3))


# Feature icon map
def get_feat_drawer(name):
    drawers = {
        "Investments": lambda d, cx, cy, s: draw_arrow_up(d, cx, cy, s + 2, TEAL),
        "Live Gold": lambda d, cx, cy, s: draw_star_icon(d, cx, cy, s + 2, GOLD),
        "Budget Plan": lambda d, cx, cy, s: draw_rounded_rect(d, [cx - s, cy - s, cx + s, cy + s], s // 3, PINK),
        "AI Suggest": lambda d, cx, cy, s: d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=PURPLE_LIGHT),
        "SIP/EMI/FD": lambda d, cx, cy, s: draw_calc_icon(d, cx, cy, s + 2, GREEN),
        "Tax Plan": lambda d, cx, cy, s: draw_rounded_rect(d, [cx - s, cy - s, cx + s, cy + s], s // 3, (225, 112, 85)),
        "Family": lambda d, cx, cy, s: draw_people_icon(d, cx, cy, s + 2, (116, 185, 255)),
        "WealthCard": lambda d, cx, cy, s: draw_shield_icon(d, cx, cy, s + 2, (85, 239, 196)),
    }
    return drawers.get(name)


# ══════════════════════════════════════════════════════════════
# Scene renderers
# ══════════════════════════════════════════════════════════════

def make_scene_intro(w, h, t, dur):
    """Scene 1: Brand intro with logo."""
    img = Image.new("RGB", (w, h), BG_DARK)
    draw_gradient_bg(img)
    draw = ImageDraw.Draw(img)

    logo_size = S(180, w, h)
    logo = load_logo(logo_size)

    # Logo entrance
    lp = ease_out(t / 0.8)
    if lp > 0.01:
        scaled = max(4, int(logo_size * lp))
        resized = logo.resize((scaled, scaled), Image.LANCZOS)
        lx = (w - scaled) // 2
        ly = int(h * 0.22) - scaled // 2
        img.paste(resized, (lx, ly), resized)

    # App name
    np_ = ease_out((t - 0.4) / 0.6)
    if np_ > 0.01:
        ts = S(72, w, h)
        f = get_font(ts, bold=True)
        name_y = int(h * 0.22) + logo_size // 2 + S(30, w, h)
        y_off = int(20 * (1 - np_))
        my_w = text_width(draw, "My", f)
        full_w = text_width(draw, "MyWealthPilot", f)
        tx = (w - full_w) // 2
        draw.text((tx, name_y + y_off), "My", fill=WHITE, font=f)
        draw.text((tx + my_w, name_y + y_off), "WealthPilot", fill=PURPLE_LIGHT, font=f)

    # Tagline
    tp = ease_out((t - 1.0) / 0.6)
    if tp > 0.01:
        ts2 = S(30, w, h)
        f2 = get_font(ts2)
        tag = "All-in-One Personal Finance Manager"
        tag2 = "for Indian Families"
        tx1 = text_center_x(draw, tag, f2, w)
        tx2 = text_center_x(draw, tag2, f2, w)
        ty = int(h * 0.58) + int(15 * (1 - tp))
        draw.text((tx1, ty), tag, fill=WHITE_DIM, font=f2)
        draw.text((tx2, ty + ts2 + 8), tag2, fill=WHITE_DIM, font=f2)

    # Domain
    dp = ease_out((t - 1.6) / 0.5)
    if dp > 0.01:
        ds = S(26, w, h)
        fd = get_font(ds, bold=True)
        dom = "mywealthpilot.in"
        tx = text_center_x(draw, dom, fd, w)
        ty = int(h * 0.72)
        draw.text((tx, ty), dom, fill=TEAL, font=fd)

    # Decorative line
    lp2 = ease_out((t - 0.8) / 0.5)
    if lp2 > 0.01:
        line_w = int(S(120, w, h) * lp2)
        lx2 = (w - line_w) // 2
        ly2 = int(h * 0.54)
        draw.line([lx2, ly2, lx2 + line_w, ly2], fill=PURPLE, width=2)

    return img


def make_scene_problem(w, h, t, dur):
    """Scene 2: Problem statement with drawn X icons."""
    img = Image.new("RGB", (w, h), BG_DARK)
    draw_gradient_bg(img)
    draw = ImageDraw.Draw(img)

    is_land = w > h
    pad_x = int(w * 0.08)
    title_s = S(52, w, h)
    item_s = S(26, w, h)
    icon_s = S(10, w, h)
    f_title = get_font(title_s, bold=True)
    f_item = get_font(item_s)

    # Title
    ty = int(h * 0.12)
    tp = ease_out(t / 0.6)
    if tp > 0.01:
        y_off = int(20 * (1 - tp))
        draw.text((pad_x, ty + y_off), "Managing finances", fill=WHITE, font=f_title)
        line2_y = ty + y_off + title_s + S(8, w, h)
        pre = "shouldn't be "
        pre_w = text_width(draw, pre, f_title)
        draw.text((pad_x, line2_y), pre, fill=WHITE, font=f_title)
        draw.text((pad_x + pre_w, line2_y), "this hard", fill=PINK, font=f_title)

    # Problem items
    problems = [
        "5+ apps for budgets, investments, gold",
        "No Tamil, Hindi, or Telugu support",
        "Rs.500-2000/month for premium features",
    ]

    card_top = ty + title_s * 2 + S(50, w, h)
    card_h = S(60, w, h)
    card_gap = S(16, w, h)
    card_w = int(w * 0.84)

    for i, prob in enumerate(problems):
        ip = ease_out((t - 0.7 - i * 0.3) / 0.4)
        if ip > 0.01:
            x_off = int(30 * (1 - ip))
            cy = card_top + i * (card_h + card_gap)
            draw_rounded_rect(draw,
                [pad_x + x_off, cy, pad_x + card_w + x_off, cy + card_h],
                S(10, w, h), fill=CARD_BG_PINK, outline=CARD_BORDER_PINK, outline_width=2)
            # Left accent
            draw.rectangle([pad_x + x_off, cy + S(8, w, h), pad_x + x_off + S(4, w, h), cy + card_h - S(8, w, h)], fill=PINK)
            # X icon
            draw_x_icon(draw, pad_x + x_off + S(30, w, h), cy + card_h // 2, icon_s, PINK)
            # Text
            draw.text((pad_x + x_off + S(52, w, h), cy + (card_h - item_s) // 2), prob, fill=WHITE_DIM, font=f_item)

    # Sad face (drawn)
    if is_land:
        face_cx, face_cy = int(w * 0.85), int(h * 0.35)
    else:
        face_cx = int(w * 0.80)
        face_cy = card_top + 3 * (card_h + card_gap) + S(80, w, h)

    face_r = S(50, w, h)
    fp = ease_out((t - 0.5) / 0.5)
    if fp > 0.01:
        draw.ellipse([face_cx - face_r, face_cy - face_r, face_cx + face_r, face_cy + face_r], outline=PINK, width=3)
        er = S(5, w, h)
        draw.ellipse([face_cx - face_r // 3 - er, face_cy - face_r // 4 - er,
                      face_cx - face_r // 3 + er, face_cy - face_r // 4 + er], fill=PINK)
        draw.ellipse([face_cx + face_r // 3 - er, face_cy - face_r // 4 - er,
                      face_cx + face_r // 3 + er, face_cy - face_r // 4 + er], fill=PINK)
        draw.arc([face_cx - face_r // 2, face_cy + face_r // 8,
                  face_cx + face_r // 2, face_cy + face_r * 3 // 4], 200, 340, fill=PINK, width=3)

    return img


def make_scene_solution(w, h, t, dur):
    """Scene 3: Solution with phone mockup in both orientations."""
    img = Image.new("RGB", (w, h), BG_DARK)
    draw_gradient_bg(img)
    draw = ImageDraw.Draw(img)

    is_land = w > h
    pad_x = int(w * 0.08)

    # Badge
    bp = ease_out(t / 0.5)
    badge_y = int(h * 0.08)
    badge_s = S(16, w, h)
    f_badge = get_font(badge_s, bold=True)
    if bp > 0.01:
        bt = "INTRODUCING"
        bw = text_width(draw, bt, f_badge) + S(28, w, h)
        bh = badge_s + S(14, w, h)
        draw_rounded_rect(draw, [pad_x, badge_y, pad_x + bw, badge_y + bh], bh // 2, fill=PURPLE)
        draw.text((pad_x + S(14, w, h), badge_y + S(6, w, h)), bt, fill=WHITE, font=f_badge)

    # Title
    tp = ease_out((t - 0.4) / 0.6)
    title_s = S(58, w, h)
    f_title = get_font(title_s, bold=True)
    title_y = badge_y + S(50, w, h)
    if tp > 0.01:
        y_off = int(15 * (1 - tp))
        draw.text((pad_x, title_y + y_off), "One App.", fill=WHITE, font=f_title)
        draw.text((pad_x, title_y + y_off + title_s + S(8, w, h)), "All Your Finances.", fill=PURPLE_LIGHT, font=f_title)

    # Description
    dp = ease_out((t - 1.0) / 0.5)
    desc_s = S(24, w, h)
    f_desc = get_font(desc_s)
    desc_y = title_y + title_s * 2 + S(30, w, h)
    if dp > 0.01:
        for i, line in enumerate(["Track income, expenses, investments,",
                                   "gold prices, SIPs, insurance, taxes",
                                   "-- all in one place."]):
            draw.text((pad_x, desc_y + i * (desc_s + S(6, w, h))), line, fill=WHITE_MUTED, font=f_desc)

    # Phone mockup
    pp = ease_out((t - 0.6) / 0.8)
    if pp > 0.01:
        if is_land:
            pw, ph = int(w * 0.18), int(h * 0.72)
            px, py = int(w * 0.72), int(h * 0.14)
        else:
            pw = int(w * 0.40)
            ph = int(pw * 1.8)
            px = int(w * 0.55)
            py = int(h * 0.48)

        float_y = int(6 * math.sin(t * 1.5))
        py += float_y

        draw_rounded_rect(draw, [px, py, px + pw, py + ph], S(20, w, h),
                         fill=(18, 18, 35), outline=(60, 50, 120), outline_width=2)

        hs = S(14, w, h)
        fph = get_font(hs, bold=True)
        draw.text((px + S(14, w, h), py + S(12, w, h)), "MyWealthPilot", fill=WHITE, font=fph)
        draw.line([px + S(10, w, h), py + S(32, w, h), px + pw - S(10, w, h), py + S(32, w, h)], fill=(40, 40, 70), width=1)

        # Score
        sc_r = S(22, w, h)
        sc_cx, sc_cy = px + pw // 2, py + S(56, w, h)
        draw.ellipse([sc_cx - sc_r, sc_cy - sc_r, sc_cx + sc_r, sc_cy + sc_r], outline=TEAL, width=2)
        sf = get_font(S(13, w, h), bold=True)
        draw.text((sc_cx - S(8, w, h), sc_cy - S(7, w, h)), "750", fill=TEAL, font=sf)

        rows = [("Income", "85,000", TEAL), ("Expenses", "42,500", PINK),
                ("Invest", "25,000", PURPLE_LIGHT), ("Gold", "9,420/g", GOLD), ("Goals", "67%", GREEN)]
        rs = S(11, w, h)
        fr = get_font(rs)
        frb = get_font(rs, bold=True)
        rh = S(22, w, h)
        ry = py + S(82, w, h)
        for label, val, color in rows:
            if ry + rh > py + ph - S(10, w, h):
                break
            draw_rounded_rect(draw, [px + S(8, w, h), ry, px + pw - S(8, w, h), ry + rh], S(4, w, h), fill=(25, 25, 50))
            draw_circle_dot(draw, px + S(18, w, h), ry + rh // 2, S(4, w, h), color)
            draw.text((px + S(28, w, h), ry + S(4, w, h)), label, fill=WHITE_DIM, font=fr)
            vw = text_width(draw, val, frb)
            draw.text((px + pw - S(16, w, h) - vw, ry + S(4, w, h)), val, fill=WHITE, font=frb)
            ry += rh + S(4, w, h)

    # Logo watermark
    logo = load_logo(S(50, w, h))
    img.paste(logo, (w - S(70, w, h), h - S(70, w, h)), logo)

    return img


def make_scene_features(w, h, t, dur):
    """Scene 4: Feature grid with proper dark cards + icons + labels."""
    img = Image.new("RGB", (w, h), BG_DARK)
    draw_gradient_bg(img)
    draw = ImageDraw.Draw(img)

    is_land = w > h
    count_s = S(90, w, h)
    label_s = S(42, w, h)
    f_count = get_font(count_s, bold=True)
    f_label = get_font(label_s, bold=True)

    cp = ease_out(t / 0.6)
    header_y = int(h * 0.06)
    if cp > 0.01:
        cx = int(w * 0.08)
        draw.text((cx, header_y), "40+", fill=PURPLE_LIGHT, font=f_count)
        w40 = text_width(draw, "40+", f_count)
        draw.text((cx + w40 + S(15, w, h), header_y + count_s - label_s - S(5, w, h)),
                 "Powerful Features", fill=WHITE, font=f_label)

    features = [
        ("Investments", TEAL), ("Live Gold", GOLD), ("Budget Plan", PINK),
        ("AI Suggest", PURPLE_LIGHT), ("SIP/EMI/FD", GREEN), ("Tax Plan", (225, 112, 85)),
        ("Family", (116, 185, 255)), ("WealthCard", (85, 239, 196)),
    ]

    cols = 4 if is_land else 2
    pad_x = int(w * 0.06)
    avail_w = w - 2 * pad_x
    gap = S(12, w, h)
    card_w = (avail_w - (cols - 1) * gap) // cols
    card_h = S(100, w, h)
    grid_top = header_y + count_s + S(30, w, h)
    feat_font = get_font(S(18, w, h), bold=True)
    icon_sz = S(14, w, h)

    for i, (name, color) in enumerate(features):
        col = i % cols
        row = i // cols
        ip = ease_out((t - 0.4 - i * 0.1) / 0.35)
        if ip > 0.05:
            cx = pad_x + col * (card_w + gap)
            cy = grid_top + row * (card_h + gap)
            tw = max(8, int(card_w * ip))
            th = max(8, int(card_h * ip))
            ccx = cx + card_w // 2
            ccy = cy + card_h // 2
            x0 = ccx - tw // 2
            y0 = ccy - th // 2
            x1 = ccx + tw // 2
            y1 = ccy + th // 2

            draw_rounded_rect(draw, [x0, y0, x1, y1], S(10, w, h),
                            fill=CARD_BG, outline=CARD_BORDER, outline_width=2)

            if ip > 0.5:
                icon_cy = ccy - S(10, w, h)
                drawer = get_feat_drawer(name)
                if drawer:
                    drawer(draw, ccx, icon_cy, icon_sz)
                else:
                    draw_circle_dot(draw, ccx, icon_cy, icon_sz, color)
                nw = text_width(draw, name, feat_font)
                draw.text((ccx - nw // 2, ccy + S(14, w, h)), name, fill=WHITE_DIM, font=feat_font)

    return img


def make_scene_languages(w, h, t, dur):
    """Scene 5: Languages + Security with drawn icons."""
    img = Image.new("RGB", (w, h), BG_DARK)
    draw_gradient_bg(img)
    draw = ImageDraw.Draw(img)

    is_land = w > h
    head_s = S(38, w, h)
    item_s = S(26, w, h)
    f_head = get_font(head_s, bold=True)
    f_item = get_font(item_s)

    if is_land:
        lx, rx = int(w * 0.08), int(w * 0.55)
        top_y = int(h * 0.15)
    else:
        lx = rx = int(w * 0.08)
        top_y = int(h * 0.08)

    # Languages
    hp = ease_out(t / 0.5)
    if hp > 0.01:
        draw.rectangle([lx, top_y, lx + S(4, w, h), top_y + head_s], fill=TEAL)
        draw.text((lx + S(16, w, h), top_y), "In Your Language", fill=WHITE, font=f_head)

    languages = ["English", "Tamil", "Hindi", "Telugu"]
    lang_top = top_y + head_s + S(30, w, h)
    lang_gap = item_s + S(24, w, h)

    for i, lang in enumerate(languages):
        lp_ = ease_out((t - 0.4 - i * 0.18) / 0.4)
        if lp_ > 0.01:
            x_off = int(25 * (1 - lp_))
            ly = lang_top + i * lang_gap
            cw = S(280, w, h)
            ch = item_s + S(18, w, h)
            draw_rounded_rect(draw, [lx + x_off, ly - S(6, w, h), lx + x_off + cw, ly + ch - S(6, w, h)],
                            S(8, w, h), fill=CARD_BG, outline=CARD_BORDER, outline_width=1)
            draw_check_icon(draw, lx + x_off + S(22, w, h), ly + item_s // 2, S(8, w, h), TEAL)
            draw.text((lx + x_off + S(44, w, h), ly), lang, fill=WHITE, font=f_item)

    # Security
    if is_land:
        sec_top, sec_x = top_y, rx
    else:
        sec_top = lang_top + len(languages) * lang_gap + S(30, w, h)
        sec_x = rx

    sp = ease_out((t - 0.6) / 0.5)
    if sp > 0.01:
        draw.rectangle([sec_x, sec_top, sec_x + S(4, w, h), sec_top + head_s], fill=PURPLE)
        draw.text((sec_x + S(16, w, h), sec_top), "Bank-Grade Security", fill=WHITE, font=f_head)

    sec_items = [
        ("Fingerprint + TOTP 2FA", "lock"),
        ("Encrypted sessions", "lock"),
        ("Zero third-party tracking", "shield"),
        ("Your data stays private", "shield"),
    ]
    sec_top2 = sec_top + head_s + S(30, w, h)

    for i, (txt, icon_type) in enumerate(sec_items):
        sp2 = ease_out((t - 0.8 - i * 0.18) / 0.4)
        if sp2 > 0.01:
            y_off = int(12 * (1 - sp2))
            sy = sec_top2 + i * lang_gap + y_off
            cw = min(S(380, w, h), w - sec_x - S(20, w, h))
            ch = item_s + S(18, w, h)
            draw_rounded_rect(draw, [sec_x, sy - S(6, w, h), sec_x + cw, sy + ch - S(6, w, h)],
                            S(8, w, h), fill=CARD_BG, outline=CARD_BORDER, outline_width=1)
            if icon_type == "lock":
                draw_lock_icon(draw, sec_x + S(22, w, h), sy + item_s // 2, S(10, w, h), TEAL)
            else:
                draw_shield_icon(draw, sec_x + S(22, w, h), sy + item_s // 2, S(10, w, h), TEAL)
            draw.text((sec_x + S(44, w, h), sy), txt, fill=WHITE_DIM, font=f_item)

    return img


def make_scene_cta(w, h, t, dur):
    """Scene 6: CTA."""
    img = Image.new("RGB", (w, h), BG_DARK)
    draw_gradient_bg(img)
    draw = ImageDraw.Draw(img)

    logo_s = S(130, w, h)
    logo = load_logo(logo_s)
    lp = ease_out(t / 0.6)
    if lp > 0.01:
        bounce = int(5 * math.sin(t * 2))
        img.paste(logo, ((w - logo_s) // 2, int(h * 0.08) + bounce), logo)

    np_ = ease_out((t - 0.3) / 0.5)
    title_s = S(56, w, h)
    f_title = get_font(title_s, bold=True)
    if np_ > 0.01:
        my_w = text_width(draw, "My", f_title)
        full_w = text_width(draw, "MyWealthPilot", f_title)
        tx = (w - full_w) // 2
        ty = int(h * 0.08) + logo_s + S(15, w, h)
        draw.text((tx, ty), "My", fill=WHITE, font=f_title)
        draw.text((tx + my_w, ty), "WealthPilot", fill=PURPLE_LIGHT, font=f_title)

    cp = ease_out((t - 0.7) / 0.6)
    cta_s = S(46, w, h)
    f_cta = get_font(cta_s, bold=True)
    if cp > 0.01:
        cta_y = int(h * 0.42)
        l1, l2 = "Start Managing Your", "Wealth Smartly -- Free"
        draw.text((text_center_x(draw, l1, f_cta, w), cta_y), l1, fill=WHITE, font=f_cta)
        draw.text((text_center_x(draw, l2, f_cta, w), cta_y + cta_s + S(10, w, h)), l2, fill=PURPLE_LIGHT, font=f_cta)

    sp = ease_out((t - 1.2) / 0.5)
    sub_s = S(22, w, h)
    f_sub = get_font(sub_s)
    if sp > 0.01:
        sub = "Built for Indian families who want financial clarity"
        draw.text((text_center_x(draw, sub, f_sub, w), int(h * 0.58)), sub, fill=WHITE_MUTED, font=f_sub)

    bp = ease_out((t - 1.5) / 0.5)
    btn_s = S(22, w, h)
    f_btn = get_font(btn_s, bold=True)
    if bp > 0.01:
        btn_y = int(h * 0.66)
        btn_h = btn_s + S(24, w, h)
        b1, b2 = "Visit mywealthpilot.in", "Get on Play Store"
        bw1 = text_width(draw, b1, f_btn) + S(48, w, h)
        bw2 = text_width(draw, b2, f_btn) + S(48, w, h)
        total = bw1 + bw2 + S(20, w, h)
        sx = (w - total) // 2
        glow = int(4 * math.sin(t * 3))
        draw_rounded_rect(draw, [sx - glow, btn_y - glow, sx + bw1 + glow, btn_y + btn_h + glow], S(12, w, h), fill=PURPLE)
        draw.text((sx + S(24, w, h), btn_y + S(11, w, h)), b1, fill=WHITE, font=f_btn)
        bx2 = sx + bw1 + S(20, w, h)
        draw_rounded_rect(draw, [bx2, btn_y, bx2 + bw2, btn_y + btn_h], S(12, w, h), fill=CARD_BG, outline=CARD_BORDER, outline_width=2)
        draw.text((bx2 + S(24, w, h), btn_y + S(11, w, h)), b2, fill=WHITE, font=f_btn)

    ip = ease_out((t - 2.0) / 0.4)
    if ip > 0.01:
        info_s = S(16, w, h)
        f_info = get_font(info_s, bold=True)
        items = ["Free Forever", "No Ads", "40+ Features", "4 Languages"]
        item_ws = [text_width(draw, it, f_info) + S(30, w, h) for it in items]
        total = sum(item_ws) + S(12, w, h) * (len(items) - 1)
        ix = (w - total) // 2
        iy = int(h * 0.82)
        for j, item in enumerate(items):
            iw = item_ws[j]
            ih = info_s + S(14, w, h)
            draw_rounded_rect(draw, [ix, iy, ix + iw, iy + ih], ih // 2, fill=CARD_BG, outline=(0, 180, 170), outline_width=1)
            draw_check_icon(draw, ix + S(12, w, h), iy + ih // 2, S(6, w, h), TEAL)
            draw.text((ix + S(22, w, h), iy + S(6, w, h)), item, fill=TEAL, font=f_info)
            ix += iw + S(12, w, h)

    return img


# ─── Melody ───
def generate_melody_audio(duration_sec, sample_rate=44100):
    D4=293.66; E4=329.63; Fs4=369.99; G4=392.00; A4=440.00; B4=493.88
    D5=587.33; E5=659.25; A3=220.00; B3=246.94; G3=196.00

    melody = [
        (D4,0.4),(E4,0.3),(Fs4,0.5),(A4,0.6),(G4,0.3),(Fs4,0.4),(E4,0.5),
        (D4,0.3),(Fs4,0.4),(A4,0.5),(B4,0.7),(A4,0.4),(G4,0.3),(Fs4,0.5),(E4,0.4),
        (D4,0.4),(E4,0.3),(Fs4,0.4),(G4,0.5),(A4,0.6),(G4,0.3),(Fs4,0.5),(D4,0.8),
        (E4,0.3),(Fs4,0.4),(A4,0.5),(B4,0.4),(D5,0.7),(B4,0.3),(A4,0.4),(Fs4,0.5),
        (E4,0.3),(D4,0.6),
        (A4,0.3),(B4,0.4),(D5,0.5),(E5,0.6),(D5,0.4),(B4,0.3),(A4,0.5),(G4,0.4),
        (Fs4,0.5),(E4,0.3),(D4,0.7),
        (Fs4,0.4),(G4,0.3),(A4,0.5),(G4,0.4),(Fs4,0.5),(E4,0.4),(D4,0.8),
    ]
    total_beats = sum(d for _,d in melody)
    tm = duration_sec / total_beats
    if tm < 0.3: tm = 0.3
    if tm > 1.5: tm = 1.0
    total_samples = int(duration_sec * sample_rate)
    audio = np.zeros(total_samples, dtype=np.float64)

    def add_note(freq, start, dur, vol=0.22):
        s = int(start * sample_rate)
        e = min(int((start+dur)*sample_rate), total_samples)
        if s >= total_samples: return
        t = np.arange(e-s)/sample_rate
        w = np.sin(2*np.pi*freq*t)*0.6 + np.sin(2*np.pi*freq*2*t)*0.2 + np.sin(2*np.pi*freq*3*t)*0.1
        at = min(0.08,dur*0.15); rl = min(0.15,dur*0.3)
        env = np.ones(len(t))
        a_s = int(at*sample_rate); r_s = int(rl*sample_rate)
        if a_s>0: env[:a_s] = np.linspace(0,1,a_s)
        if r_s>0: env[-r_s:] = np.linspace(0.7,0,r_s)
        vib = 1.0 + 0.003*np.sin(2*np.pi*5.5*t)
        audio[s:e] += (w*env*vol*vib)[:e-s]

    def add_pad(freq, start, dur, vol=0.04):
        s = int(start*sample_rate)
        e = min(int((start+dur)*sample_rate), total_samples)
        if s >= total_samples: return
        t = np.arange(e-s)/sample_rate
        w = np.sin(2*np.pi*freq*t)*0.5 + np.sin(2*np.pi*freq*2*t)*0.3
        fd = int(0.5*sample_rate)
        env = np.ones(len(t))
        if fd < len(t): env[:fd]=np.linspace(0,1,fd); env[-fd:]=np.linspace(1,0,fd)
        audio[s:e] += (w*env*vol)[:e-s]

    pos = 0.0
    while pos < duration_sec:
        for freq, db in melody:
            dur = db * tm
            if pos+dur > duration_sec+0.5: break
            add_note(freq, pos, dur)
            pos += dur
        if pos < duration_sec: pos += 0.5

    add_pad(D4/2, 0, duration_sec, 0.03)
    add_pad(A3, 0, duration_sec, 0.02)
    chords = [[D4,Fs4,A4],[B3,D4,Fs4],[G3,B3,D4],[A3,E4*3/2,E4]]
    cd = duration_sec/len(chords)
    for i,ch in enumerate(chords):
        ts = i*cd
        while ts < duration_sec:
            for f in ch: add_pad(f, ts, cd, 0.025)
            ts += len(chords)*cd

    peak = np.max(np.abs(audio))
    if peak>0: audio = audio/peak*0.85
    buf = io.BytesIO()
    with wave.open(buf,"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sample_rate)
        wf.writeframes((audio*32767).astype(np.int16).tobytes())
    buf.seek(0)
    return buf


# ─── Video ───
SCENES = [
    (make_scene_intro, 3.5), (make_scene_problem, 4.5), (make_scene_solution, 5.0),
    (make_scene_features, 5.0), (make_scene_languages, 4.5), (make_scene_cta, 5.5),
]

def generate_video(width, height, filename, fps=24):
    total_duration = sum(d for _,d in SCENES)
    print(f"\n{'='*60}\nGenerating: {filename}\nResolution: {width}x{height} | {total_duration}s | {fps}fps\n{'='*60}")
    starts = []; t=0
    for _,d in SCENES: starts.append(t); t+=d

    def make_frame(t):
        si = 0
        for i,s in enumerate(starts):
            if i+1<len(starts):
                if t<starts[i+1]: si=i; break
            else: si=i
        renderer, dur = SCENES[si]
        lt = t - starts[si]
        img = renderer(width, height, lt, dur)
        fade = 0.4
        if lt < fade:
            img = Image.blend(Image.new("RGB",(width,height),BG_DARK), img, lt/fade)
        if lt > dur-fade:
            img = Image.blend(Image.new("RGB",(width,height),BG_DARK), img, max(0,min(1,(dur-lt)/fade)))
        return np.array(img)

    tf = int(total_duration*fps); fc=[0]
    def mfp(t):
        fc[0]+=1
        if fc[0]%(fps*2)==0: print(f"  {fc[0]/tf*100:.0f}%")
        return make_frame(t)

    video = VideoClip(mfp, duration=total_duration)
    print("  Generating melody...")
    ab = generate_melody_audio(total_duration)
    ap = os.path.join(BASE_DIR, "_temp_audio.wav")
    with open(ap,"wb") as f: f.write(ab.read())
    video = video.with_audio(AudioFileClip(ap))
    op = os.path.join(BASE_DIR, filename)
    print("  Encoding MP4...")
    video.write_videofile(op, fps=fps, codec="libx264", audio_codec="aac",
        bitrate="5000k", audio_bitrate="192k", preset="medium", logger="bar")
    try: os.remove(ap)
    except: pass
    sz = os.path.getsize(op)/(1024*1024)
    print(f"  Done: {op} ({sz:.1f} MB)")

if __name__ == "__main__":
    print("MyWealthPilot Ad Video Generator v2\n" + "="*50)
    generate_video(1920, 1080, "MyWealthPilot_Website_Ad.mp4", fps=24)
    generate_video(1080, 1920, "MyWealthPilot_Mobile_Ad.mp4", fps=24)
    print("\nAll videos generated!")
