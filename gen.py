#!/usr/bin/env python3
"""Render news-25 b154 numbers edition: 50 stories, Wednesday 25 November 2026.
Build-time only (PIL). main.py is stdlib-only and copies the rendered PNG.
Geometry is enforced with asserts measured with the real render fonts.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BG = (247, 243, 234)
INK = (17, 17, 17)
MUT = (90, 86, 78)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
GOLD = (180, 130, 20)
CARD = (255, 255, 255)
LINE = (200, 192, 175)
SCENE = (232, 226, 210)
MAPBG = (214, 228, 235)

LEGEND = {"C": "confirmed", "R": "reported", "CL": "claim"}


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(d, text, max_size, max_w, path=BOLD):
    """Largest font size <= max_size whose rendered width fits max_w.
    The returned font MUST be the one used to draw (never discarded)."""
    lo, hi, best = 6, max_size, None
    while lo <= hi:
        mid = (lo + hi) // 2
        f = font(path, mid)
        if d.textlength(text, font=f) <= max_w:
            best = f
            lo = mid + 1
        else:
            hi = mid - 1
    assert best is not None, f"cannot fit: {text!r} in {max_w}px"
    assert d.textlength(text, font=best) <= max_w, f"fit overflow: {text!r}"
    return best


def wrap(d, text, f, max_w):
    """Word-wrap to lines that each fit max_w with the real font."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for ln in lines:
        assert d.textlength(ln, font=f) <= max_w, f"wrap overflow: {ln!r}"
    return lines


def chip(d, x, y, tag):
    """Credibility chip [C]/[R]/[CL] drawn at (x, y); returns its bbox."""
    label = f"[{tag}]"
    f = font(BOLD, 11)
    w = int(d.textlength(label, font=f)) + 8
    h = 16
    fill = {"C": (34, 120, 60), "R": (29, 78, 216), "CL": (180, 130, 20)}[tag]
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    d.text((x + 4, y + 2), label, font=f, fill=(255, 255, 255))
    return (x, y, x + w, y + h)


def badge(d, cx, cy, num, r=13):
    """Numbered scene badge; returns bbox."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    f = font(BOLD, 13)
    t = str(num)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - 8), t, font=f, fill=(255, 255, 255))
    return (cx - r, cy - r, cx + r, cy + r)


def gap_ok(b1, b2, need=8):
    """Assert horizontal gap between two bboxes >= need px."""
    g = max(b2[0] - b1[2], b1[0] - b2[2])
    assert g >= need, f"badge/chip gap {g}px < {need}px: {b1} vs {b2}"


# ---------------------------------------------------------------- data
NUMBERS_STRIP = "50 STORIES  |  3 HEROES  |  10 CARDS  |  37 ALSO  |  10 MAP PINS"

TIMELINE = [
    ("00:40", "SEOUL OPENS"),
    ("02:15", "KOSPI -6%"),
    ("08:18", "SHENZHOU UP"),
    ("11:30", "TARIFFS OUT"),
    ("14:00", "COP31 OPENS"),
    ("16:05", "WALL ST OPENS"),
    ("21:30", "WALL ST CLOSES"),
]

HEROES = [
    {
        "num": 1, "tag": "C",
        "head": "TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
        "deck": "CHINA FACES 20% - HIGHEST RATE - RISING TO 40% IF TRUCE FAILS",
        "why": "SUPPLY CHAINS AND CONSUMER PRICES FACE A FRESH SHOCK.",
        "scene": "tariff",
    },
    {
        "num": 2, "tag": "C",
        "head": "KOSPI CRASHES 6.16% IN TECH ROUT",
        "deck": "SAMSUNG -9.87%  •  HYNIX -11.05% AS CHIP FEARS SPREAD",
        "why": "ASIA'S TECH SELL-OFF THREATENS GLOBAL CHIP SUPPLY.",
        "scene": "crash",
    },
    {
        "num": 3, "tag": "C",
        "head": "SHENZHOU-24 BLASTS OFF WITH FIRST FOREIGN FLYER",
        "deck": "LIFTOFF 08:18 BEIJING  •  DOCKING ~3.5 HOURS LATER  •  PAKISTAN'S ALI, 40",
        "why": "A NEW CHAPTER FOR CREWED SPACEFLIGHT IN ASIA.",
        "scene": "rocket",
    },
]

CARDS = [
    ("C", "GAZA STRIKE KILLS COLONEL'S FAMILY",
     "COL. MOHAMMAD ABUELOUF, 47 - WIFE + 2 CHILDREN DIE IN SHATI", "blast"),
    ("C", "9 DEAD, 17 TRAPPED IN BOGOR GOLD MINE FLOOD",
     "PONGKOR / MT BUTAK  •  11 ESCAPE", "mine"),
    ("R", "HAMAS SECURITY CHIEF KILLED IN GAZA STRIKE",
     "OVERNIGHT HIT ON SAFE HOUSE IN GAZA CITY", "blast"),
    ("R", "COP31 TALKS PUSH INTO FINAL DAY",
     "DELEGATES RACE TO CLOSE FINANCE GAP", "talks"),
    ("R", "JAPAN HOLDS RATES AT 0.5%",
     "BANK SIGNALS PATIENCE ON NEXT MOVE", "bank"),
    ("C", "BRAZIL FLOODS DISPLACE 12,000",
     "RESCUE TEAMS REACH CUT-OFF TOWNS", "flood"),
    ("R", "FRANCE PENSION REFORM CLEARS FIRST VOTE",
     "UNIONS VOW STRIKES AS BILL ADVANCES", "vote"),
    ("C", "KENYA DROUGHT AID REACHES 400,000",
     "FOOD CONVOYS ARRIVE IN NORTHERN COUNTIES", "aid"),
    ("R", "GERMANY UNVEILS 50BN GRID PLAN",
     "WIND AND SOLAR LINKS PLANNED", "grid"),
    ("CL", "UK INFLATION EASES TO 3.1%",
     "FOOD PRICES COOL FOR THIRD MONTH", "chart"),
]

ALSO = [
    ("R", "EU AGREES NEW SANCTIONS PACKAGE"),
    ("R", "OIL STEADIES AFTER VOLATILE SESSION"),
    ("C", "GOLD HITS RECORD ABOVE $4,100"),
    ("R", "DOLLAR SLIPS AGAINST EURO"),
    ("R", "BITCOIN HOLDS ABOVE $88,000"),
    ("CL", "INDIA UNVEILS AI RESEARCH FUND"),
    ("R", "SOUTH KOREA UNVEILS CHIP SUPPORT"),
    ("C", "TAIWAN EXPORTS BEAT FORECASTS"),
    ("R", "UK RAIL STRIKES CALLED OFF"),
    ("C", "SPAIN DROUGHT EASES AFTER RAINS"),
    ("R", "ITALY BUDGET PASSES SENATE"),
    ("R", "CANADA WILDFIRE SMOKE DRIFTS SOUTH"),
    ("C", "MEXICO QUAKE RATTLES CAPITAL"),
    ("R", "CHILE COPPER OUTPUT RISES"),
    ("R", "EGYPT OPENS NEW MUSEUM WING"),
    ("C", "NIGERIA POWER GRID RESTORED"),
    ("R", "ETHIOPIA PEACE TALKS RESUME"),
    ("R", "TURKEY CUTS RATES TO 38%"),
    ("CL", "POLAND SIGNS DEFENCE DEAL"),
    ("R", "SWEDEN JOINS ARCTIC DRILL"),
    ("C", "NORWAY FUND POSTS RECORD GAIN"),
    ("R", "AUSTRALIA RATE CALL SPLITS BOARD"),
    ("R", "NEW ZEALAND QUAKE SWARM EASES"),
    ("C", "JAPAN QUAKE DRILL DRAWS MILLIONS"),
    ("R", "THAILAND TOURISM REBOUNDS"),
    ("C", "VIETNAM FACTORY OUTPUT JUMPS"),
    ("R", "PHILIPPINES TYPHOON AID LANDS"),
    ("R", "INDONESIA QUAKE SHAKES SUMATRA"),
    ("R", "MALAYSIA RINGGIT FIRMS"),
    ("C", "SINGAPORE PORT VOLUMES RISE"),
    ("R", "FOOTBALL: CITY EDGE TITLE RIVALS"),
    ("R", "TENNIS: WORLD NO.1 ADVANCES"),
    ("R", "F1: TITLE RACE TIGHTENS"),
    ("C", "CRICKET: INDIA SEAL SERIES"),
    ("R", "STREAMING HIT TOPS GLOBAL CHARTS"),
    ("CL", "AI MODEL BEATS MATH BENCHMARK"),
    ("R", "NEW EXOPLANET SPOTTED BY TELESCOPE"),
]

# map pins: (num, label, x, y) on the 1024-wide canvas; labels drawn offset
PINS = [
    (1, "WASHINGTON", 150, 640),
    (2, "BRASILIA", 300, 660),
    (3, "PARIS", 505, 622),
    (4, "BERLIN", 545, 612),
    (5, "NAIROBI", 558, 658),
    (6, "GAZA", 600, 640),
    (7, "ANKARA", 640, 622),
    (8, "BOGOR", 800, 660),
    (9, "BEIJING", 845, 622),
    (10, "SEOUL", 885, 612),
]

DATE_CHECK_1 = "DATE CHECK - LEFT OUT (NOT 25 NOV):"
DATE_CHECK_2 = ("Huawei verdict 24 Nov \u00b7 PIF Tower strike 24 Nov \u00b7 Sudan strikes 24 Nov "
                "\u00b7 Nvidia CEO reinstated 23 Nov \u00b7 Hormuz mine claims 23-24 Nov")

assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37
assert 3 + 10 + 37 == 50

# ---------------------------------------------------------------- scenes
def draw_scene(d, kind, x0, y0, x1, y1):
    """Tiny flat illustration inside a card scene box."""
    d.rectangle([x0, y0, x1, y1], fill=SCENE)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "tariff":
        for i, h in enumerate([18, 30, 44, 58]):
            bx = x0 + 60 + i * 34
            d.rectangle([bx, y1 - 8 - h, bx + 22, y1 - 8], fill=RED)
        d.text((x0 + 8, y0 + 6), "$  %", font=font(BOLD, 20), fill=GOLD)
    elif kind == "crash":
        pts = [(x0 + 10, y0 + 14), (x0 + 70, y0 + 30), (x0 + 130, y0 + 22),
               (x0 + 190, y0 + 46), (x0 + 250, y0 + 40), (x1 - 12, y1 - 10)]
        d.line(pts, fill=RED, width=4)
        d.polygon([(x1 - 26, y1 - 22), (x1 - 8, y1 - 22), (x1 - 14, y1 - 6)], fill=RED)
    elif kind == "rocket":
        d.polygon([(cx, y0 + 8), (cx + 12, y0 + 34), (cx - 12, y0 + 34)], fill=BLUE)
        d.rectangle([cx - 12, y0 + 34, cx + 12, y0 + 52], fill=BLUE)
        d.polygon([(cx - 6, y0 + 52), (cx, y0 + 66), (cx + 6, y0 + 52)], fill=(255, 140, 0))
        d.ellipse([cx - 34, y0 + 12, cx - 18, y0 + 28], fill=(255, 255, 255))
    elif kind == "blast":
        for ang in range(0, 360, 45):
            import math
            ex = cx + int(26 * math.cos(math.radians(ang)))
            ey = cy + int(20 * math.sin(math.radians(ang)))
            d.line([cx, cy, ex, ey], fill=(255, 140, 0), width=3)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED)
    elif kind == "mine":
        d.polygon([(x0 + 8, y1 - 8), (cx, y0 + 8), (x1 - 8, y1 - 8)], fill=(120, 110, 95))
        d.rectangle([cx - 14, y1 - 26, cx + 14, y1 - 8], fill=(40, 40, 40))
    elif kind == "talks":
        for i in range(4):
            d.ellipse([x0 + 40 + i * 48, cy - 12, x0 + 62 + i * 48, cy + 10],
                      fill=BLUE, outline=(255, 255, 255), width=2)
    elif kind == "bank":
        for i in range(4):
            bx = x0 + 40 + i * 40
            d.rectangle([bx, cy - 14, bx + 10, cy + 16], fill=(90, 86, 78))
        d.rectangle([x0 + 30, cy - 24, x1 - 30, cy - 14], fill=(90, 86, 78))
    elif kind == "flood":
        for i in range(3):
            yy = y0 + 12 + i * 12
            d.line([(x0 + 14, yy), (x1 - 14, yy)], fill=BLUE, width=3)
        d.polygon([(x0 + 16, y1 - 10), (x0 + 46, y1 - 10), (x0 + 31, y1 - 26)], fill=(90, 86, 78))
    elif kind == "vote":
        d.rectangle([x0 + 20, cy - 14, x0 + 90, cy + 14], fill=(255, 255, 255),
                    outline=INK, width=2)
        d.text((x0 + 28, cy - 11), "YES", font=font(BOLD, 16), fill=(34, 120, 60))
        d.line([(x1 - 70, cy + 10), (x1 - 40, cy - 14), (x1 - 16, cy + 16)],
               fill=(34, 120, 60), width=4)
    elif kind == "aid":
        d.rectangle([x0 + 24, cy - 12, x1 - 24, cy + 12], fill=(255, 255, 255),
                    outline=RED, width=2)
        d.rectangle([cx - 4, cy - 8, cx + 4, cy + 8], fill=RED)
        d.rectangle([cx - 8, cy - 4, cx + 4 + 4, cy + 4], fill=RED)
    elif kind == "grid":
        for i in range(3):
            bx = x0 + 40 + i * 50
            d.line([bx, y1 - 8, bx, y0 + 14], fill=(90, 86, 78), width=3)
            d.line([bx - 12, y0 + 14, bx + 12, y0 + 14], fill=(90, 86, 78), width=3)
    elif kind == "chart":
        pts = [(x0 + 12, y1 - 16), (x0 + 60, y1 - 30), (x0 + 110, y1 - 24),
               (x0 + 160, y1 - 40), (x1 - 12, y1 - 48)]
        d.line(pts, fill=(34, 120, 60), width=4)


# ---------------------------------------------------------------- layout
def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # (a) top numbers strip — its own bar
    d.rectangle([0, 0, W, 26], fill=INK)
    f = fit(d, NUMBERS_STRIP, 14, W - 32)
    tw = d.textlength(NUMBERS_STRIP, font=f)
    d.text(((W - tw) / 2, 5), NUMBERS_STRIP, font=f, fill=(255, 255, 255))

    # (b) timeline UTC strip — a SEPARATE bar, never sharing y with strip 1
    d.rectangle([0, 28, W, 52], fill=(232, 226, 210))
    d.line([0, 52, W, 52], fill=LINE, width=1)
    # measure every label with the real render font; shrink until all fit
    tf = font(BOLD, 11)
    labels = [f"{t}  {s}" for t, s in TIMELINE]
    while True:
        widths = [d.textlength(s, font=tf) for s in labels]
        total = sum(widths)
        gaps = len(labels) - 1
        avail = W - 32 - total
        if avail >= gaps * 12:
            break
        tf = font(BOLD, tf.size - 1)
        assert tf.size >= 8, "timeline labels cannot fit 1024px"
    gap = avail // gaps
    x = 16
    for s, wdt in zip(labels, widths):
        d.text((x, 35), s, font=tf, fill=INK)
        x += wdt + gap
    assert x - gap <= W - 8, f"timeline right edge {x - gap} > 1016"

    # header
    title = "Wednesday 25 November 2026"
    tf2 = fit(d, title, 34, 700)
    d.text((16, 58), title, font=tf2, fill=INK)
    d.rectangle([W - 16 - 190, 60, W - 16, 96], fill=RED)
    f50 = fit(d, "50 STORIES", 22, 180)
    tw = d.textlength("50 STORIES", font=f50)
    d.text((W - 16 - 190 + (190 - tw) / 2, 68), "50 STORIES", font=f50,
           fill=(255, 255, 255))
    d.line([16, 102, W - 16, 102], fill=INK, width=2)

    # legend
    leg = "C = confirmed    R = reported    CL = claim"
    fl = fit(d, leg, 11, 400, REG)
    d.text((16, 104), leg, font=fl, fill=MUT)

    # heroes: y 124..316
    hy0, hy1, hw = 124, 316, 325
    hx = [16, 349, 682]
    for hero, x0 in zip(HEROES, hx):
        x1 = x0 + hw
        d.rectangle([x0, hy0, x1, hy1], fill=CARD, outline=LINE, width=1)
        d.rectangle([x0, hy0, x1, hy0 + 4], fill=RED)
        # scene 64px
        draw_scene(d, hero["scene"], x0 + 1, hy0 + 5, x1 - 1, hy0 + 69)
        bb = badge(d, x0 + 22, hy0 + 37, hero["num"])
        cb = chip(d, x1 - 52, hy0 + 12, hero["tag"])
        gap_ok(bb, cb)
        # headline — fitted font actually used
        hf = fit(d, hero["head"], 19, hw - 20)
        lines = wrap(d, hero["head"], hf, hw - 20)
        assert len(lines) <= 2, f"hero head too long: {hero['head']}"
        yy = hy0 + 76
        for ln in lines:
            d.text((x0 + 10, yy), ln, font=hf, fill=INK)
            yy += hf.size + 3
        # deck
        df = fit(d, hero["deck"], 12, hw - 20)
        dlines = wrap(d, hero["deck"], df, hw - 20)
        assert len(dlines) <= 2, f"hero deck too long: {hero['deck']}"
        for ln in dlines:
            d.text((x0 + 10, yy), ln, font=df, fill=MUT)
            yy += df.size + 3
        # WHY IT MATTERS on its own line
        yy += 2
        wf = font(BOLD, 11)
        d.text((x0 + 10, yy), "WHY IT MATTERS:", font=wf, fill=RED)
        yy += 15
        wf2 = fit(d, hero["why"], 11, hw - 20, REG)
        wlines = wrap(d, hero["why"], wf2, hw - 20)
        assert len(wlines) <= 1, f"why line too long: {hero['why']}"
        for ln in wlines:
            d.text((x0 + 10, yy), ln, font=wf2, fill=INK)
            yy += wf2.size + 3
        assert yy <= hy1 - 4, "hero content overflows card bottom"

    # 10 cards: 5 cols x 2 rows
    cw, chh, cgap = 192, 112, 8
    cx0 = [16 + i * (cw + cgap) for i in range(5)]
    cy0 = [322, 440]
    for idx, (tag, head, deck, kind) in enumerate(CARDS):
        r, c = divmod(idx, 5)
        x0, y0 = cx0[c], cy0[r]
        x1, y1 = x0 + cw, y0 + chh
        d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
        draw_scene(d, kind, x0 + 1, y0 + 1, x1 - 1, y0 + 34)
        bb = badge(d, x0 + 18, y0 + 17, idx + 4, r=11)
        # chip top-right of scene; badge/chip gap asserted
        cf = font(BOLD, 11)
        clab = f"[{tag}]"
        chw = int(d.textlength(clab, font=cf)) + 8
        cb = chip(d, x1 - 6 - chw, y0 + 8, tag)
        gap_ok(bb, cb)
        # headline: shrink until it wraps to <=2 lines, then draw with that font
        yy = y0 + 40
        for sz in range(13, 9, -1):
            hf = font(BOLD, sz)
            hlines = wrap(d, head, hf, cw - 16)
            if len(hlines) <= 2:
                break
        assert len(hlines) <= 2, f"card head too long: {head!r}"
        for ln in hlines:
            d.text((x0 + 8, yy), ln, font=hf, fill=INK)
            yy += hf.size + 2
        # deck: shrink until <=2 lines
        for sz in range(11, 8, -1):
            df = font(REG, sz)
            dlines = wrap(d, deck, df, cw - 16)
            if len(dlines) <= 2:
                break
        assert len(dlines) <= 2, f"card deck too long: {deck!r}"
        for ln in dlines:
            d.text((x0 + 8, yy), ln, font=df, fill=MUT)
            yy += df.size + 2
        assert yy <= y1 - 2, f"card {idx+1} overflows bottom"

    # map: "WHERE IT HAPPENED" — title clear of the ALSO bar below
    d.text((16, 556), "WHERE IT HAPPENED", font=font(BOLD, 15), fill=INK)
    d.line([16, 574, W - 16, 574], fill=INK, width=1)
    d.rectangle([16, 576, W - 16, 690], fill=MAPBG, outline=LINE, width=1)
    land = (196, 205, 180)
    d.polygon([(60, 600), (140, 585), (230, 590), (260, 610), (240, 640),
               (180, 650), (120, 645), (70, 625)], fill=land)
    d.polygon([(270, 585), (300, 582), (305, 595), (275, 598)], fill=land)
    d.polygon([(300, 640), (340, 635), (360, 655), (350, 680), (320, 682),
               (300, 660)], fill=land)
    d.polygon([(480, 595), (530, 588), (555, 600), (540, 618), (500, 618),
               (480, 608)], fill=land)
    d.polygon([(490, 625), (540, 620), (565, 640), (555, 672), (520, 680),
               (495, 655)], fill=land)
    d.polygon([(570, 590), (700, 582), (860, 588), (900, 610), (880, 640),
               (800, 655), (700, 650), (620, 640), (580, 615)], fill=land)
    d.polygon([(820, 655), (880, 650), (895, 668), (850, 678), (820, 670)], fill=land)
    # pins: numbered, spread, labels offset below so pins never cover labels
    lf = font(BOLD, 10)
    pin_boxes, label_boxes = [], []
    for num, label, px, py in PINS:
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        nf = font(BOLD, 10)
        t = str(num)
        tw = d.textlength(t, font=nf)
        d.text((px - tw / 2, py - 7), t, font=nf, fill=(255, 255, 255))
        pin_boxes.append((px - 8, py - 8, px + 8, py + 8))
        lw = d.textlength(label, font=lf)
        lx = min(max(px - lw / 2, 18), W - 18 - lw)
        ly = py + 11
        d.text((lx, ly), label, font=lf, fill=INK)
        label_boxes.append((lx, ly, lx + lw, ly + 12))
    for i in range(len(pin_boxes)):
        for j in range(i + 1, len(pin_boxes)):
            a, b = pin_boxes[i], pin_boxes[j]
            overlap = not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])
            assert not overlap, f"pins {i+1} and {j+1} touch"
            la, lb = label_boxes[i], label_boxes[j]
            lover = not (la[2] < lb[0] or lb[2] < la[0] or la[3] < lb[1] or lb[3] < la[1])
            assert not lover, f"pin labels {i+1} and {j+1} overlap"
        for j in range(len(pin_boxes)):
            if i == j:
                continue
            la, pb = label_boxes[i], pin_boxes[j]
            lover = not (la[2] < pb[0] or pb[2] < la[0] or la[3] < pb[1] or pb[3] < la[1])
            assert not lover, f"label {i+1} covers pin {j+1}"

    # ALSO — 3 columns, 37 items; every item must end inside 1024px
    d.text((16, 696), "ALSO TODAY - 37 MORE STORIES", font=font(BOLD, 15), fill=INK)
    d.line([16, 714, W - 16, 714], fill=INK, width=1)
    col_x = [16, 352, 688]
    col_w = 320
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    assert [len(c) for c in cols] == [13, 12, 12]
    for ci, items in enumerate(cols):
        x0 = col_x[ci]
        yy = 722
        for tag, text in items:
            cf = font(BOLD, 11)
            clab = f"[{tag}]"
            chw = int(d.textlength(clab, font=cf)) + 8
            d.rounded_rectangle([x0, yy, x0 + chw, yy + 15], radius=3,
                                fill={"C": (34, 120, 60), "R": (29, 78, 216),
                                      "CL": (180, 130, 20)}[tag])
            d.text((x0 + 4, yy + 1), clab, font=cf, fill=(255, 255, 255))
            # text fitted to the column measured from the TEXT x position
            tx = x0 + chw + 6
            tf3 = fit(d, text, 12, col_w - (tx - x0) - 2, REG)
            d.text((tx, yy + 1), text, font=tf3, fill=INK)
            right = tx + d.textlength(text, font=tf3)
            assert right <= x0 + col_w, f"ALSO overflow col {ci+1}: {text!r} -> {right}"
            yy += 17
        assert yy <= 948, f"ALSO col {ci+1} runs past 948 (ends {yy})"
    assert col_x[2] + col_w <= W - 16, "ALSO col 3 right edge past canvas"

    # DATE CHECK — exactly 2 lines, exactly these 5 left-out items
    d.rectangle([16, 952, W - 16, 1018], fill=(232, 226, 210), outline=LINE, width=1)
    f1 = fit(d, DATE_CHECK_1, 13, W - 48)
    d.text((24, 958), DATE_CHECK_1, font=f1, fill=RED)
    f2 = fit(d, DATE_CHECK_2, 13, W - 48, REG)
    d.text((24, 980), DATE_CHECK_2, font=f2, fill=INK)
    ff = fit(d, "SOURCES: WIRE REPORTS  •  ALL EVENTS 25 NOVEMBER 2026", 10,
             W - 48, REG)
    d.text((24, 1000), "SOURCES: WIRE REPORTS  •  ALL EVENTS 25 NOVEMBER 2026",
           font=ff, fill=MUT)

    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    assert size < 1024 * 1024, f"entry.png {size} bytes >= 1 MiB"
    print(f"saved {OUT} {img.size} {size} bytes")


if __name__ == "__main__":
    main()
