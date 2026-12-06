#!/usr/bin/env python3
"""Render the 6 December 2026 front page: 'The World in One Day'.

Draws a 1024x1024 newspaper front page with Pillow: masthead, a
by-the-numbers strip, 13 illustrated lead cards, a schematic world map
with numbered pins, a UTC timeline, 23 one-line briefs and a date-check
box. Every fact comes from brief.txt; nothing is fetched at render time.
Vertical budget is measured against the previous draft's frame so every
section lands inside the 1024 px page.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

PAPER = (247, 242, 231)
INK = (26, 24, 22)
RED = (178, 34, 28)
NAVY = (31, 58, 95)
SEA = (168, 198, 214)
LAND = (214, 196, 150)
GREY = (96, 92, 86)
CARD_BG = (255, 253, 247)
BADGE_BG = (31, 58, 95)
CLAIM_BG = (178, 34, 28)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def f_title(s):
    return font("DejaVuSerif-Bold.ttf", s)


def f_sans(s):
    return font("DejaVuSans.ttf", s)


def f_sansb(s):
    return font("DejaVuSans-Bold.ttf", s)


def split_lines(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading):
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_text(d, text, x, y, max_w, fnt, fill, leading, max_lines=None):
    lines = split_lines(text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    return draw_lines(d, lines, x, y, fnt, fill, leading), lines


# ---------------------------------------------------------------- scenes
def _flame(d, cx, cy, s, col=(232, 126, 20)):
    d.polygon([(cx, cy - s), (cx + s * 0.55, cy + s * 0.2),
               (cx + s * 0.3, cy + s * 0.7), (cx - s * 0.3, cy + s * 0.7),
               (cx - s * 0.55, cy + s * 0.2)], fill=col)
    d.polygon([(cx, cy - s * 0.4), (cx + s * 0.3, cy + s * 0.3),
               (cx, cy + s * 0.55), (cx - s * 0.3, cy + s * 0.3)],
              fill=(250, 200, 40))


def _waves(d, x, y, w, col=(70, 130, 180)):
    for i in range(3):
        yy = y + i * 9
        d.arc([x, yy, x + w // 2, yy + 12], 0, 180, fill=col, width=2)
        d.arc([x + w // 2, yy, x + w, yy + 12], 0, 180, fill=col, width=2)


def _building(d, x, y, w, h, col, win=(250, 240, 200)):
    d.rectangle([x, y, x + w, y + h], fill=col, outline=INK, width=2)
    for i in range(3):
        for j in range(2):
            wx = x + 6 + i * (w - 12) // 3
            wy = y + 8 + j * (h - 16) // 2
            d.rectangle([wx, wy, wx + (w - 12) // 4, wy + (h - 20) // 3],
                        fill=win, outline=INK, width=1)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 196))
    _building(d, x + 8, y + h - 46, 26, 46, (150, 140, 120))
    _building(d, x + 40, y + h - 62, 30, 62, (120, 110, 95))
    _building(d, x + 76, y + h - 38, 24, 38, (165, 155, 135))
    _flame(d, x + w - 22, y + 22, 16)
    d.line([x + 10, y + h - 4, x + w - 8, y + h - 4], fill=INK, width=2)


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    d.polygon([(x + 42, y + 12), (x + 62, y + 12), (x + 74, y + h - 10),
               (x + 30, y + h - 10)], outline=INK, width=2, fill=(120, 95, 60))
    d.line([x + 52, y + 12, x + 52, y + h - 10], fill=INK, width=2)
    d.line([x + 30, y + h - 30, x + 74, y + h - 30], fill=INK, width=2)
    _flame(d, x + 88, y + 24, 13)
    for cx, col in ((x + 18, (200, 60, 50)), (x + 30, (40, 90, 160)),
                    (x + 88, (60, 140, 70))):
        d.ellipse([cx - 5, y + h - 22, cx + 5, y + h - 12], fill=col,
                  outline=INK, width=1)
        d.rectangle([cx - 4, y + h - 34, cx + 4, y + h - 20], fill=col)


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 222))
    d.polygon([(x + 14, y + 52), (x + 88, y + 52), (x + 78, y + 72),
               (x + 24, y + 72)], fill=(160, 50, 40), outline=INK, width=2)
    d.rectangle([x + 40, y + 34, x + 62, y + 52], fill=(240, 235, 220),
                outline=INK, width=2)
    d.rectangle([x + 48, y + 22, x + 54, y + 34], fill=(90, 90, 90))
    _flame(d, x + 52, y + 44, 12)
    d.ellipse([x + 82, y + 26, x + 96, y + 40], fill=(40, 40, 40))
    for i in range(4):
        d.line([x + 82 + i * 3, y + 26, x + 96 + i * 2, y + 14],
               fill=(40, 40, 40), width=1)
    _waves(d, x + 6, y + h - 14, w - 12)


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 232, 238))
    d.rectangle([x + 12, y + h - 34, x + w - 12, y + h - 8], fill=(240, 240, 235),
                outline=INK, width=2)
    for cx in (x + 26, x + 42, x + 58, x + 74):
        d.line([cx, y + h - 52, cx, y + h - 34], fill=INK, width=3)
    d.rectangle([x + 18, y + h - 56, x + w - 18, y + h - 50], fill=(240, 240, 235),
                outline=INK, width=2)
    d.pieslice([x + w // 2 - 16, y + 12, x + w // 2 + 16, y + 44], 180, 360,
               fill=(240, 240, 235), outline=INK, width=2)
    d.rectangle([x + w // 2 - 3, y + 6, x + w // 2 + 3, y + 14], fill=INK)


def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 210))
    d.rectangle([x + 22, y + 40, x + w - 22, y + h - 10], fill=(40, 110, 70),
                outline=INK, width=2)
    d.rectangle([x + 30, y + 30, x + w - 30, y + 42], fill=(30, 90, 58),
                outline=INK, width=2)
    d.rectangle([x + w // 2 - 12, y + 54, x + w // 2 + 12, y + 74],
                fill=(250, 250, 245), outline=INK, width=1)
    d.line([x + w // 2 - 8, y + 64, x + w // 2 - 2, y + 70], fill=(30, 90, 58),
           width=2)
    d.line([x + w // 2 - 2, y + 70, x + w // 2 + 8, y + 58], fill=(30, 90, 58),
           width=2)
    d.text((x + 18, y + 13), "✓", font=f_sansb(12), fill=(30, 90, 58))


def scene_phone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 232, 240))
    d.rounded_rectangle([x + 34, y + 8, x + w - 34, y + h - 8], 8,
                        fill=(30, 30, 34), outline=INK, width=2)
    d.rounded_rectangle([x + 40, y + 16, x + w - 40, y + h - 16], 4,
                        fill=(250, 250, 245))
    d.text((x + w // 2 - 14, y + 26), "16+", font=f_sansb(22), fill=RED)
    d.line([x + 40, y + h - 26, x + w - 40, y + h - 26], fill=RED, width=4)
    d.text((x + w // 2 - 12, y + h - 22), "OFF", font=f_sansb(11), fill=RED)


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 232, 240))
    base = y + h - 18
    bars = [(18, 20, (200, 60, 50)), (38, 32, (60, 130, 80)),
            (58, 26, (200, 60, 50)), (78, 44, (60, 130, 80))]
    for bx, bh, col in bars:
        d.rectangle([x + bx, base - bh, x + bx + 12, base], fill=col,
                    outline=INK, width=1)
    d.line([x + 12, base - 46, x + 34, base - 30, x + 56, base - 38,
            x + 92, base - 58], fill=NAVY, width=3)
    d.polygon([(x + 92, base - 58), (x + 84, base - 56), (x + 90, base - 48)],
              fill=NAVY)
    d.line([x + 8, base, x + w - 8, base], fill=INK, width=2)


def scene_boat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 222))
    d.polygon([(x + 22, y + 46), (x + 82, y + 46), (x + 72, y + 62),
               (x + 32, y + 62)], fill=(120, 80, 50), outline=INK, width=2)
    d.line([x + 52, y + 18, x + 52, y + 46], fill=INK, width=2)
    d.polygon([(x + 54, y + 20), (x + 78, y + 44), (x + 54, y + 44)],
              fill=(240, 240, 235), outline=INK, width=1)
    d.ellipse([x + 12, y + 14, x + 30, y + 32], outline=RED, width=4)
    d.ellipse([x + 17, y + 19, x + 25, y + 27], outline=RED, width=2)
    _waves(d, x + 6, y + h - 14, w - 12)


def scene_clock(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    _building(d, x + 10, y + h - 44, 30, 44, (150, 140, 120))
    _building(d, x + 64, y + h - 44, 30, 44, (150, 140, 120))
    cx, cy, r = x + w // 2, y + 34, 24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 245),
              outline=INK, width=3)
    d.line([cx, cy, cx, cy - 16], fill=INK, width=2)
    d.line([cx, cy, cx + 12, cy + 2], fill=INK, width=2)
    for a in range(0, 360, 30):
        x1 = cx + (r - 3) * math.cos(math.radians(a))
        y1 = cy + (r - 3) * math.sin(math.radians(a))
        x2 = cx + r * math.cos(math.radians(a))
        y2 = cy + r * math.sin(math.radians(a))
        d.line([x1, y1, x2, y2], fill=INK, width=1)


def scene_tower(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 222, 235))
    d.polygon([(x + 34, y + h - 8), (x + 44, y + 14), (x + 60, y + 14),
               (x + 70, y + h - 8)], fill=(120, 130, 150), outline=INK, width=2)
    d.rectangle([x + 46, y + 6, x + 58, y + 16], fill=(120, 130, 150),
                outline=INK, width=2)
    for wy in range(y + 24, y + h - 14, 10):
        d.line([x + 40, wy, x + 64, wy], fill=(240, 240, 235), width=2)
    d.ellipse([x + 14, y + 12, x + 26, y + 24], fill=(250, 200, 40),
              outline=INK, width=1)
    d.line([x + 20, y + 24, x + 30, y + 40], fill=INK, width=2)
    d.line([x + 84, y + 16, x + 76, y + 30], fill=INK, width=2)
    d.polygon([(x + 84, y + 16), (x + 78, y + 18), (x + 82, y + 24)],
              fill=INK)


def scene_bigben(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 228, 232))
    d.rectangle([x + 40, y + 10, x + 64, y + h - 8], fill=(150, 130, 90),
                outline=INK, width=2)
    d.polygon([(x + 36, y + 10), (x + 52, y - 2), (x + 68, y + 10)],
              fill=(90, 70, 50), outline=INK, width=2)
    cx, cy, r = x + 52, y + 30, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 245),
              outline=INK, width=2)
    d.line([cx, cy, cx, cy - 9], fill=INK, width=2)
    d.line([cx, cy, cx + 7, cy + 2], fill=INK, width=2)
    _building(d, x + 8, y + h - 30, 24, 30, (120, 110, 95))
    _building(d, x + 72, y + h - 30, 24, 30, (120, 110, 95))


def scene_columns(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 230, 236))
    d.rectangle([x + 12, y + h - 30, x + w - 12, y + h - 8], fill=(240, 240, 235),
                outline=INK, width=2)
    for cx in (x + 24, x + 40, x + 56, x + 72, x + 88):
        d.line([cx, y + 34, cx, y + h - 30], fill=INK, width=3)
    d.polygon([(x + 8, y + 34), (x + w // 2, y + 12), (x + w - 8, y + 34)],
              fill=(240, 240, 235), outline=INK, width=2)
    d.line([x + 14, y + h - 46, x + w - 30, y + h - 46], fill=RED, width=2)
    d.line([x + w - 30, y + h - 46, x + w - 22, y + h - 40], fill=RED, width=2)


def scene_city_night(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 48, 70))
    _building(d, x + 8, y + h - 52, 22, 52, (70, 80, 105),
              win=(250, 200, 80))
    _building(d, x + 34, y + h - 68, 26, 68, (60, 70, 95),
              win=(250, 200, 80))
    _building(d, x + 64, y + h - 44, 24, 44, (80, 90, 115),
              win=(250, 200, 80))
    _flame(d, x + 88, y + 26, 14)
    for sx, sy in ((x + 16, y + 12), (x + 50, y + 8), (x + 80, y + 14),
                   (x + 30, y + 20)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(250, 250, 240))


SCENES = [scene_gaza, scene_mine, scene_tanker, scene_capitol, scene_ballot,
          scene_phone, scene_chart, scene_boat, scene_clock, scene_tower,
          scene_bigben, scene_columns, scene_city_night]

# ---------------------------------------------------------------- content
# Bodies are trimmed to fit three lines at 11px inside a 98px card.
LEADS = [
    dict(place="GAZA", badge="CONFIRMED",
         head="Israel kills Hamas military chief in Gaza strike",
         body="Nafiz Sobaih dies in an overnight strike on a Gaza City apartment; six killed in all, two of them children.",
         tag="HAMAS CHIEF KILLED", src="Reuters"),
    dict(place="REKO DIQ, PAKISTAN", badge="CONFIRMED",
         head="Barrick halts mine after 8 hostages killed",
         body="Militants kill 8 hostages at the Reko Diq copper-gold mine; the attack began Saturday, the toll is Sunday.",
         tag="8 HOSTAGES KILLED", src="Reuters"),
    dict(place="STRAIT OF HORMUZ", badge="CLAIM",
         head="Tanker hits mine east of Hormuz",
         body="IRGC navy says a tanker struck a mine and caught fire Sunday, a day after five tankers burned. Unverified.",
         tag="TANKER HITS MINE", src="IRNA"),
    dict(place="WASHINGTON", badge="CONFIRMED",
         head="Schumer to retire in 2028",
         body="Sen. Chuck Schumer, 76, will not seek re-election after a nearly 50-year career. Speaks 11 a.m.",
         tag="RETIRING IN 2028", src="NYT"),
    dict(place="GAMBIA", badge="REPORTED",
         head="Barrow leads at 49.90%",
         body="President Barrow has 164,694 votes, 49.90%, with 64.15% counted by 10:00 GMT. Voting was Saturday.",
         tag="BARROW LEADS 50%", src="IEC"),
    dict(place="AUSTRALIA", badge="REPORTED",
         head="Meta cuts 1,536,000 under-16 accounts",
         body="Meta says it barred 1,536,000 under-16 accounts in the ban's first year.",
         tag="1,536,000 ACCOUNTS CUT", src="Meta"),
    dict(place="WALL STREET", badge="OFFICIAL",
         head="US stocks go 23 hours a day",
         body="Five exchanges open overnight trading at 9 p.m. ET Sunday; shares trade 23 hours a day.",
         tag="23 HOURS, 5 DAYS", src="NYSE"),
    dict(place="ENGLISH CHANNEL", badge="CONFIRMED",
         head="Three migrants dead in two days",
         body="Two men found dead after a small-boat crossing attempt, a day after a child died, police say.",
         tag="3 DEAD IN 2 DAYS", src="Police"),
    dict(place="JERUSALEM", badge="REPORTED",
         head="Eisenkot faces midnight deadline",
         body="Eisenkot has until midnight Sunday to say he has formed a government — or ask for 14 more days.",
         tag="MIDNIGHT DEADLINE", src="NYT"),
    dict(place="RIYADH", badge="REPORTED",
         head="Two Houthi drones downed",
         body="Saudi defences intercept two Houthi drones bound for Riyadh on Sunday, a day after the tower threat.",
         tag="2 DRONES DOWNED", src="Arab News"),
    dict(place="LONDON", badge="REPORTED",
         head="Spy chief: wars are merging",
         body="The UK spy chief says global conflicts are merging and harder to end; 600,000+ Russian troops killed.",
         tag="600,000+ KILLED", src="NYT"),
    dict(place="WASHINGTON", badge="REPORTED",
         head="CIA chief: no end this winter",
         body="CIA Director John Ratcliffe says the Ukraine war is unlikely to end this winter: a strategic stalemate.",
         tag="NO END THIS WINTER", src="CIA"),
    dict(place="UKRAINE", badge="REPORTED",
         head="Overnight strikes kill nine",
         body="Russia fires 127 drones at Ukraine overnight; nine killed in strikes on its cities. Kyiv says.",
         tag="9 KILLED OVERNIGHT", src="Kyiv"),
]

NUMBERS = [
    ("1,536,000", "UNDER-16 ACCOUNTS CUT"),
    ("164,694", "BARROW VOTES, 49.90%"),
    ("600,000+", "RUSSIAN TROOPS KILLED"),
    ("127", "DRONES FIRED OVERNIGHT"),
    ("23", "TRADING HOURS A DAY"),
    ("8", "HOSTAGES KILLED, REKO DIQ"),
]

TIMELINE = [
    ("00:51 UTC", "Houthi drones shot down"),
    ("07:54 UTC", "IDF: Hamas chief killed"),
    ("10:00 UTC", "Gambia: Barrow 49.90%"),
    ("14:00 UTC", "Chess Game 10 begins"),
    ("22:00 UTC", "Eisenkot deadline (sched.)"),
]

BRIEFS = [
    ("F-16", "US probes friendly-fire claim after an F-16 went down Fri 4 Dec near Hormuz; pilot rescued.", "Reuters"),
    ("GAZA FLOODS", "Storms flood 12 displacement camps overnight; a five-year-old boy killed. Sat 5 Dec.", "Reuters"),
    ("FUJIAN FIRE", "Tunnel fire kills 26; blaze began 11:50 pm Fri 4 Dec; toll Sat 5 Dec.", "Reuters"),
    ("UKRAINE", "12 killed as Russia strikes Kyiv and the Kaniv dam; 25 missiles, 123 drones. Sat 5 Dec.", "Reuters"),
    ("FORT HOOD", "Army executes Nidal Hasan by firing squad, 1:17 pm CT; first US execution since 1961. Sat 5 Dec.", "AP"),
    ("BITCOIN", "Bitcoin falls below $42,000 after Friday's slide to $41,399. Sat 5 Dec.", "Reuters"),
    ("CHESS", "World title Game 10 under way Sunday in Geneva; Sindarov leads Gukesh 5.5–3.5.", "FIDE"),
    ("F1", "Abu Dhabi GP finale under way Sunday; Hadjar took his maiden pole in Saturday qualifying. Sat 5 Dec.", "Reuters"),
    ("TARIFFS", "Trump warns firms not building in the US could face 300% tariffs. Fri 4 Dec.", "Reuters"),
    ("NVIDIA", "Nvidia delays its 10-Q over internal control lapses; shares fell 7.8%. Fri 4 Dec.", "WSJ"),
    ("FARASAN", "Houthis hit a floating pier at Farasan Port with a missile on Saturday. Sat 5 Dec.", "Reuters"),
    ("GERMANY", "Orders emergency IRIS-T missile deliveries to Ukraine from military stockpiles. Sat 5 Dec.", "Reuters"),
    ("PAPUA", "Unrest death toll reaches 62 in Indonesia. Sat 5 Dec.", "Reuters"),
    ("SPACE WEAPON", "China tested a satellite-fired weapon in late October. Reported Sat 5 Dec.", "Reuters"),
    ("BOLTON", "John Bolton sentenced to six months for unlawfully retaining classified information. Fri 4 Dec.", "AP"),
    ("EBOLA", "6,025 dead, 12,254 infected in DR Congo, worst outbreak on record. Sat 5 Dec.", "DR Congo govt"),
    ("BUFFETT", "Warren Buffett, dead at 96 on 1 Dec, buried Thu 3 Dec in a small family ceremony in Omaha.", "AP"),
    ("PERMITTING", "Trump signs the American Affordability and Jobs Act, the permitting overhaul. Thu 3 Dec.", "AP"),
    ("EPSTEIN BILL", "Epstein Files Transparency Act II: House 419-4 on 1 Dec; Senate by voice vote 2 Dec.", "AP"),
    ("SHUTDOWN", "Congress works on a funding deal five days before the 11 Dec shutdown deadline.", "Reuters"),
    ("SENEGAL", "Faye visits Bargny families after the boat tragedy; 224 dead or missing. Sat 5 Dec.", "Govt"),
    ("RIYADH THREAT", "Houthis threaten Al Faisaliah Tower, Aramco HQ if the coalition strikes Sanaa. Sat 5 Dec.", "AFP"),
    ("VISAS", "France to halve tourist visas for Russians 2023–2027, Barrot says. Sat 5 Dec.", "France 24"),
]

# Map pin spots: fraction across the map band, and lane 0 (upper) / 1 (lower).
# Neighbouring pins in the Middle East cluster sit on alternating lanes.
PIN_SPOTS = [
    (0.545, 0), (0.648, 0), (0.618, 1), (0.185, 0), (0.425, 0),
    (0.860, 1), (0.215, 1), (0.465, 1), (0.568, 1), (0.592, 0),
    (0.458, 0), (0.228, 0), (0.520, 1),
]

LEFT_OUT = ("Fujian fire 11:50 pm Fri 4 Dec, toll Sat 5 Dec • F-16 down Fri 4 Dec • "
            "Ukraine 12 killed Sat 5 Dec • Hasan execution Sat 5 Dec • Gaza floods "
            "Sat 5 Dec • Bitcoin $41,399 Sat 5 Dec • Trump tariffs Fri 4 Dec • "
            "Nvidia 10-Q Fri 4 Dec • Bolton sentence Fri 4 Dec • China weapon test "
            "late Oct, reported 5 Dec • Papua toll 62 Sat 5 Dec • Ebola figures "
            "Sat 5 Dec • Buffett buried Thu 3 Dec • Permitting signed Thu 3 Dec • "
            "Epstein bill, Senate 2 Dec • Farasan strike Sat 5 Dec • Senegal visit "
            "Sat 5 Dec • Houthi threat Sat 5 Dec • France visas Sat 5 Dec.")


# ---------------------------------------------------------------- drawing
def draw_badge(d, x, y, text):
    fnt = f_sansb(10)
    w = fnt.getlength(text) + 12
    bg = CLAIM_BG if text == "CLAIM" else BADGE_BG
    d.rounded_rectangle([x, y, x + w, y + 16], 3, fill=bg)
    d.text((x + 6, y + 2), text, font=fnt, fill=(255, 255, 255))
    return w


def draw_disc(d, cx, cy, num, r=12):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255),
              width=2)
    fnt = f_sansb(13)
    t = str(num)
    d.text((cx - fnt.getlength(t) / 2, cy - 8), t, font=fnt,
           fill=(255, 255, 255))


def draw_lead_card(d, lead, num, x, y, w, h, big=False):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=INK, width=2)
    pad = 7
    pic_w = 148 if big else 100
    pic_h = h - 2 * pad
    SCENES[num - 1](d, x + pad, y + pad, pic_w, pic_h)
    tx = x + pad + pic_w + 9
    tw = x + w - 7 - tx
    draw_badge(d, x + w - 7 - (f_sansb(10).getlength(lead["badge"]) + 12),
               y + 5, lead["badge"])
    badge_w = f_sansb(10).getlength(lead["badge"]) + 12
    place_room = (x + w - 7 - badge_w - 6) - tx
    place_f = f_sansb(12 if big else 11)
    while place_f.getlength(lead["place"]) > place_room and place_f.size > 8:
        place_f = f_sansb(place_f.size - 1)
    d.text((tx, y + 5), lead["place"], font=place_f, fill=RED)
    hy = y + 19
    head_f = f_title(19 if big else 15)
    _, hlines = fit_text(d, lead["head"], tx, hy, tw, head_f, INK, 20 if big else 15.5,
                         max_lines=2)
    hy += (20 if big else 15.5) * len(hlines) + 1
    body_f = f_sans(13 if big else 11)
    fit_text(d, lead["body"], tx, hy, tw, body_f, INK, 15 if big else 10.5,
             max_lines=2 if big else 3)
    tag_y = y + h - 12
    tag_f = f_sansb(12 if big else 10)
    d.text((tx, tag_y), lead["tag"], font=tag_f, fill=RED)
    src_f = f_sans(10)
    sx = tx + tag_f.getlength(lead["tag"]) + 7
    d.text((sx, tag_y + 1), "· " + lead["src"], font=src_f, fill=GREY)
    draw_disc(d, x + 2, y + 2, num, r=13 if big else 12)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=INK, width=2)
    blobs = [
        [(0.03, 0.15), (0.10, 0.08), (0.20, 0.10), (0.24, 0.28), (0.19, 0.55),
         (0.13, 0.62), (0.08, 0.45), (0.04, 0.30)],
        [(0.20, 0.62), (0.26, 0.58), (0.30, 0.68), (0.27, 0.92), (0.22, 0.88)],
        [(0.44, 0.12), (0.52, 0.08), (0.56, 0.22), (0.50, 0.30), (0.45, 0.26)],
        [(0.44, 0.38), (0.52, 0.34), (0.56, 0.50), (0.53, 0.78), (0.48, 0.86),
         (0.45, 0.60)],
        [(0.56, 0.10), (0.72, 0.06), (0.86, 0.16), (0.84, 0.42), (0.74, 0.55),
         (0.66, 0.40), (0.58, 0.28)],
        [(0.83, 0.68), (0.90, 0.64), (0.93, 0.76), (0.87, 0.82), (0.83, 0.76)],
    ]
    for blob in blobs:
        pts = [(x + fx * w, y + fy * h) for fx, fy in blob]
        d.polygon(pts, fill=LAND, outline=(150, 130, 95))
    for i, (fx, lane) in enumerate(PIN_SPOTS, start=1):
        px = x + fx * w
        py = y + (h * 0.32 if lane == 0 else h * 0.70)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=2)
        fnt = f_sansb(8)
        t = str(i)
        d.text((px - fnt.getlength(t) / 2, py - 6), t, font=fnt,
               fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=3)
    m = 14

    # ---- masthead (rule at y=88)
    d.text((W - m - f_sans(12).getlength("36 STORIES  •  13 LEADS  •  23 BRIEFS"),
            12), "36 STORIES  •  13 LEADS  •  23 BRIEFS", font=f_sans(12),
           fill=GREY)
    d.text((m, 8), "THE WORLD IN ONE DAY", font=f_title(54), fill=INK)
    d.text((m, 64), "SUNDAY  •  6 DECEMBER 2026", font=f_sansb(26), fill=RED)
    note = "Every lead happened or was first reported on 6 December 2026."
    d.text((W - m - f_sans(11).getlength(note), 72), note, font=f_sans(11),
           fill=GREY)
    d.line([m, 88, W - m, 88], fill=INK, width=2)

    # ---- by-the-numbers strip (94..124)
    y = 94
    cell_w = (W - 2 * m) // 6
    for i, (big, small) in enumerate(NUMBERS):
        cx = m + i * cell_w
        d.rectangle([cx, y, cx + cell_w - 4, y + 30], outline=INK, width=1)
        d.text((cx + 6, y + 2), big, font=f_sansb(16), fill=RED)
        d.text((cx + 6, y + 19), small, font=f_sansb(8), fill=INK)

    # ---- lead 1, full width (130..219)
    draw_lead_card(d, LEADS[0], 1, m, 130, W - 2 * m, 89, big=True)

    # ---- leads 2..13 in rows of three (226, 328, 430, 532; h 98)
    card_w = (W - 2 * m - 12) // 3
    for row in range(4):
        ry = 226 + row * 102
        for col in range(3):
            idx = 1 + row * 3 + col
            cx = m + col * (card_w + 6)
            draw_lead_card(d, LEADS[idx], idx + 1, cx, ry, card_w, 98)

    # ---- map (label 636, band 652..683)
    y = 636
    d.text((m, y), "WHERE IT HAPPENED — 13 LEADS, NUMBERED TO MATCH",
           font=f_sansb(11), fill=INK)
    draw_map(d, m, 652, W - 2 * m, 31)

    # ---- UTC timeline (label 688, line 720, ends 737)
    y = 688
    d.text((m, y), "THE DAY IN UTC — 6 DECEMBER", font=f_sansb(11), fill=INK)
    tl_y = 720
    d.line([m, tl_y, W - m, tl_y], fill=INK, width=2)
    for i, (when, what) in enumerate(TIMELINE):
        fx = 0.04 + i * 0.23
        px = m + fx * (W - 2 * m)
        d.ellipse([px - 4, tl_y - 4, px + 4, tl_y + 4], fill=RED)
        wf = f_sansb(10)
        tx0 = max(m, min(px - wf.getlength(when) / 2, W - m - wf.getlength(when)))
        d.text((tx0, tl_y - 20), when, font=wf, fill=RED)
        bf = f_sans(10)
        dx = max(m, min(px - bf.getlength(what) / 2, W - m - bf.getlength(what)))
        d.text((dx, tl_y + 7), what, font=bf, fill=INK)

    # ---- briefs (label 741, body 759..943)
    y = 741
    d.text((m, y), "THE REST OF THE DAY — 23 BRIEFS", font=f_sansb(11),
           fill=INK)
    y = 759
    col_w = (W - 2 * m - 16) // 3
    cols = [BRIEFS[0:8], BRIEFS[8:16], BRIEFS[16:23]]
    for ci, col in enumerate(cols):
        bx = m + ci * (col_w + 8)
        by = y
        for kick, text, src in col:
            head_f = f_sansb(9)
            body_f = f_sans(9)
            d.text((bx, by), kick + " —", font=head_f, fill=RED)
            kw = head_f.getlength(kick + " — ")
            rest = text + " — " + src
            lines = split_lines(rest, body_f, col_w - kw)
            d.text((bx + kw, by), lines[0] if lines else "", font=body_f,
                   fill=INK)
            by += 10.5
            for ln in lines[1:3]:
                d.text((bx, by), ln, font=body_f, fill=INK)
                by += 10.5
            by += 2

    # ---- date check (945..1010)
    y = 945
    d.rectangle([m, y, W - m, H - 14], fill=(250, 246, 236), outline=INK,
                width=2)
    d.text((m + 8, y + 5), "DATE CHECK", font=f_sansb(12), fill=RED)
    d.text((m + 8 + f_sansb(12).getlength("DATE CHECK  "), y + 5),
           "Every lead happened or was first reported on Sunday 6 December 2026.",
           font=f_sansb(11), fill=INK)
    fit_text(d, "LEFT OUT — not 6 Dec: " + LEFT_OUT, m + 8, y + 21,
             W - 2 * m - 16, f_sans(9), INK, 11, max_lines=3)
    img.save(OUT, optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    render()
