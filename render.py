#!/usr/bin/env python3
"""Front page for Sunday 6 December 2026: "The World in One Day".

A 1024x1024 newspaper front page drawn with Pillow. Thirteen
illustrated lead cards carry the day's biggest stories, twenty-three
one-line briefs fill out the day, and a by-the-numbers strip, a
schematic world map with numbered pins, a UTC timeline and a
date-check box complete the page. Every lead happened, or was first
reported, on 6 December 2026; anything dated earlier is labelled
with its real date wherever it appears, and again in the date-check
box at the foot of the page.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
MARGIN = 10
EDGE = W - MARGIN
CREAM = (252, 245, 231)
INK = (24, 24, 24)
RED = (172, 28, 28)
DEEP_RED = (138, 18, 18)
NAVY = (28, 74, 116)
SEA = (176, 212, 234)
LAND = (224, 198, 152)
LAND_EDGE = (158, 126, 88)
WHITE = (255, 255, 255)
GREY = (96, 92, 84)
FAINT = (196, 188, 172)
TAG_FILL = {
    "OFFICIAL": (24, 102, 44),
    "CONFIRMED": (28, 74, 116),
    "REPORTED": (140, 110, 0),
    "CLAIM": (172, 28, 28),
}


def font_file(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def head_font(size):
    return font_file("DejaVuSerif-Bold.ttf", size)


def strong(size):
    return font_file("DejaVuSans-Bold.ttf", size)


def plain(size):
    return font_file("DejaVuSans.ttf", size)


def split_text(text, fnt, max_w):
    """Greedy word wrap; each returned line fits inside max_w."""
    lines, cur = [], ""
    for word in text.split():
        attempt = (cur + " " + word).strip()
        if not cur or fnt.getlength(attempt) <= max_w:
            cur = attempt
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, lines, fnt, fill=INK, step=None):
    advance = step if step is not None else int(fnt.size * 1.18)
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += advance
    return y


def burst(d, cx, cy, reach, core=(245, 170, 40), rays=(232, 120, 16)):
    """Starburst: radiating spokes plus a solid centre."""
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(cx, cy), (cx + reach * math.cos(a),
                           cy + reach * math.sin(a))], fill=rays, width=3)
    d.ellipse([cx - reach * 0.4, cy - reach * 0.4,
               cx + reach * 0.4, cy + reach * 0.4], fill=core)


def flame(d, cx, foot_y, size):
    d.polygon([(cx - size, foot_y), (cx, foot_y - size * 1.7),
               (cx + size, foot_y)], fill=(238, 128, 18))
    d.polygon([(cx - size * 0.5, foot_y), (cx, foot_y - size * 0.9),
               (cx + size * 0.5, foot_y)], fill=(255, 208, 58))


def puff(d, cx, cy, r):
    for dx, dy, rr in ((-r, 0, r * 0.55), (0, -r * 0.7, r * 0.7),
                       (r * 0.9, -r * 0.3, r * 0.5)):
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr,
                   cy + dy + rr], fill=(120, 120, 118))


# ---------------------------------------------------------------- scenes
# Small flat drawn pictures, one per lead. No photographs, no words.

def scene_strike(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 228, 208))
    # apartment block, partly ruined
    d.rectangle([x0 + 8, y0 + 30, x0 + 34, y1 - 6], fill=(148, 138, 118))
    d.rectangle([x0 + 38, y0 + 18, x0 + 66, y1 - 6], fill=(118, 108, 92))
    d.polygon([(x0 + 38, y0 + 18), (x0 + 52, y0 + 6), (x0 + 66, y0 + 18)],
              fill=(96, 88, 76))
    for wy in (y0 + 36, y0 + 48):
        for wx in (x0 + 12, x0 + 42, x0 + 56):
            d.rectangle([wx, wy, wx + 6, wy + 6], fill=(255, 218, 110))
    burst(d, x0 + 52, y0 + 14, 12)
    puff(d, x0 + 52, y0 + 26, 7)
    # rubble at the base
    d.polygon([(x0 + 6, y1 - 6), (x0 + 20, y1 - 16), (x0 + 34, y1 - 6)],
              fill=(90, 82, 70))
    d.polygon([(x0 + 44, y1 - 6), (x0 + 58, y1 - 14), (x0 + 70, y1 - 6)],
              fill=(90, 82, 70))


def scene_mine(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 214, 178))
    # headframe
    d.line([(x0 + 18, y1 - 6), (x0 + 30, y0 + 10)], fill=(70, 60, 50),
           width=4)
    d.line([(x0 + 42, y1 - 6), (x0 + 30, y0 + 10)], fill=(70, 60, 50),
           width=4)
    d.line([(x0 + 18, y1 - 6), (x0 + 42, y1 - 6)], fill=(70, 60, 50),
           width=4)
    d.ellipse([x0 + 26, y0 + 6, x0 + 34, y0 + 14], fill=(50, 50, 50))
    burst(d, x0 + 62, y0 + 18, 12)
    # three figures running
    for i, col in enumerate(((172, 28, 28), (28, 74, 116), (24, 102, 44))):
        px = x0 + 14 + i * 20
        d.ellipse([px - 4, y1 - 26, px + 4, y1 - 18], fill=col)
        d.rectangle([px - 4, y1 - 18, px + 4, y1 - 6], fill=col)


def scene_tanker(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SEA)
    d.rectangle([x0, y1 - 20, x1, y1], fill=(52, 110, 160))
    d.arc([x0 + 6, y1 - 26, x0 + 30, y1 - 12], 0, 180, fill=WHITE, width=2)
    d.arc([x0 + 44, y1 - 26, x0 + 68, y1 - 12], 0, 180, fill=WHITE, width=2)
    d.polygon([(x0 + 8, y1 - 32), (x1 - 12, y1 - 32), (x1 - 24, y1 - 16),
               (x0 + 18, y1 - 16)], fill=(52, 52, 52))
    d.rectangle([x0 + 14, y1 - 48, x0 + 38, y1 - 32], fill=(196, 56, 36))
    d.rectangle([x0 + 50, y1 - 42, x0 + 64, y1 - 32], fill=(240, 240, 240))
    flame(d, x0 + 58, y1 - 42, 10)
    puff(d, x0 + 58, y0 + 14, 8)
    # spiked mine drifting top-right
    mx, my = x1 - 16, y0 + 16
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(36, 36, 36))
    for dx, dy in ((-8, 0), (8, 0), (0, -8), (0, 8), (-6, -6), (6, 6),
                   (-6, 6), (6, -6)):
        d.line([(mx, my), (mx + dx, my + dy)], fill=(36, 36, 36), width=2)


def scene_capitol(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(206, 224, 240))
    # dome
    cx = (x0 + x1) // 2
    d.pieslice([cx - 26, y0 + 8, cx + 26, y0 + 44], 180, 360,
               fill=(240, 240, 235), outline=INK)
    d.rectangle([cx - 2, y0 + 2, cx + 2, y0 + 10], fill=INK)
    d.rectangle([cx - 30, y0 + 42, cx + 30, y1 - 14], fill=(240, 240, 235),
                outline=INK)
    for wx in (cx - 24, cx - 8, cx + 8, cx + 20):
        d.rectangle([wx, y0 + 48, wx + 4, y0 + 58], fill=INK)
    # steps and a lectern with a flag
    d.rectangle([x0 + 8, y1 - 14, x1 - 8, y1 - 6], fill=(150, 140, 120))
    d.line([(x0 + 10, y0 + 10), (x0 + 10, y1 - 14)], fill=(90, 80, 60),
           width=3)
    d.polygon([(x0 + 10, y0 + 10), (x0 + 30, y0 + 14), (x0 + 10, y0 + 18)],
              fill=RED)


def scene_ballot(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 214))
    # ballot box
    d.rectangle([x0 + 16, y0 + 30, x0 + 64, y1 - 8], fill=(24, 102, 44))
    d.rectangle([x0 + 12, y0 + 24, x0 + 68, y0 + 30], fill=(18, 80, 34))
    d.rectangle([x0 + 32, y0 + 26, x0 + 48, y0 + 29], fill=INK)
    # marble dropping in
    d.ellipse([x0 + 36, y0 + 10, x0 + 46, y0 + 20], fill=(28, 74, 116),
              outline=WHITE)
    # slip with a tick
    d.polygon([(x0 + 50, y0 + 8), (x0 + 60, y0 + 8), (x0 + 58, y0 + 24),
               (x0 + 52, y0 + 24)], fill=WHITE, outline=INK)
    d.line([(x0 + 53, y0 + 14), (x0 + 56, y0 + 18), (x0 + 59, y0 + 12)],
           fill=(24, 102, 44), width=2)
    for i, col in enumerate(((198, 38, 38), (28, 74, 116), (24, 102, 44))):
        d.rectangle([x0 + 20 + i * 14, y1 - 16, x0 + 32 + i * 14, y1 - 10],
                    fill=col)


def scene_phone(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(222, 236, 244))
    # handset
    d.rectangle([x0 + 20, y0 + 6, x0 + 60, y1 - 6], fill=(24, 24, 24),
                outline=INK)
    d.rectangle([x0 + 24, y0 + 12, x0 + 56, y1 - 14], fill=(250, 250, 245))
    d.text((x0 + 30, y0 + 18), "16-", font=strong(16), fill=RED)
    d.line([(x0 + 26, y0 + 40), (x0 + 54, y0 + 22)], fill=RED, width=4)
    d.rectangle([x0 + 28, y0 + 46, x0 + 52, y0 + 52], fill=(24, 102, 44))
    d.text((x0 + 30, y0 + 47), "OFF", font=strong(8), fill=WHITE)


def scene_chart(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(250, 238, 216))
    # night sky with a moon
    d.rectangle([x0, y0, x1, y0 + 22], fill=(28, 40, 70))
    d.ellipse([x1 - 24, y0 + 4, x1 - 10, y0 + 18], fill=(255, 230, 120))
    # rising line, then a long flat night session
    pts = [(x0 + 8, y1 - 22), (x0 + 24, y1 - 34), (x0 + 40, y1 - 28),
           (x0 + 56, y1 - 40), (x1 - 10, y1 - 40)]
    d.line(pts, fill=NAVY, width=3)
    d.polygon([(x1 - 18, y1 - 46), (x1 - 8, y1 - 40), (x1 - 16, y1 - 34)],
              fill=NAVY)
    # candlesticks along the base
    for i, (up, hh) in enumerate(((1, 10), (0, 14), (1, 8), (0, 12))):
        bx = x0 + 12 + i * 14
        col = (24, 102, 44) if up else RED
        d.rectangle([bx, y1 - 10 - hh, bx + 8, y1 - 10], fill=col)


def scene_boat(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(206, 224, 240))
    d.rectangle([x0, y1 - 18, x1, y1], fill=(52, 110, 160))
    d.polygon([(x0 + 12, y1 - 30), (x0 + 58, y1 - 30), (x0 + 50, y1 - 18),
               (x0 + 20, y1 - 18)], fill=(120, 80, 50))
    d.line([(x0 + 34, y1 - 30), (x0 + 34, y1 - 48)], fill=(90, 70, 50),
           width=2)
    d.polygon([(x0 + 34, y1 - 48), (x0 + 50, y1 - 36), (x0 + 34, y1 - 36)],
              fill=(240, 240, 235))
    # life ring
    cx, cy = x1 - 20, y0 + 18
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=WHITE,
              outline=(198, 38, 38), width=4)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(206, 224, 240))
    # rain
    for rx in range(x0 + 8, x1 - 6, 14):
        d.line([(rx, y0 + 4), (rx - 4, y0 + 12)], fill=(90, 130, 170),
               width=2)


def scene_clock(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(236, 234, 226))
    # columns of a government house
    for cx in (x0 + 16, x0 + 40, x0 + 64):
        d.rectangle([cx - 4, y0 + 34, cx + 4, y1 - 12], fill=(188, 178, 152))
    d.rectangle([x0 + 8, y0 + 28, x0 + 72, y0 + 34], fill=(160, 148, 120))
    d.rectangle([x0 + 8, y1 - 12, x0 + 72, y1 - 6], fill=(160, 148, 120))
    # clock face at midnight
    cx, cy = (x0 + x1) // 2, y0 + 16
    r = 12
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=INK,
              width=2)
    d.line([(cx, cy), (cx, cy - r + 4)], fill=INK, width=2)
    d.line([(cx, cy), (cx, cy - r + 4)], fill=RED, width=2)

def scene_tower(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(222, 230, 240))
    # Al Faisaliah-style tower with its globe
    d.polygon([(x0 + 26, y1 - 6), (x0 + 34, y0 + 22), (x0 + 46, y0 + 22),
               (x0 + 54, y1 - 6)], fill=(120, 130, 140))
    d.ellipse([x0 + 30, y0 + 6, x0 + 50, y0 + 26], fill=(200, 210, 220),
              outline=INK)
    d.line([(x0 + 40, y0 + 6), (x0 + 40, y0 + 26)], fill=INK, width=1)
    # interceptor burst and a small drone
    burst(d, x1 - 14, y0 + 14, 9)
    d.rectangle([x0 + 8, y0 + 12, x0 + 18, y0 + 18], fill=(60, 60, 60))
    d.line([(x0 + 6, y0 + 12), (x0 + 20, y0 + 12)], fill=(60, 60, 60),
           width=2)
    d.line([(x0 + 6, y0 + 18), (x0 + 20, y0 + 18)], fill=(60, 60, 60),
           width=2)


def scene_ben(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(226, 232, 240))
    # Big Ben tower
    d.rectangle([x0 + 28, y0 + 22, x0 + 52, y1 - 6], fill=(150, 130, 90))
    d.polygon([(x0 + 26, y0 + 22), (x0 + 40, y0 + 8), (x0 + 54, y0 + 22)],
              fill=(120, 100, 60))
    cx, cy = x0 + 40, y0 + 34
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=WHITE,
              outline=INK, width=2)
    d.line([(cx, cy), (cx, cy - 7)], fill=INK, width=2)
    d.line([(cx, cy), (cx + 5, cy + 2)], fill=INK, width=2)
    # rooftops either side
    d.rectangle([x0 + 6, y0 + 48, x0 + 24, y1 - 6], fill=(118, 108, 92))
    d.rectangle([x0 + 56, y0 + 52, x0 + 74, y1 - 6], fill=(118, 108, 92))
    for wx in (x0 + 10, x0 + 60):
        d.rectangle([wx, y0 + 54, wx + 5, y0 + 59], fill=(255, 218, 110))


def scene_stalemate(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 214))
    # a map split by a dashed front line
    d.polygon([(x0 + 6, y0 + 8), (x0 + 40, y0 + 8), (x0 + 36, y1 - 8),
               (x0 + 6, y1 - 8)], fill=(176, 196, 220))
    d.polygon([(x0 + 44, y0 + 8), (x0 + 74, y0 + 8), (x0 + 74, y1 - 8),
               (x0 + 40, y1 - 8)], fill=(220, 196, 176))
    for yy in range(y0 + 10, y1 - 8, 8):
        d.line([(x0 + 40, yy), (x0 + 38, yy + 5)], fill=RED, width=2)
    # two opposing arrows that stop at the line
    d.line([(x0 + 12, y0 + 20), (x0 + 34, y0 + 20)], fill=NAVY, width=3)
    d.polygon([(x0 + 34, y0 + 16), (x0 + 40, y0 + 20), (x0 + 34, y0 + 24)],
              fill=NAVY)
    d.line([(x0 + 68, y1 - 20), (x0 + 46, y1 - 20)], fill=RED, width=3)
    d.polygon([(x0 + 46, y1 - 24), (x0 + 40, y1 - 20), (x0 + 46, y1 - 16)],
              fill=RED)
    # snow on the ground
    d.rectangle([x0, y1 - 8, x1, y1], fill=WHITE)


def scene_city(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(30, 34, 48))
    # night skyline
    for bx, bw, bh in ((6, 16, 34), (26, 14, 48), (44, 18, 28),
                       (64, 12, 40)):
        d.rectangle([x0 + bx, y1 - 6 - bh, x0 + bx + bw, y1 - 6],
                    fill=(70, 70, 84))
        d.rectangle([x0 + bx + 4, y1 - 6 - bh + 6, x0 + bx + 8,
                     y1 - 6 - bh + 10], fill=(255, 218, 110))
    # drone diving in, burst where it lands
    d.polygon([(x0 + 58, y0 + 10), (x0 + 70, y0 + 22), (x0 + 62, y0 + 26)],
              fill=(150, 150, 160))
    burst(d, x0 + 56, y0 + 34, 10)
    flame(d, x0 + 30, y1 - 6, 9)
    d.ellipse([x0 + 8, y0 + 6, x0 + 16, y0 + 14], fill=(255, 230, 120))


SCENES = {
    "strike": scene_strike, "mine": scene_mine, "tanker": scene_tanker,
    "capitol": scene_capitol, "ballot": scene_ballot, "phone": scene_phone,
    "chart": scene_chart, "boat": scene_boat, "clock": scene_clock,
    "tower": scene_tower, "ben": scene_ben, "stalemate": scene_stalemate,
    "city": scene_city,
}


# ---------------------------------------------------------------- content
# Leads: number, place, headline, body, counted tag, badge, source, scene.
# Bodies state both dates wherever an event straddles two days.
LEADS = [
    (1, "GAZA", "Israel kills Hamas military chief in Gaza strike",
     "Nafiz Sobaih dies in an overnight strike on a Gaza City apartment; "
     "Hamas confirms the death. Six killed in all, including two children.",
     "HAMAS CHIEF KILLED", "CONFIRMED", "Reuters", "strike"),
    (2, "REKO DIQ, PAKISTAN", "Barrick halts mine after 8 hostages killed",
     "Militants kill 8 hostages at the Reko Diq copper-gold mine; the "
     "attack began Saturday, the toll and shutdown are Sunday.",
     "8 HOSTAGES KILLED", "CONFIRMED", "Reuters", "mine"),
    (3, "STRAIT OF HORMUZ", "Tanker hits mine east of Hormuz",
     "IRGC navy says a tanker struck a mine and caught fire Sunday, a day "
     "after five tankers burned. The claim is unverified.",
     "TANKER HITS MINE", "CLAIM", "IRNA", "tanker"),
    (4, "WASHINGTON", "Schumer to retire in 2028",
     "Sen. Chuck Schumer, 76, will not seek re-election, ending a nearly "
     "50-year career in Congress. He speaks at 11 a.m. Sunday.",
     "RETIRING IN 2028", "CONFIRMED", "NYT", "capitol"),
    (5, "GAMBIA", "Barrow leads at 49.90%",
     "President Barrow has 164,694 votes with 64.15% counted by 10:00 GMT; "
     "Darboe trails at 27.94%. Voting was Saturday.",
     "BARROW LEADS 50%", "REPORTED", "IEC", "ballot"),
    (6, "AUSTRALIA", "Meta cuts 1,536,000 under-16 accounts",
     "Meta says it barred 1,536,000 under-16 accounts in the first year "
     "of the ban.",
     "1,536,000 ACCOUNTS CUT", "REPORTED", "Meta", "phone"),
    (7, "WALL STREET", "US stocks go 23 hours a day",
     "Five exchanges open overnight trading at 9 p.m. ET Sunday; shares "
     "trade 23 hours a day, five days a week.",
     "23 HOURS, 5 DAYS", "OFFICIAL", "NYSE", "chart"),
    (8, "ENGLISH CHANNEL", "Three migrants dead in two days",
     "Two men found dead after a small-boat crossing attempt, a day after a "
     "child died during a crossing, police say.",
     "3 DEAD IN 2 DAYS", "CONFIRMED", "Police", "boat"),
    (9, "JERUSALEM", "Eisenkot faces midnight deadline",
     "Gadi Eisenkot has until midnight Sunday to tell the president he has "
     "formed a government — or ask for 14 more days.",
     "MIDNIGHT DEADLINE", "REPORTED", "NYT", "clock"),
    (10, "RIYADH", "Two Houthi drones downed",
     "Saudi defences intercept two Houthi drones heading for Riyadh on "
     "Sunday, a day after the Houthis threatened its tower and Aramco HQ.",
     "2 DRONES DOWNED", "REPORTED", "Arab News", "tower"),
    (11, "LONDON", "Spy chief: wars are merging",
     "The UK spy chief says global conflicts are merging and harder to end; "
     "over 600,000 Russian troops have been killed in Ukraine.",
     "600,000+ KILLED", "REPORTED", "NYT", "ben"),
    (12, "WASHINGTON", "CIA chief: no end this winter",
     "CIA Director John Ratcliffe says the Ukraine war is unlikely to end "
     "this winter: a strategic stalemate.",
     "NO END THIS WINTER", "REPORTED", "CIA", "stalemate"),
    (13, "UKRAINE", "Overnight strikes kill nine",
     "Russia fires 127 drones at Ukraine overnight; nine killed in strikes "
     "on its cities, Kyiv says.",
     "9 KILLED OVERNIGHT", "REPORTED", "Kyiv", "city"),
]

# Briefs: (kicker, text). Every line carries its true date where the
# event predates 6 December.
BRIEFS = [
    ("F-16", "US probes friendly-fire claim after an F-16 went down Fri 4 Dec near Hormuz; pilot rescued. — Reuters"),
    ("GAZA FLOODS", "Storms flood 12 displacement camps overnight; a five-year-old boy killed. Sat 5 Dec. — Reuters"),
    ("FUJIAN FIRE", "Tunnel fire kills 26; blaze began 11:50 pm Fri 4 Dec, toll reported Sat 5 Dec. — CCTV"),
    ("UKRAINE", "12 killed as Russia strikes Kyiv and the Kaniv dam; 25 missiles, 123 drones. Sat 5 Dec. — Reuters"),
    ("FORT HOOD", "Army executes Nidal Hasan by firing squad, 1:17 pm CT; first US military execution since 1961. Sat 5 Dec. — AP"),
    ("BITCOIN", "Bitcoin falls below $42,000, first time in three years, after Friday's slide to $41,399. Sat 5 Dec. — Reuters"),
    ("CHESS", "World title Game 10 under way Sunday in Geneva; Sindarov leads Gukesh 5.5–3.5. — FIDE"),
    ("F1", "Abu Dhabi GP finale under way Sunday; Hadjar took his maiden pole in Saturday qualifying. Sat 5 Dec. — Reuters"),
    ("TARIFFS", "Trump warns firms not building in the US could face 300% tariffs. Fri 4 Dec. — Reuters"),
    ("NVIDIA", "Nvidia delays its 10-Q over internal control lapses; shares fell 7.8%. Fri 4 Dec. — WSJ"),
    ("FARASAN", "Houthis hit a floating pier at Farasan Port; Saudis intercept a missile aimed at Riyadh. Sat 5 Dec. — Reuters"),
    ("GERMANY", "Orders emergency IRIS-T missile deliveries to Ukraine from military stockpiles. Sat 5 Dec. — Reuters"),
    ("PAPUA", "Unrest death toll reaches 62 in Indonesia. Sat 5 Dec. — Reuters"),
    ("SPACE WEAPON", "China tested a satellite-fired weapon at a missile in late October. Reported Sat 5 Dec. — Reuters"),
    ("BOLTON", "John Bolton sentenced to six months for unlawfully retaining classified information. Fri 4 Dec. — AP"),
    ("EBOLA", "6,025 dead, 12,254 infected in DR Congo, worst outbreak on record. Published Sat 5 Dec. — DR Congo govt"),
    ("BUFFETT", "Warren Buffett, dead at 96 on 1 Dec, buried Thu 3 Dec in a small family ceremony in Omaha. — AP"),
    ("PERMITTING", "Trump signs the energy permitting overhaul, the American Affordability and Jobs Act. Thu 3 Dec. — AP"),
    ("EPSTEIN BILL", "Epstein Files Transparency Act II: House passed 419–4 on 1 Dec, Senate by voice vote 2 Dec. — AP"),
    ("SHUTDOWN", "Congress works on a funding deal five days before the 11 Dec shutdown deadline. — Reuters"),
    ("SENEGAL", "President Faye visits Bargny families after the boat tragedy: 224 dead or missing of 395. Sat 5 Dec. — Govt"),
    ("RIYADH THREAT", "Houthis threaten Al Faisaliah Tower and Aramco HQ if the coalition strikes Sanaa. Sat 5 Dec. — AFP"),
    ("VISAS", "France to halve tourist visas for Russians between 2025 and 2027, Barrot says. Sat 5 Dec. — France 24"),
]

BY_NUMBERS = [
    ("1,536,000", "UNDER-16 ACCOUNTS CUT"),
    ("164,694", "BARROW VOTES, 49.90%"),
    ("600,000+", "RUSSIAN TROOPS KILLED"),
    ("127", "DRONES FIRED OVERNIGHT"),
    ("23", "TRADING HOURS A DAY"),
    ("8", "HOSTAGES KILLED, REKO DIQ"),
]

# Map pins: (lead number, x fraction, y fraction) inside the map box.
MAP_PINS = [
    (4, 0.14, 0.30), (7, 0.18, 0.55), (12, 0.11, 0.68),
    (11, 0.455, 0.20), (8, 0.475, 0.42), (5, 0.435, 0.60),
    (13, 0.55, 0.24), (1, 0.575, 0.40), (9, 0.60, 0.62),
    (10, 0.63, 0.68), (3, 0.65, 0.44), (2, 0.71, 0.38),
    (6, 0.88, 0.76),
]

# Timeline: (label, text, x fraction along the axis).
TIMELINE = [
    ("00:51 UTC", "Houthi drone shot down", 0.06),
    ("07:54 UTC", "IDF: Hamas chief killed", 0.27),
    ("10:00 UTC", "Gambia: Barrow 49.90%", 0.47),
    ("14:00 UTC", "Chess Game 10 begins", 0.66),
    ("22:00 UTC", "Eisenkot deadline (sched.)", 0.90),
]


# ---------------------------------------------------------------- drawing

def draw_badge(d, x, y, label):
    fnt = strong(10)
    w = int(fnt.getlength(label)) + 10
    d.rectangle([x, y, x + w, y + 15], fill=TAG_FILL[label])
    d.text((x + 5, y + 2), label, font=fnt, fill=WHITE)
    return w


def draw_disc(d, cx, cy, n, r=12):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=INK,
              width=2)
    label = str(n)
    fnt = strong(15 if len(label) == 1 else 12)
    d.text((cx - fnt.getlength(label) / 2, cy - fnt.size / 2 - 1), label,
           font=fnt, fill=WHITE)


def draw_big_lead(d, lead, x0, y0, x1, y1):
    n, place, head, body, tag, badge, source, scene = lead
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=INK, width=2)
    pic_w = 190
    sx0, sy0, sx1, sy1 = x0 + 6, y0 + 6, x0 + 6 + pic_w, y1 - 6
    d.rectangle([sx0, sy0, sx1, sy1], outline=INK, width=1)
    SCENES[scene](d, sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1)
    draw_disc(d, sx0 + 2, sy0 + 2, n, r=14)
    tx = sx1 + 12
    tw = x1 - tx - 8
    d.text((tx, y0 + 6), place, font=strong(13), fill=RED)
    bf = strong(10)
    draw_badge(d, x1 - 8 - int(bf.getlength(badge)) - 10, y0 + 6, badge)
    y = y0 + 24
    y = draw_wrapped(d, tx, y, split_text(head, strong(20), tw),
                     strong(20), step=22)
    y = draw_wrapped(d, tx, y + 3, split_text(body, plain(13), tw)[:2],
                     plain(13), step=14)
    d.text((tx, y0 + 74), tag, font=strong(12), fill=DEEP_RED)
    d.text((tx + strong(12).getlength(tag) + 10, y0 + 75),
           "Source: " + source, font=plain(11), fill=GREY)


def draw_lead_card(d, lead, x0, y0, x1, y1):
    n, place, head, body, tag, badge, source, scene = lead
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=INK, width=2)
    pic_w = 64
    sx0, sy0, sx1, sy1 = x0 + 5, y0 + 5, x0 + 5 + pic_w, y1 - 5
    d.rectangle([sx0, sy0, sx1, sy1], outline=INK, width=1)
    SCENES[scene](d, sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1)
    draw_disc(d, sx0 + 2, sy0 + 2, n)
    tx = sx1 + 8
    tw = x1 - tx - 6
    d.text((tx, y0 + 4), place, font=strong(11), fill=RED)
    bf = strong(10)
    draw_badge(d, x1 - 6 - int(bf.getlength(badge)) - 10, y0 + 4, badge)
    y = y0 + 18
    y = draw_wrapped(d, tx, y, split_text(head, strong(13), tw),
                     strong(13), step=14)
    room = (y1 - 14) - (y + 1)
    max_body = max(1, room // 12)
    y = draw_wrapped(d, tx, y + 1,
                     split_text(body, plain(11), tw)[:max_body],
                     plain(11), step=12)
    d.text((tx, y1 - 13), tag, font=strong(11), fill=DEEP_RED)
    d.text((tx + strong(11).getlength(tag) + 6, y1 - 12),
           "· " + source, font=plain(10), fill=GREY)


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SEA, outline=INK, width=2)
    w, h = x1 - x0, y1 - y0

    def land(points):
        d.polygon([(x0 + fx * w, y0 + fy * h) for fx, fy in points],
                  fill=LAND, outline=LAND_EDGE)

    land([(0.02, 0.30), (0.06, 0.12), (0.14, 0.08), (0.22, 0.14),
          (0.24, 0.30), (0.20, 0.42), (0.16, 0.55), (0.10, 0.52),
          (0.05, 0.42)])                                    # N America
    land([(0.20, 0.62), (0.26, 0.58), (0.30, 0.66), (0.28, 0.85),
          (0.23, 0.92), (0.20, 0.76)])                      # S America
    land([(0.44, 0.22), (0.48, 0.10), (0.55, 0.12), (0.58, 0.24),
          (0.54, 0.36), (0.47, 0.34)])                      # Europe
    land([(0.45, 0.42), (0.52, 0.40), (0.58, 0.48), (0.56, 0.68),
          (0.51, 0.85), (0.46, 0.70), (0.43, 0.52)])        # Africa
    land([(0.60, 0.12), (0.72, 0.06), (0.86, 0.10), (0.90, 0.26),
          (0.86, 0.44), (0.78, 0.52), (0.70, 0.40), (0.62, 0.30)])
    land([(0.82, 0.72), (0.88, 0.70), (0.90, 0.80), (0.84, 0.84),
          (0.81, 0.78)])                                    # Australia
    for n, fx, fy in MAP_PINS:
        cx, cy = x0 + fx * w, y0 + fy * h
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=INK,
                  width=1)
        label = str(n)
        fnt = strong(10 if len(label) == 1 else 8)
        d.text((cx - fnt.getlength(label) / 2, cy - fnt.size / 2 - 1),
               label, font=fnt, fill=WHITE)


def draw_timeline(d, x0, y0, x1, y1):
    ax0, ax1 = x0 + 10, x1 - 10
    axis_y = y0 + 22
    d.line([(ax0, axis_y), (ax1, axis_y)], fill=INK, width=2)
    for hour, fx in (("00:00", 0.0), ("06:00", 0.25), ("12:00", 0.5),
                     ("18:00", 0.75), ("24:00", 1.0)):
        tx = ax0 + fx * (ax1 - ax0)
        d.line([(tx, axis_y - 4), (tx, axis_y + 4)], fill=INK, width=2)
        fnt = plain(9)
        d.text((tx - fnt.getlength(hour) / 2, axis_y + 5), hour, font=fnt,
               fill=GREY)
    for label, text, fx in TIMELINE:
        cx = ax0 + fx * (ax1 - ax0)
        d.ellipse([cx - 5, axis_y - 5, cx + 5, axis_y + 5], fill=RED,
                  outline=INK, width=1)
        fnt = strong(10)
        lw = fnt.getlength(label)
        lx = min(max(cx - lw / 2, x0), x1 - lw)
        d.text((lx, y0), label, font=fnt, fill=DEEP_RED)
        f2 = plain(10)
        tw = f2.getlength(text)
        tx = min(max(cx - tw / 2, x0), x1 - tw)
        d.text((tx, y0 + 11), text, font=f2, fill=INK)


def wrap_brief(kicker, text, f_b, f_r, max_w):
    """Wrap a brief measuring bold and regular words in their own fonts;
    returns lines of (word, font) pairs."""
    tokens = [(w, f_b) for w in (kicker + " —").split()]
    tokens += [(w, f_r) for w in text.split()]
    lines, cur, width = [], [], 0
    for word, fnt in tokens:
        ww = fnt.getlength(word)
        space = fnt.getlength(" ") if cur else 0
        if cur and width + space + ww > max_w:
            lines.append(cur)
            cur, width = [(word, fnt)], ww
        else:
            cur.append((word, fnt))
            width += space + ww
    if cur:
        lines.append(cur)
    return lines


def draw_briefs(d, x0, y0, x1):
    """Three columns, split 8/8/7; returns the bottom of the tallest."""
    col_w = (x1 - x0 - 16) // 3
    f_b, f_r = strong(10), plain(10)
    leading, gap = 11, 2
    splits = [0, 8, 16, 23]
    bottom = y0
    for ci in range(3):
        cx = x0 + ci * (col_w + 8)
        y = y0
        for kicker, text in BRIEFS[splits[ci]:splits[ci + 1]]:
            for line in wrap_brief(kicker, text, f_b, f_r, col_w):
                tx = cx
                for word, fnt in line:
                    d.text((tx, y), word, font=fnt, fill=INK)
                    tx += fnt.getlength(word + " ")
                y += leading
            y += gap
        bottom = max(bottom, y - gap)
    return bottom


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.text((MARGIN, 2), "THE WORLD IN ONE DAY", font=head_font(46),
           fill=INK)
    note = "36 STORIES  •  13 LEADS  •  23 BRIEFS"
    d.text((EDGE - plain(12).getlength(note), 8), note, font=plain(12),
           fill=GREY)
    d.text((MARGIN, 52), "SUNDAY  •  6 DECEMBER 2026", font=strong(25),
           fill=RED)
    sub = "Every lead happened or was first reported on 6 December 2026."
    d.text((EDGE - plain(11).getlength(sub), 58), sub, font=plain(11),
           fill=GREY)
    d.line([(MARGIN, 82), (EDGE, 82)], fill=INK, width=3)

    # ---- by-the-numbers strip
    ny0, ny1 = 88, 118
    box_w = (EDGE - MARGIN - 5 * 6) // 6
    for i, (num, cap) in enumerate(BY_NUMBERS):
        bx = MARGIN + i * (box_w + 6)
        d.rectangle([bx, ny0, bx + box_w, ny1], outline=INK, width=1,
                    fill=WHITE)
        d.text((bx + 6, ny0 + 3), num, font=strong(17), fill=DEEP_RED)
        d.text((bx + 6, ny0 + 21), cap, font=strong(8), fill=INK)

    # ---- lead 1, full width
    draw_big_lead(d, LEADS[0], MARGIN, 124, EDGE, 214)

    # ---- lead grid: 4 rows x 3 cards
    card_w = (EDGE - MARGIN - 2 * 6) // 3
    row_h = [98, 96, 96, 96]
    gy = 220
    for row in range(4):
        for col in range(3):
            idx = 1 + row * 3 + col
            cx = MARGIN + col * (card_w + 6)
            draw_lead_card(d, LEADS[idx], cx, gy, cx + card_w,
                           gy + row_h[row])
        gy += row_h[row] + 6
    gy -= 6  # grid bottom

    # ---- map
    my = gy + 6
    d.text((MARGIN, my), "WHERE IT HAPPENED — 13 LEADS, NUMBERED TO MATCH",
           font=strong(12), fill=INK)
    draw_map(d, MARGIN, my + 14, EDGE, my + 46)

    # ---- timeline
    ty = my + 50
    d.text((MARGIN, ty), "THE DAY IN UTC — 6 DECEMBER", font=strong(12),
           fill=INK)
    draw_timeline(d, MARGIN, ty + 14, EDGE, ty + 44)

    # ---- briefs
    by = ty + 48
    d.text((MARGIN, by), "THE REST OF THE DAY — 23 BRIEFS", font=strong(12),
           fill=INK)
    d.line([(MARGIN, by + 15), (EDGE, by + 15)], fill=INK, width=2)
    briefs_bottom = draw_briefs(d, MARGIN, by + 21, EDGE)

    # ---- date check, placed after the briefs' true bottom
    dy = briefs_bottom + 4
    assert H - 4 - dy >= 60, "briefs ran into the date-check box"
    d.rectangle([MARGIN, dy, EDGE, H - 4], outline=DEEP_RED, width=2,
                fill=(255, 248, 240))
    d.text((MARGIN + 8, dy + 4), "DATE CHECK — ", font=strong(11),
           fill=DEEP_RED)
    head = ("Every lead above happened or was first reported on Sunday "
            "6 December 2026.")
    d.text((MARGIN + 8 + strong(11).getlength("DATE CHECK — "), dy + 4),
           head, font=plain(11), fill=INK)
    left_out = (
        "LEFT OUT — not 6 Dec: Fujian fire 11:50 pm Fri 4 Dec (toll Sat "
        "5 Dec) • F-16 down Fri 4 Dec • Ukraine 12 killed Sat 5 Dec • "
        "Hasan execution Sat 5 Dec • Gaza floods Sat 5 Dec • Bitcoin "
        "$41,399 Sat 5 Dec • Trump tariffs Fri 4 Dec • Nvidia 10-Q Fri "
        "4 Dec • Bolton sentence Fri 4 Dec • China weapon test late Oct, "
        "reported 5 Dec • Papua toll 62 Sat 5 Dec • Ebola figures Sat "
        "5 Dec • Buffett buried Thu 3 Dec • Permitting signed Thu 3 Dec "
        "• Epstein bill, Senate 2 Dec • Farasan strike Sat 5 Dec • "
        "Senegal visit Sat 5 Dec • Houthi threat Sat 5 Dec • France "
        "visas Sat 5 Dec.")
    draw_wrapped(d, MARGIN + 8, dy + 19,
                 split_text(left_out, plain(10), EDGE - MARGIN - 16),
                 plain(10), step=11)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    path = build()
    size = os.path.getsize(path)
    print(f"wrote {path} ({size} bytes)")
    assert size <= 1048576, "over 1 MiB"
