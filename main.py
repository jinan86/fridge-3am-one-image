#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. -- pickles' poker game.

Draws a single 800x800 PNG of a fridge interior at 3 a.m.: a group of
pickles playing serious poker around a table on the middle shelf, a milk
carton standing guard beside them, and a slice of cake on the top shelf
pretending it was never touched.

Pure Python 3 standard library (zlib/struct/math). No network, no
randomness, no timestamps: running this twice produces byte-identical
output.

Usage: python3 main.py   (writes /output/entry.png)
"""
import math
import os
import struct
import zlib

W, H = 800, 800
OUT = "/output/entry.png"


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def blend(self, x, y, c, a):
        """Blend colour c over pixel (x, y) with alpha a in [0, 1]."""
        if 0 <= x < self.w and 0 <= y < self.h and 0.0 < a:
            i = (y * self.w + x) * 3
            if a >= 1.0:
                self.px[i], self.px[i + 1], self.px[i + 2] = c
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - a) + c[k] * a)

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            for x in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
            if len(xs) >= 2:
                xs.sort()
                self.rect(int(xs[0]), y, int(xs[-1]) + 1, y + 1, c)

    def line(self, x0, y0, x1, y1, c, th=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        r = max(1, th // 2)
        for s in range(steps + 1):
            x = x0 + dx * s // steps
            y = y0 + dy * s // steps
            self.circle(x, y, r, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)


C = Canvas(W, H)

# ---------------------------------------------------------------- palette
DARK = (13, 18, 34)          # deep night blue, fridge back wall
WALL = (24, 33, 56)
WALL_L = (34, 46, 74)
SHELF = (58, 68, 92)
SHELF_EDGE = (88, 100, 128)
FELT = (16, 96, 58)          # poker table green
FELT_D = (10, 68, 40)
FELT_RIM = (122, 74, 30)     # wooden rim
PICKLE = (96, 168, 62)
PICKLE_D = (58, 116, 36)
PICKLE_L = (140, 200, 90)
MILK = (238, 240, 244)
MILK_SH = (196, 200, 212)
BLUE = (38, 92, 178)
CARD = (245, 244, 238)
RED = (198, 44, 44)
INK = (18, 18, 22)
CREAM = (250, 236, 205)
PINK = (232, 130, 160)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# ---------------------------------------------------------------- background
# Night-blue vertical gradient, slightly warmer near the top bulb.
for y in range(H):
    t = y / H
    base = tuple(int(DARK[k] + (WALL[k] - DARK[k]) * (1 - t) * 0.9) for k in range(3))
    C.rect(0, y, W, y + 1, base)

# Fridge side walls and ceiling.
C.rect(0, 0, 46, H, shade(WALL_L, 0.75))
C.rect(W - 46, 0, W, H, shade(WALL_L, 0.7))
C.rect(0, 0, W, 34, shade(WALL_L, 0.85))
# Ceiling light housing + warm bulb.
C.rrect(330, 26, 470, 58, 8, (210, 208, 196))
C.ellipse(400, 52, 52, 12, (255, 226, 150))
C.ellipse(400, 52, 30, 8, (255, 244, 200))

# Shelves (glass bars with bright front edge).
def shelf(y):
    C.rect(46, y, W - 46, y + 10, SHELF)
    C.rect(46, y + 8, W - 46, y + 10, SHELF_EDGE)

shelf(238)
shelf(560)
shelf(706)

# ---------------------------------------------------------------- top shelf (background story)
# Cake slice on a plate, far left, half in shadow: "never touched".
C.ellipse(150, 226, 74, 10, (150, 152, 165))          # plate
C.ellipse(150, 222, 60, 8, (205, 208, 214))
# cake body: triangle slice seen from the side
C.poly([(104, 222), (196, 222), (186, 176), (118, 176)], (214, 178, 120))
C.poly([(104, 222), (196, 222), (194, 202), (106, 202)], (120, 74, 52))   # choc layer
C.poly([(104, 222), (196, 222), (192, 214), (108, 214)], (250, 236, 205))  # cream
C.poly([(112, 176), (190, 176), (186, 166), (118, 166)], PINK)             # frosting
C.circle(150, 160, 9, (200, 40, 52))                                       # cherry
C.line(150, 151, 158, 143, (40, 120, 50), 3)                               # stem
# A fork lying unused beside the plate.
C.line(238, 214, 268, 228, (190, 192, 200), 3)
C.line(268, 228, 278, 232, (190, 192, 200), 3)

# Egg carton, centre top.
C.rrect(300, 196, 440, 238, 6, (196, 176, 140))
for ex in (322, 352, 382, 412):
    C.ellipse(ex, 200, 15, 7, (244, 238, 224))
    C.ellipse(ex, 198, 10, 5, (252, 248, 238))

# Bottles, top right.
def bottle(x, y, h, body, cap):
    C.rrect(x, y, x + 34, y + h, 5, body)
    C.rect(x + 10, y - 18, x + 24, y + 2, body)
    C.rect(x + 9, y - 26, x + 25, y - 16, cap)
    C.rect(x + 4, y + h // 3, x + 30, y + h // 3 + 22, shade(body, 1.25))

bottle(520, 168, 70, (52, 96, 60), (30, 30, 30))
bottle(566, 176, 62, (150, 90, 40), (210, 200, 180))
bottle(612, 162, 76, (90, 60, 110), (30, 30, 30))

# Small wall clock showing 3:00 (no words, just hands).
C.circle(688, 122, 36, (30, 32, 40))
C.circle(688, 122, 32, (240, 240, 234))
for ang in range(0, 360, 30):
    a = math.radians(ang)
    C.line(int(688 + 26 * math.sin(a)), int(122 - 26 * math.cos(a)),
           int(688 + 30 * math.sin(a)), int(122 - 30 * math.cos(a)), INK, 2)
C.line(688, 122, 688, 98, INK, 4)    # minute hand -> 12
C.line(688, 122, 712, 122, INK, 4)   # hour hand -> 3
C.circle(688, 122, 4, INK)

# ---------------------------------------------------------------- poker table
# Shadow under the table, then wooden rim + green felt.
C.ellipse(400, 566, 292, 74, (0, 0, 0))
C.ellipse(400, 540, 292, 96, FELT_RIM)
C.ellipse(400, 540, 276, 84, FELT_D)
C.ellipse(400, 538, 262, 76, FELT)
C.ellipse(400, 538, 236, 62, shade(FELT, 1.12))  # inner felt highlight

# ---------------------------------------------------------------- poker chips + cards on the table
def chip_stack(x, y, colours):
    for i, col in enumerate(colours):
        yy = y - i * 7
        C.ellipse(x, yy, 22, 8, shade(col, 0.6))
        C.ellipse(x, yy - 2, 22, 8, col)
        C.ellipse(x, yy - 2, 9, 3, CARD)

chip_stack(300, 540, [RED, CARD, BLUE])
chip_stack(500, 546, [BLUE, RED, RED, CARD])
chip_stack(400, 500, [CARD, BLUE])
# Loose chips scattered in the middle pot.
for (x, y, col) in ((372, 528, RED), (392, 534, BLUE), (414, 530, CARD),
                    (430, 536, RED), (404, 522, BLUE)):
    C.ellipse(x, y, 15, 5, col)
    C.ellipse(x, y - 1, 6, 2, CARD)

def card(x, y, tilt, pip, red=True):
    """A small playing card, tilted by `tilt` degrees, with one pip."""
    a = math.radians(tilt)
    w, h = 34, 48
    corners = [(-w // 2, -h // 2), (w // 2, -h // 2),
               (w // 2, h // 2), (-w // 2, h // 2)]
    pts = [(x + int(px * math.cos(a) - py * math.sin(a)),
            y + int(px * math.sin(a) + py * math.cos(a))) for px, py in corners]
    C.poly(pts, CARD)
    col = RED if red else INK
    if pip == "diamond":
        d = 9
        C.poly([(x, y - d), (x + d, y), (x, y + d), (x - d, y)], col)
    else:  # spade-ish: circle + triangle
        C.circle(x, y - 3, 7, col)
        C.poly([(x - 8, y + 8), (x + 8, y + 8), (x, y - 4)], col)

card(352, 560, -12, "diamond", True)
card(452, 566, 10, "spade", False)
card(400, 576, 0, "diamond", True)

# ---------------------------------------------------------------- pickle players
def pickle(cx, cy, s, face_dx, face_dy, arm_to, card_tilt):
    """One pickle: bumpy green body, eyes, arm holding a card."""
    # body with darker outline
    C.ellipse(cx, cy, int(36 * s), int(56 * s), PICKLE_D)
    C.ellipse(cx, cy, int(31 * s), int(51 * s), PICKLE)
    C.ellipse(cx - int(6 * s), cy - int(10 * s), int(16 * s), int(30 * s), PICKLE_L)
    # bumps
    for bx, by, br in ((-20, -28, 6), (18, -34, 5), (-24, 6, 6), (22, 14, 6),
                       (-10, 34, 5), (14, 36, 5), (0, -44, 5)):
        C.circle(cx + int(bx * s), cy + int(by * s), max(2, int(br * s)), PICKLE_D)
    # eyes looking toward the table
    ex, ey = cx + int(face_dx * s), cy - int(26 * s) + int(face_dy * s)
    for ox in (-11, 11):
        C.circle(ex + int(ox * s), ey, int(9 * s), CARD)
        C.circle(ex + int(ox * s) + int(3 * s), ey + int(2 * s),
                 int(4 * s), INK)
    # stern little mouth
    C.line(cx - int(8 * s) + int(face_dx * s), cy + int(6 * s),
           cx + int(8 * s) + int(face_dx * s), cy + int(6 * s), PICKLE_D, 3)
    # arm to the card in hand
    hx, hy = arm_to
    C.line(cx + int(26 * s), cy + int(10 * s), hx, hy, PICKLE_D, 7)
    card(hx, hy, card_tilt, "diamond" if card_tilt > 0 else "spade",
         card_tilt > 0)

# Back row (behind the table, slightly smaller).
pickle(300, 420, 0.92, 4, 6, (330, 452), -14)
pickle(500, 420, 0.92, -4, 6, (470, 452), 12)
# Front row (closest to viewer, bigger).
pickle(176, 500, 1.08, 8, 4, (216, 520), 16)
pickle(624, 500, 1.08, -8, 4, (584, 520), -16)

# Open pickle jar, bottom left: glass jar with two pickles escaping.
C.ellipse(120, 664, 62, 14, (120, 130, 140))                 # jar base shadow
C.rrect(66, 590, 174, 668, 12, (150, 168, 158))               # glass
C.rrect(72, 596, 168, 662, 10, (118, 158, 92))                # brine
C.ellipse(120, 592, 54, 10, (168, 190, 120))                  # brine surface
C.rect(60, 578, 180, 592, (90, 96, 104))                      # lid, off to side
C.ellipse(96, 566, 12, 34, PICKLE_D)                          # pickle leaning out
C.ellipse(96, 566, 9, 30, PICKLE)
C.ellipse(140, 560, 12, 36, PICKLE_D)
C.ellipse(140, 560, 9, 32, PICKLE)
C.circle(140, 534, 7, CARD); C.circle(140, 534, 3, INK)      # one eye peeking

# ---------------------------------------------------------------- milk carton, standing guard (right)
# Tall white carton with blue cap and band, sunglasses, arms on hips.
mx0, mx1 = 668, 748
C.ellipse(708, 558, 58, 10, (0, 0, 0))                    # shadow on the shelf
C.poly([(mx0, 330), (mx1, 330), (708, 264)], MILK)        # gable roof
C.line(mx0, 330, 708, 264, MILK_SH, 3)
C.line(mx1, 330, 708, 264, MILK_SH, 3)
C.rect(700, 252, 716, 268, BLUE)                          # spout cap on the gable
C.rect(mx0, 330, mx1, 556, MILK)                           # carton body
C.rect(mx0, 330, mx0 + 6, 556, MILK_SH)                       # left shade
C.rect(mx0, 330, mx1, 336, MILK_SH)
C.rect(mx0, 420, mx1, 470, BLUE)                              # blue band
C.circle(708, 445, 17, CARD)                                  # roundel on band
C.circle(708, 445, 10, BLUE)
# Sunglasses: stern guard face.
C.rrect(678, 368, 704, 392, 5, INK)
C.rrect(712, 368, 738, 392, 5, INK)
C.line(704, 380, 712, 380, INK, 4)
C.line(678, 380, 668, 384, INK, 4)
C.line(738, 380, 748, 384, INK, 4)
C.line(696, 408, 720, 408, INK, 4)                            # flat mouth
# Arms akimbo.
C.line(mx0 + 4, 500, mx0 - 22, 528, MILK_SH, 9)
C.line(mx0 - 22, 528, mx0 + 2, 540, MILK_SH, 9)
C.line(mx1 - 4, 500, mx1 + 22, 528, MILK_SH, 9)
C.line(mx1 + 22, 528, mx1 - 2, 540, MILK_SH, 9)

# ---------------------------------------------------------------- bottom shelf props
# Butter dish + jam jar, bottom shelf, out of focus of the joke.
C.rrect(300, 664, 420, 700, 6, (200, 200, 208))
C.rrect(312, 650, 408, 668, 5, (240, 214, 120))
C.rrect(500, 656, 556, 706, 8, (120, 40, 52))
C.rect(514, 644, 542, 658, (210, 200, 180))
C.ellipse(528, 648, 16, 5, (210, 200, 180))

# ---------------------------------------------------------------- lighting pass
# Warm glow from the bulb + dark corners (3 a.m. mood). Deterministic.
BULB = (400, 52)
for y in range(H):
    for x in range(W):
        d = math.hypot(x - BULB[0], y - BULB[1])
        glow = max(0.0, 1.0 - d / 720.0) ** 2
        # vignette: darken toward the corners
        dc = math.hypot(x - 400, y - 420) / 620.0
        vig = 1.0 - 0.42 * max(0.0, dc - 0.55) ** 1.5
        i = (y * W + x) * 3
        r, g, b = C.px[i], C.px[i + 1], C.px[i + 2]
        r = int(min(255, r + 46 * glow) * vig)
        g = int(min(255, g + 30 * glow) * vig)
        b = int(min(255, b + 4 * glow) * vig)
        C.px[i], C.px[i + 1], C.px[i + 2] = r, g, b


# ---------------------------------------------------------------- PNG encoder
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += C.px[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    n = write_png(OUT)
    print(f"wrote {OUT}: {W}x{H}, {n} bytes")
