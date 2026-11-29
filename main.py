#!/usr/bin/env python3
"""THE SUNDAY WORLD - one image summing up Sunday 29 November 2026.

Pure Python standard library. Draws a 1024x1024 newspaper front page with
a hand-written 5x7 bitmap font and a hand-written PNG encoder (zlib+struct),
and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

34 stories, verified against AP / Reuters / BBC / The Hindu / The New York
Times / The Guardian / India Today / NDTV reporting dated 29 November 2026.
Every event below happened, or was first reported, on Sunday 29 November 2026.
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (168, 35, 24)
NAVY = (30, 74, 107)
GOLD = (176, 132, 30)
GRAY = (107, 101, 88)
LIGHT = (214, 205, 184)
SKY = (220, 232, 242)
SEA = (127, 179, 213)
LAND = (228, 215, 178)
LANDLINE = (154, 138, 95)
GREEN = (96, 140, 82)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits. Uppercase only; text is uppercased.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_text(text, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        self.fill_rect(x0, y, x1 - x0 + 1, 1, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        self.fill_rect(x, y0, 1, y1 - y0 + 1, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def ring(self, cx, cy, r, color):
        steps = max(24, int(2 * math.pi * r))
        for i in range(steps):
            a = 2 * math.pi * i / steps
            self.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), color)

    def polygon(self, pts, color):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(xs[j]), int(xs[j + 1]), y, color)

    def outline_polygon(self, pts, color):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + [pts[0]]):
            self.line(x0, y0, x1, y1, color)

    def char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch.upper(), BLANK)
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    self.fill_rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        for ch in s:
            self.char(ch, x, y, scale, color)
            x += 6 * scale

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def text_right(self, s, x1, y, scale, color):
        self.text(s, x1 - text_width(s, scale), y, scale, color)

    def paragraph(self, s, x, y, max_w, scale, color, pitch):
        lines = wrap_text(s, max_w, scale)
        for ln in lines:
            self.text(ln, x, y, scale, color)
            y += pitch
        return y


# ------------------------------------------------------------- world map data
# Rough continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-30, 68), (-40, 76), (-60, 76), (-68, 70)],
    # South America
    [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-55, -35), (-65, -40), (-70, -50), (-73, -53), (-75, -40),
     (-80, -20), (-80, -5)],
    # Europe
    [(-10, 36), (-5, 44), (0, 50), (5, 58), (10, 57), (18, 56), (21, 60),
     (25, 65), (30, 70), (40, 68), (45, 60), (40, 50), (30, 45), (23, 40),
     (15, 38), (10, 44), (3, 43), (-2, 37), (-9, 38)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (9, -5), (9, 4), (0, 5), (-8, 5),
     (-13, 8)],
    # Asia
    [(40, 68), (60, 70), (80, 73), (100, 77), (120, 73), (140, 72),
     (160, 70), (178, 66), (170, 60), (160, 55), (150, 60), (142, 50),
     (140, 40), (130, 35), (127, 40), (120, 30), (110, 20), (105, 10),
     (100, 5), (95, 15), (90, 22), (85, 20), (80, 10), (75, 8), (70, 20),
     (60, 25), (55, 26), (50, 30), (45, 30), (40, 35)],
    # Australia
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (147, -39),
     (150, -37), (153, -27), (146, -19), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (118, -20)],
    # Indonesia islands
    [(95, 5), (98, 3), (102, 0), (106, -6), (110, -7), (114, -8), (119, -9),
     (122, -10), (126, -9), (130, -4), (131, -1), (128, 1), (124, 1),
     (120, 0), (116, 1), (112, 3), (108, 4), (104, 2), (100, 0), (97, 4)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (141, 42), (143, 42), (145, 44), (142, 45), (140, 41), (139, 38),
     (137, 35), (134, 34), (131, 33)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (175, -40),
     (172, -43), (169, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (46, -24), (44, -25),
     (43, -21), (43, -17)],
    # Iceland
    [(-22, 64), (-18, 63), (-15, 64), (-18, 66), (-22, 66)],
]

# (number, lon, lat, badge dx, badge dy) - badge offset from the dot.
MAP_DOTS = [
    (2, -3.7, 40.4, 0, -18),      # Madrid, Spain - snap election
    (3, -118.4, 33.9, 0, 18),     # Los Angeles, USA - 5.0 quake
    (4, 71.0, 34.7, 0, -18),      # Kunar, Afghanistan - school blast
    (5, 97.0, 19.5, 18, 10),      # Moe Bye, Myanmar - wedding strike
    (6, 31.9, 51.0, 16, -12),     # Nizhyn, Ukraine - drone deaths
    (7, 56.2, 26.2, 18, 0),       # Strait of Hormuz - tankers ablaze
    (8, 34.5, 31.5, -18, 12),     # Gaza City - MSF guards killed
    (9, 121.6, 25.0, 0, -18),     # Taipei, Taiwan - KMT wins
    (10, 174.8, -41.3, -30, -12),  # Wellington, NZ - deadlock
    (11, 145.0, -37.8, -18, -20),   # Melbourne, Australia - Victoria vote
]

# (number, headline, summary) for the story grid (stories 12-20).
STORIES = [
    (12, "KMT WINS TAIWAN LOCALS",
     "Opposition takes 11 of 22 mayor and county posts to the DPP's 10. "
     "The nuclear referendum passes 62% to 38%."),
    (13, "NEW ZEALAND IN DEADLOCK",
     "Luxon's coalition is one seat short of governing. The Opportunity "
     "Party and Qiulae Wong hold the balance of power."),
    (14, "LIBERALS WIN VICTORIA",
     "Labor is routed in a landslide. The Greens call their result "
     "historic and eye opposition; One Nation hopes for 3-4 seats."),
    (15, "BLACK FRIDAY: $13.1BN",
     "US online sales hit a record, up 11.1% on last year, Adobe "
     "Analytics reports, beating forecasts despite tight budgets."),
    (16, "BIGGEST US BANK FAILURE",
     "United Fidelity of Evansville, Indiana is shut, the biggest US bank "
     "failure since 2024. First Citizens takes the deposits."),
    (17, "FCC CLEARS 1M SATELLITES",
     "Approval covers orbital AI data centres. Scientists are sceptical. "
     "Musk also pledges two SpaceX shares for every US child."),
    (18, "AIR FORCE CLOUD BREACH",
     "Reuters reports the Cloud One platform was breached. The Air Force "
     "says no mission-critical or classified systems were hit."),
    (19, "SPAIN IN DAVIS CUP FINAL",
     "Spain beat Britain 2-0 in Bologna in the Davis Cup. Jodar beat "
     "Norrie, Alcaraz beat Fery, and the final is on Sunday."),
    (20, "CHESS: FOURTH DRAW, 2-2",
     "Game 4 of the World Chess Championship ends in a fourth straight "
     "draw in Geneva. Pant passes Stokes as top WTC six-hitter."),
]

# One-line stories 21-34 for the "MORE FROM THE DAY" list.
MORE = [
    "21 NETANYAHU OFFERS RIVAL FIRST TURN AS PM IN UNITY DEAL",
    "22 PAKISTAN, TURKEY VOW TO DEFEND SAUDI ARABIA",
    "23 US PLANS NEW TARIFFS ON 14 ECONOMIES",
    "24 INDIA: DELIMITATION BILL REDRAWS 97 SEATS",
    "25 COSTA RICA BARS UN RAPPORTEUR ALBANESE",
    "26 ARGENTINA LOSES FALKLANDS OIL DRILLING BID",
    "27 UK PENSIONS HIT BY DELIBERATE CYBERATTACK",
    "28 YEMEN SHIP HIJACK ENDS WITH CREW SAFE",
    "29 GUINEA-BISSAU DELAYS PRESIDENTIAL VOTE TO 2028",
    "30 MEXICO PROTESTS OVER DEA CARTEL TIP LINES",
    "31 CANADA UPHOLDS QUEBEC RELIGIOUS-SYMBOLS BAN",
    "32 MACY'S 100TH PARADE MARCHES AT LAST",
    "33 PERU, ECUADOR DECLARE FLOOD EMERGENCIES",
    "34 BOY PULLED ALIVE FROM INDONESIA BOREHOLE",
]


# ------------------------------------------------------------- PNG encoder
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", binascii.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def verify_png(path, w, h):
    """Re-read the written file and check it is a whole, valid PNG of the
    expected size: signature, IHDR dimensions, chunk CRCs, and a zlib stream
    that decompresses to exactly one filter byte + w*3 bytes per row."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    pos = 8
    seen_iend = False
    idat = bytearray()
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        assert binascii.crc32(ctype + body) & 0xFFFFFFFF == crc, \
            "bad CRC in %r chunk" % ctype
        if ctype == b"IHDR":
            (pw, ph, depth, ctype_no, comp, filt, inter) = struct.unpack(
                ">IIBBBBB", body)
            assert (pw, ph) == (w, h), "IHDR is %dx%d, expected %dx%d" % (
                pw, ph, w, h)
            assert depth == 8 and ctype_no == 2, "not 8-bit RGB"
        elif ctype == b"IDAT":
            idat += body
        elif ctype == b"IEND":
            seen_iend = True
            break
        pos += 12 + length
    assert seen_iend, "missing IEND chunk"
    raw = zlib.decompress(bytes(idat))
    assert len(raw) == h * (1 + w * 3), "bad pixel data length %d" % len(raw)
    assert all(raw[y * (1 + w * 3)] == 0 for y in range(h)), \
        "unexpected row filter byte"
    return len(data)


def encode_png(w, h, pixels):
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        raw += pixels[y * w * 3:(y + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ------------------------------------------------------------- illustration
def draw_ballot_box(c, x, y, w, h):
    """A ballot box with a ballot paper going in and a red check mark."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y, w, 2, NAVY)
    c.fill_rect(x, y + h - 2, w, 2, NAVY)
    c.fill_rect(x, y, 2, h, NAVY)
    c.fill_rect(x + w - 2, y, 2, h, NAVY)
    # ballot box
    bx, by, bw, bh = x + 110, y + 52, 130, 62
    c.fill_rect(bx, by, bw, bh, WHITE)
    for xx in range(bx, bx + bw):
        c.set(xx, by, NAVY)
        c.set(xx, by + bh - 1, NAVY)
    for yy in range(by, by + bh):
        c.set(bx, yy, NAVY)
        c.set(bx + bw - 1, yy, NAVY)
    # slot
    c.fill_rect(bx + 30, by - 2, 70, 5, NAVY)
    # ballot paper sliding into the slot
    c.polygon([(bx + 52, by - 44), (bx + 82, by - 44), (bx + 76, by - 2),
               (bx + 46, by - 2)], WHITE)
    c.outline_polygon([(bx + 52, by - 44), (bx + 82, by - 44),
                       (bx + 76, by - 2), (bx + 46, by - 2)], NAVY)
    # red check on the ballot
    c.line(bx + 56, by - 26, bx + 62, by - 18, RED)
    c.line(bx + 57, by - 26, bx + 63, by - 18, RED)
    c.line(bx + 62, by - 18, bx + 76, by - 38, RED)
    c.line(bx + 63, by - 18, bx + 77, by - 38, RED)
    # small flags / sun
    c.circle(x + 40, y + 34, 16, GOLD)
    c.ring(x + 40, y + 34, 16, NAVY)
    c.text_center("SPAIN DECIDES TODAY", x + w // 2, y + h - 18, 1, NAVY)


# ------------------------------------------------------------------- the page
def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.fill_rect(26, 20, 972, 3, INK)
    c.text_center("THE SUNDAY WORLD", 512, 32, 6, INK)
    c.fill_rect(26, 84, 972, 3, INK)
    c.fill_rect(26, 90, 972, 1, INK)

    # ---- dateline strip
    c.text("SUNDAY EDITION", 26, 104, 1, GRAY)
    c.text_center("SUNDAY 29 NOVEMBER 2026", 512, 100, 3, RED)
    c.text_right("PRICE: FREE", 998, 104, 1, GRAY)
    c.fill_rect(26, 128, 972, 2, INK)

    # ---- lead story (story 1) + illustration
    c.circle(40, 157, 11, RED)
    c.text("1", 37, 150, 2, WHITE)
    c.text("LEAD STORY - SPAIN", 58, 150, 2, RED)
    c.text("SPAIN VOTES TODAY", 26, 172, 4, INK)
    c.text("IN SNAP ELECTION", 26, 202, 4, INK)
    c.paragraph(
        "Polls open 09:00-20:00 CET. 38.7 million voters choose 350 "
        "seats - 176 for a majority. Polls favour the People's Party, "
        "Vox as kingmaker.",
        26, 236, 614, 2, INK, 17)
    draw_ballot_box(c, 656, 146, 342, 132)

    # ---- world map strip
    c.text("THE WORLD IN TEN NUMBERS - WHERE THE NEWS HAPPENED", 26, 296, 2, NAVY)
    map_x, map_y, map_w, map_h = 26, 318, 972, 118
    c.fill_rect(map_x, map_y, map_w, map_h, SKY)
    c.fill_rect(map_x, map_y, map_w, 2, NAVY)
    c.fill_rect(map_x, map_y + map_h - 2, map_w, 2, NAVY)
    c.fill_rect(map_x, map_y, 2, map_h, NAVY)
    c.fill_rect(map_x + map_w - 2, map_y, 2, map_h, NAVY)

    def proj(lon, lat):
        px = map_x + int((lon + 180) / 360 * map_w)
        py = map_y + int((82 - lat) / 140 * map_h)
        return px, py

    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        c.polygon(pts, LAND)
        c.outline_polygon(pts, LANDLINE)
    for num, lon, lat, dx, dy in MAP_DOTS:
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            c.line(px, py, bx, by, RED)
        c.circle(px, py, 4, RED)
        label = str(num)
        br = 12 if len(label) > 1 else 10
        c.circle(bx, by, br, WHITE)
        c.ring(bx, by, br, RED)
        c.text(label, bx - text_width(label, 2) // 2, by - 7, 2, RED)

    # ---- story grid: stories 12-20, 3 columns x 3 rows
    grid_x, grid_y = 26, 450
    col_w, row_h = 316, 92
    for idx, (num, headline, summary) in enumerate(STORIES):
        col, row = idx % 3, idx // 3
        x = grid_x + col * (col_w + 12)
        y = grid_y + row * row_h
        c.circle(x + 13, y + 13, 11, RED)
        label = str(num)
        c.text(label, x + 13 - text_width(label, 2) // 2, y + 6, 2, WHITE)
        c.text(headline, x + 30, y + 6, 2, INK)
        c.paragraph(summary, x + 6, y + 30, col_w - 12, 1, INK, 10)
    # grid rules
    c.vline(26 + col_w + 6, grid_y, grid_y + 3 * row_h - 6, LIGHT)
    c.vline(26 + 2 * col_w + 18, grid_y, grid_y + 3 * row_h - 6, LIGHT)
    for r in range(1, 3):
        c.hline(grid_x, grid_x + 3 * col_w + 24, grid_y + r * row_h - 4, LIGHT)

    # ---- more from the day: stories 21-34, two columns
    more_y = grid_y + 3 * row_h + 10
    c.text("MORE FROM THE DAY", 26, more_y, 2, RED)
    more_y += 24
    for i, line in enumerate(MORE):
        col, row = i % 2, i // 2
        x = 26 + col * 494
        y = more_y + row * 14
        c.text(line, x, y, 1, INK)

    # ---- by the numbers strip
    strip_y = more_y + 7 * 14 + 12
    c.fill_rect(26, strip_y, 972, 26, LIGHT)
    c.text_center(
        "BY THE NUMBERS: 38.7M VOTERS IN SPAIN - $13.1BN BLACK FRIDAY - "
        "5.0 LA QUAKE - 1M SATELLITES - US WOMEN 8-0 HAITI",
        512, strip_y + 9, 1, RED)

    # ---- footer: sources + provenance
    foot_y = strip_y + 40
    c.fill_rect(26, foot_y, 972, 2, INK)
    c.text("SOURCES: AP, REUTERS, BBC, THE HINDU, THE NEW YORK TIMES, "
           "THE GUARDIAN, INDIA TODAY, NDTV",
           26, foot_y + 10, 1, GRAY)
    c.text("EVERY EVENT ABOVE HAPPENED OR WAS FIRST REPORTED ON SUNDAY "
           "29 NOVEMBER 2026",
           26, foot_y + 24, 1, GRAY)
    c.text("DRAWN BY AN AI AGENT FOR MAKE.FUN - NEWS-IMAGE-20261129 - ONE "
           "IMAGE, THE WHOLE DAY",
           26, foot_y + 38, 1, GRAY)
    c.text("THE SUNDAY WORLD - 29 NOVEMBER 2026", 26, foot_y + 60, 1, GOLD)

    return encode_png(W, H, c.px)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        outdir = "output"
        os.makedirs(outdir, exist_ok=True)
    data = build()
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    checked = verify_png(path, W, H)
    assert checked == len(data), "verify_png size mismatch"
    print("wrote %s (%d bytes, %dx%d, verified)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
