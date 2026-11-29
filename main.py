#!/usr/bin/env python3
"""The World in One Day - Sunday 29 November 2026.
Draws a one-page broadsheet newspaper summing up the day's world news.
Pure Python 3.13 standard library only. Deterministic: every run writes
byte-identical bytes. No network, no time, no randomness, no secrets.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, uppercase only. Each glyph is 7 rows of 5 pixels.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    ';': ("00000", "01100", "00000", "01100", "00100", "01000", "00000"),
    ':': ("00000", "01100", "00000", "01100", "00000", "01100", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# ------------------------------------------------------------- canvas -----
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 30, 36)
BLUE = (31, 78, 121)
TEAL = (14, 110, 110)
GOLD = (176, 132, 24)
GREEN = (46, 110, 46)
GREY = (110, 108, 100)
LIGHT = (232, 226, 210)
SKY = (178, 214, 235)
SEA = (64, 128, 178)
SAND = (226, 208, 160)
LAND = (196, 190, 150)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.pix[i:i + (x1 - x0) * 3] = row

    def border(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
                self.rect(cx - dx, yy, 2 * dx + 1, 1, c)
        else:
            x, y, d = r, 0, 1 - r
            while x >= y:
                for px, py in ((cx + x, cy + y), (cx + y, cy + x), (cx - y, cy + x),
                               (cx - x, cy + y), (cx - x, cy - y), (cx - y, cy - x),
                               (cx + y, cy - x), (cx + x, cy - y)):
                    self.set(px, py, c)
                y += 1
                if d <= 0:
                    d += 2 * y + 1
                else:
                    x -= 1
                    d += 2 * (y - x) + 1

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        # filled triangle via scanline
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def interp(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(y, (ax, ay), (bx, by))
                xb = interp(y, (ax, ay), (cx, cy))
            else:
                xa = interp(y, (bx, by), (cx, cy))
                xb = interp(y, (ax, ay), (cx, cy))
            self.rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, c)

    def poly(self, pts, c):
        # filled polygon (convex-ish, scanline)
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1] - xs[i]) + 1, 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s.upper()) * 6 * scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, max_chars):
        words = s.upper().split(' ')
        lines = []
        cur = ''
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > max_chars:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + ' ' + wd).strip()
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)

# ------------------------------------------------------------- scenes -----
# Each scene draws a small picture inside (x, y, w, h). All 13 are real
# drawn pictures with shapes and detail, not flat coloured boxes.

def scene_ballot(cv, x, y, w, h):
    # Spain votes: ballot box, hand dropping a ballot, flag stripes
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 18, w, 18, (120, 170, 90))  # ground
    # flag stripes top
    cv.rect(x, y, w, 8, (170, 30, 30))
    cv.rect(x, y + 8, w, 8, (240, 200, 60))
    cv.rect(x, y + 16, w, 8, (170, 30, 30))
    bx, by, bw, bh = x + w // 2 - 34, y + 34, 68, 52
    cv.rect(bx, by, bw, bh, (245, 240, 225))       # box
    cv.border(bx, by, bw, bh, INK, 2)
    cv.rect(bx + 8, by + 6, bw - 16, 7, INK)       # slot
    cv.rect(bx + 14, by + 22, 12, 12, RED)         # cross mark
    cv.rect(bx + 17, by + 20, 6, 16, RED)
    cv.rect(bx + 38, by + 22, 12, 12, BLUE)
    cv.rect(bx + 41, by + 20, 6, 16, BLUE)
    # ballot paper going in
    cv.rect(bx + 22, by - 16, 24, 22, (255, 255, 255))
    cv.border(bx + 22, by - 16, 24, 22, INK, 1)
    cv.line(bx + 26, by - 10, bx + 42, by - 10, INK)
    cv.line(bx + 26, by - 6, bx + 38, by - 6, INK)
    # hand
    cv.rect(bx + 26, by - 26, 16, 10, (232, 190, 150))
    cv.rect(bx + 26, by - 30, 6, 6, (232, 190, 150))


def scene_tanker(cv, x, y, w, h):
    # Strait of Hormuz: tanker on fire, mines in the water
    cv.rect(x, y, w, h, (200, 225, 240))
    cv.rect(x, y + h - 26, w, 26, SEA)             # sea
    for i in range(5):                             # waves
        cv.line(x + 8 + i * 20, y + h - 20, x + 16 + i * 20, y + h - 20, (255, 255, 255))
    # hull
    cv.poly([(x + 10, y + h - 34), (x + w - 10, y + h - 34),
             (x + w - 22, y + h - 12), (x + 22, y + h - 12)], (120, 40, 30))
    cv.rect(x + 14, y + h - 52, w - 28, 18, (200, 200, 195))
    cv.rect(x + 14, y + h - 52, w - 28, 4, RED)
    # bridge
    cv.rect(x + w - 34, y + h - 74, 18, 22, (245, 240, 225))
    cv.border(x + w - 34, y + h - 74, 18, 22, INK, 1)
    cv.rect(x + w - 32, y + h - 72, 14, 6, BLUE)
    # funnel + smoke
    cv.rect(x + 20, y + h - 70, 12, 18, (40, 40, 40))
    cv.circle(x + 26, y + h - 78, 7, (90, 90, 90))
    cv.circle(x + 34, y + h - 88, 9, (110, 110, 110))
    cv.circle(x + 44, y + h - 96, 10, (130, 130, 130))
    # fire at bow
    cv.tri(x + w - 26, y + h - 56, x + w - 12, y + h - 56, x + w - 19, y + h - 76, (240, 120, 20))
    cv.tri(x + w - 22, y + h - 56, x + w - 14, y + h - 56, x + w - 18, y + h - 68, (250, 220, 40))
    # mines
    for mx, my in ((x + 16, y + h - 10), (x + w - 16, y + h - 8)):
        cv.circle(mx, my, 5, INK)
        cv.circle(mx - 2, my - 2, 1, (255, 255, 255))


def scene_quake(cv, x, y, w, h):
    # Los Angeles earthquake: cracked street, tilted buildings, seismograph
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 18, y + 14, 10, (250, 220, 120))  # sun
    # buildings
    cv.rect(x + 8, y + 22, 22, h - 40, (120, 120, 130))
    cv.rect(x + 34, y + 12, 24, h - 30, (90, 100, 140))
    cv.rect(x + 62, y + 30, 20, h - 48, (140, 130, 110))
    for bx in (8, 34, 62):
        for wy in range(4):
            cv.rect(x + bx + 4, y + 18 + wy * 12, 5, 6, (255, 240, 150))
            cv.rect(x + bx + 13, y + 18 + wy * 12, 5, 6, (255, 240, 150))
    # tilt the right building
    cv.line(x + 82, y + 30, x + 88, y + h - 18, RED)
    # ground + crack
    cv.rect(x, y + h - 18, w, 18, (140, 140, 135))
    cv.line(x + 10, y + h - 18, x + 40, y + h - 6, INK)
    cv.line(x + 40, y + h - 6, x + 55, y + h - 14, INK)
    cv.line(x + 55, y + h - 14, x + 85, y + h - 2, INK)
    # seismograph strip
    cv.rect(x + w - 34, y + h - 44, 30, 22, (255, 255, 255))
    cv.border(x + w - 34, y + h - 44, 30, 22, INK, 1)
    px = x + w - 32
    py = y + h - 33
    for dx, dy in ((3, 0), (3, -6), (3, 8), (3, -10), (3, 12), (3, -4), (3, 2), (3, 0)):
        cv.line(px, py, px + dx, py + dy, RED)
        px, py = px + dx, py + dy


def scene_nuke(cv, x, y, w, h):
    # Taiwan referendum: cooling tower, ballot, check mark
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 16, w, 16, (120, 170, 90))
    # cooling tower
    cv.poly([(x + 14, y + 12), (x + 34, y + 12), (x + 30, y + h - 16),
             (x + 18, y + h - 16)], (230, 225, 210))
    cv.border(x + 14, y + 12, 20, h - 28, INK, 1)
    cv.rect(x + 12, y + 8, 24, 6, (200, 60, 60))
    # steam
    cv.circle(x + 24, y + 2, 4, (255, 255, 255))
    cv.circle(x + 30, y - 2, 3, (255, 255, 255))
    # ballot with big tick
    cv.rect(x + w - 44, y + 22, 34, 40, (255, 255, 255))
    cv.border(x + w - 44, y + 22, 34, 40, INK, 2)
    cv.line(x + w - 38, y + 42, x + w - 30, y + 54, GREEN)
    cv.line(x + w - 30, y + 54, x + w - 14, y + 28, GREEN)
    cv.line(x + w - 38, y + 44, x + w - 30, y + 56, GREEN)
    cv.line(x + w - 30, y + 56, x + w - 14, y + 30, GREEN)
    cv.text(x + w - 40, y + h - 14, "62% YES", 1, RED)


def scene_volcano(cv, x, y, w, h):
    # Kamchatka: volcano, quake waves, snow cap
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 16, y + 12, 9, (250, 220, 120))
    cv.rect(x, y + h - 14, w, 14, (120, 170, 90))
    # mountain
    cv.tri(x + 6, y + h - 14, x + w - 6, y + h - 14, x + w // 2, y + 10, (110, 90, 80))
    cv.tri(x + w // 2 - 10, y + 18, x + w // 2 + 10, y + 18, x + w // 2, y + 10, (255, 255, 255))
    # lava + smoke
    cv.tri(x + w // 2 - 4, y + 12, x + w // 2 + 4, y + 12, x + w // 2, y + 26, (240, 90, 20))
    cv.circle(x + w // 2 - 6, y + 4, 5, (150, 150, 150))
    cv.circle(x + w // 2 + 4, y + 0, 4, (170, 170, 170))
    # quake waves
    for r in (8, 14, 20):
        cv.circle(x + w // 2, y + h - 8, r, RED, fill=False)


def scene_balloon(cv, x, y, w, h):
    # Macy's parade: big balloon, marching band, confetti
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 14, w, 14, (120, 140, 160))  # street
    # balloon (round character head)
    cv.circle(x + w // 2, y + 26, 18, (240, 90, 90))
    cv.circle(x + w // 2 - 6, y + 22, 3, INK)
    cv.circle(x + w // 2 + 6, y + 22, 3, INK)
    cv.line(x + w // 2 - 6, y + 32, x + w // 2 + 6, y + 32, INK)
    cv.line(x + w // 2 - 4, y + 44, x + w // 2 - 10, y + h - 16, INK)
    cv.line(x + w // 2 + 4, y + 44, x + w // 2 + 10, y + h - 16, INK)
    # band members
    for i, col in enumerate((BLUE, RED, GREEN)):
        mx = x + 12 + i * 22
        cv.circle(mx, y + h - 34, 5, (232, 190, 150))
        cv.rect(mx - 4, y + h - 28, 8, 14, col)
        cv.rect(mx - 6, y + h - 40, 12, 4, INK)  # hat
    # confetti
    for cx, cy, col in ((x + 6, y + 8, GOLD), (x + w - 8, y + 10, RED),
                        (x + 14, y + 40, BLUE), (x + w - 14, y + 46, GREEN)):
        cv.rect(cx, cy, 3, 3, col)


def scene_tennis(cv, x, y, w, h):
    # Davis Cup: court, net, player serving, trophy
    cv.rect(x, y, w, h, (90, 160, 90))
    cv.rect(x + 6, y + 6, w - 12, h - 12, (60, 130, 60))
    cv.border(x + 6, y + 6, w - 12, h - 12, (255, 255, 255), 1)
    cv.line(x + 6, y + h // 2, x + w - 6, y + h // 2, (255, 255, 255))
    cv.line(x + w // 2, y + 6, x + w // 2, y + h - 6, (255, 255, 255))
    # net
    cv.rect(x + 6, y + h // 2 - 3, w - 12, 6, INK)
    # player
    px = x + 18
    cv.circle(px, y + h - 34, 6, (232, 190, 150))
    cv.rect(px - 5, y + h - 28, 10, 16, RED)
    cv.rect(px - 8, y + h - 12, 4, 12, INK)
    cv.rect(px + 4, y + h - 12, 4, 12, INK)
    cv.line(px + 5, y + h - 26, px + 16, y + h - 40, INK)  # racket arm
    cv.circle(px + 18, y + h - 42, 5, INK, fill=False)
    # ball
    cv.circle(x + w - 20, y + 14, 4, (220, 240, 60))
    # trophy
    tx = x + w - 26
    cv.rect(tx, y + h - 26, 12, 14, GOLD)
    cv.rect(tx - 3, y + h - 22, 3, 8, GOLD)
    cv.rect(tx + 12, y + h - 22, 3, 8, GOLD)
    cv.rect(tx - 2, y + h - 12, 16, 3, GOLD)


def scene_goal(cv, x, y, w, h):
    # Brentford 4-0 Man Utd: goal, ball in net, scoreboard
    cv.rect(x, y, w, h, (90, 160, 90))
    # goal posts + net
    cv.rect(x + 10, y + 8, w - 20, 30, (255, 255, 255))
    cv.border(x + 10, y + 8, w - 20, 30, INK, 2)
    for gx in range(x + 16, x + w - 10, 8):
        cv.line(gx, y + 8, gx, y + 38, (200, 200, 200))
    for gy in range(y + 14, y + 38, 8):
        cv.line(x + 10, gy, x + w - 10, gy, (200, 200, 200))
    # ball in net
    cv.circle(x + w // 2 + 8, y + 26, 6, (255, 255, 255))
    cv.circle(x + w // 2 + 8, y + 26, 6, INK, fill=False)
    # striker celebrating
    px = x + w // 2 - 6
    cv.circle(px, y + h - 26, 6, (232, 190, 150))
    cv.rect(px - 5, y + h - 20, 10, 14, RED)
    cv.rect(px - 8, y + h - 18, 4, 10, RED)
    cv.rect(px + 6, y + h - 30, 4, 12, RED)
    # scoreboard
    cv.rect(x + 6, y + h - 16, 44, 12, INK)
    cv.text(x + 8, y + h - 14, "4-0", 1, (255, 255, 255))


def scene_cricket(cv, x, y, w, h):
    # Pant six: batsman, stumps, ball flying over the rope
    cv.rect(x, y, w, h, (110, 175, 100))
    cv.rect(x, y + h - 12, w, 12, (90, 140, 80))
    # pitch
    cv.rect(x + w // 2 - 8, y + 10, 16, h - 22, (220, 200, 150))
    # stumps
    for sx in (x + w // 2 - 6, x + w // 2, x + w // 2 + 6):
        cv.rect(sx, y + 12, 2, 12, GOLD)
    cv.rect(x + w // 2 - 6, y + 10, 14, 2, GOLD)
    # batsman
    px = x + w // 2 - 2
    cv.circle(px, y + h - 40, 6, (232, 190, 150))
    cv.rect(px - 5, y + h - 34, 10, 16, BLUE)
    cv.rect(px - 4, y + h - 18, 4, 10, INK)
    cv.rect(px + 2, y + h - 18, 4, 10, INK)
    # bat swung high
    cv.line(px + 4, y + h - 30, px + 20, y + h - 52, (200, 160, 100))
    cv.rect(px + 18, y + h - 56, 5, 8, (200, 160, 100))
    # ball flying
    cv.circle(x + w - 14, y + 10, 4, RED)
    cv.line(x + w - 20, y + 16, x + w - 30, y + 24, RED)
    cv.line(x + w - 30, y + 24, x + w - 38, y + 30, RED)
    # boundary rope
    cv.line(x + 4, y + h - 14, x + w - 4, y + h - 14, (255, 255, 255))


def scene_asteroid(cv, x, y, w, h):
    # Hera at the DART asteroid: grey rock with crater, spacecraft
    cv.rect(x, y, w, h, (12, 12, 34))
    # stars
    for sx, sy in ((x + 6, y + 8), (x + w - 10, y + 12), (x + 12, y + 30),
                   (x + w - 16, y + 34), (x + w // 2, y + 6)):
        cv.set(sx, sy, (255, 255, 255))
        cv.set(sx + 1, sy, (255, 255, 255))
    # asteroid
    cv.circle(x + w // 2, y + h - 24, 20, (150, 145, 135))
    cv.circle(x + w // 2 - 6, y + h - 30, 7, (110, 105, 95))
    cv.circle(x + w // 2 + 8, y + h - 18, 4, (120, 115, 105))
    cv.circle(x + w // 2 - 2, y + h - 16, 3, (120, 115, 105))
    # spacecraft
    sx = x + 10
    sy = y + 12
    cv.rect(sx, sy, 14, 8, GOLD)
    cv.rect(sx - 8, sy + 2, 8, 4, BLUE)
    cv.rect(sx + 14, sy + 2, 8, 4, BLUE)
    cv.line(sx + 7, sy + 8, sx + 7, sy + 14, (200, 200, 200))
    cv.circle(sx + 7, sy + 15, 2, (255, 255, 255))


def scene_solar(cv, x, y, w, h):
    # Perovskite solar cells: sun, panel, meter at 30.8%
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 16, y + 14, 11, (250, 210, 60))
    for a in range(8):
        dx = [0, 8, 11, 8, 0, -8, -11, -8][a]
        dy = [-14, -10, 0, 10, 14, 10, 0, -10][a]
        cv.line(x + w - 16, y + 14, x + w - 16 + dx, y + 14 + dy, (250, 210, 60))
    # panel
    cv.rect(x + 8, y + 30, w - 16, 30, BLUE)
    cv.border(x + 8, y + 30, w - 16, 30, INK, 2)
    for gx in range(x + 8 + (w - 16) // 3, x + w - 8, (w - 16) // 3):
        cv.line(gx, y + 30, gx, y + 60, INK)
    cv.line(x + 8, y + 45, x + w - 8, y + 45, INK)
    # stand + meter
    cv.line(x + w // 2, y + 60, x + w // 2, y + h - 8, INK)
    cv.rect(x + w // 2 - 16, y + h - 16, 32, 12, (255, 255, 255))
    cv.border(x + w // 2 - 16, y + h - 16, 32, 12, INK, 1)
    cv.text(x + w // 2 - 14, y + h - 14, "30.8%", 1, RED)


def scene_tractor(cv, x, y, w, h):
    # Driverless tractor at Hubei cargo hub: tractor, plane, containers
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 16, w, 16, (130, 130, 130))  # tarmac
    # plane
    cv.rect(x + w - 40, y + 8, 34, 8, (255, 255, 255))
    cv.tri(x + w - 40, y + 8, x + w - 40, y + 16, x + w - 48, y + 12, (220, 220, 220))
    cv.tri(x + w - 14, y + 10, x + w - 6, y + 12, x + w - 14, y + 14, (220, 220, 220))
    cv.line(x + w - 34, y + 8, x + w - 30, y + 2, (200, 200, 200))
    # containers
    cv.rect(x + 6, y + h - 34, 20, 18, BLUE)
    cv.rect(x + 28, y + h - 34, 20, 18, RED)
    cv.text(x + 8, y + h - 30, "AI", 1, (255, 255, 255))
    # tractor
    tx = x + w // 2 - 6
    cv.rect(tx, y + h - 38, 26, 16, (230, 180, 40))
    cv.rect(tx + 4, y + h - 50, 14, 12, (230, 180, 40))
    cv.border(tx + 4, y + h - 50, 14, 12, INK, 1)
    cv.rect(tx + 6, y + h - 48, 10, 7, SKY)
    cv.circle(tx + 6, y + h - 18, 6, INK)
    cv.circle(tx + 22, y + h - 18, 6, INK)
    cv.circle(tx + 6, y + h - 18, 2, (200, 200, 200))
    cv.circle(tx + 22, y + h - 18, 2, (200, 200, 200))
    # sensor mast
    cv.line(tx + 11, y + h - 50, tx + 11, y + h - 58, RED)
    cv.circle(tx + 11, y + h - 59, 2, RED)


def scene_cyclone(cv, x, y, w, h):
    # Cyclone Akvan: spiral storm over the coast, rain, palm bending
    cv.rect(x, y, w, h, (150, 180, 210))
    cv.rect(x, y + h - 14, w, 14, SEA)
    # coast
    cv.rect(x, y + h - 20, w // 2, 6, SAND)
    # spiral
    cx, cy = x + w // 2, y + 26
    for r in (18, 13, 8):
        cv.circle(cx, cy, r, (255, 255, 255), fill=False)
    cv.circle(cx, cy, 4, (240, 240, 240))
    # spiral arms
    cv.line(cx - 18, cy, cx - 26, cy - 8, (255, 255, 255))
    cv.line(cx + 18, cy, cx + 26, cy + 8, (255, 255, 255))
    cv.line(cx, cy - 18, cx + 8, cy - 26, (255, 255, 255))
    # rain
    for rx, ry in ((x + 8, y + 8), (x + 16, y + 20), (x + w - 12, y + 10),
                   (x + w - 20, y + 24), (x + w // 2 + 20, y + 44)):
        cv.line(rx, ry, rx - 2, ry + 6, BLUE)
    # bending palm
    cv.line(x + 8, y + h - 20, x + 14, y + h - 44, (120, 90, 50))
    cv.line(x + 14, y + h - 44, x + 24, y + h - 50, GREEN)
    cv.line(x + 14, y + h - 44, x + 6, y + h - 52, GREEN)
    cv.line(x + 14, y + h - 44, x + 20, y + h - 40, GREEN)

# -------------------------------------------------------------- map -------
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 32), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60), (-165, 60)],
    # Greenland
    [(-55, 60), (-40, 65), (-30, 70), (-20, 76), (-45, 80), (-60, 76)],
    # South America
    [(-80, 10), (-70, 12), (-60, 8), (-50, 5), (-35, -5), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-75, -40), (-75, -20),
     (-80, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 60), (30, 62), (30, 70), (25, 71), (18, 69),
     (12, 65), (5, 60), (-5, 58), (-10, 52), (-10, 43)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (25, -34),
     (18, -35), (15, -27), (12, -18), (9, 4), (-8, 5), (-13, 9)],
    # Asia
    [(30, 70), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (130, 33), (127, 35), (122, 30), (120, 22), (110, 20),
     (105, 10), (100, 8), (98, 15), (95, 25), (90, 22), (85, 20), (80, 8),
     (75, 15), (70, 22), (65, 25), (58, 26), (52, 28), (48, 30), (43, 35),
     (36, 36), (30, 36), (28, 41), (30, 45), (32, 50), (35, 55), (40, 60)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (153, -24), (146, -19),
     (142, -11), (136, -12), (132, -12), (126, -14), (122, -17), (117, -20)],
    # Indonesia
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10),
     (125, -8), (130, -3), (135, -4), (140, -8), (135, -2), (130, 0),
     (125, 2), (120, 0), (115, 3), (110, 5), (105, 5)],
]

# 10 places from the day's top stories, numbered on the map.
PLACES = [
    (1, "TAIPEI", 121.0, 25.0),
    (2, "MADRID", -3.7, 40.4),
    (3, "HORMUZ", 56.5, 26.5),
    (4, "LOS ANGELES", -118.4, 34.0),
    (5, "KAMCHATKA", 158.0, 53.7),
    (6, "GAZA", 34.5, 31.5),
    (7, "NEW DELHI", 77.2, 28.6),
    (8, "WELLINGTON", 174.8, -41.3),
    (9, "KARACHI", 67.0, 24.9),
    (10, "BOLOGNA", 11.3, 44.5),
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (168, 205, 228))  # ocean
    def mx(lon):
        return x + int((lon + 170.0) / 360.0 * w)
    def my(lat):
        return y + int((75.0 - lat) / 130.0 * h)
    for cont in CONTINENTS:
        cv.poly([(mx(lon), my(lat)) for lon, lat in cont], LAND)
    # equator + tropics
    cv.line(x, my(0), x + w, my(0), (255, 255, 255))
    for num, name, lon, lat in PLACES:
        px, py = mx(lon), my(lat)
        cv.circle(px, py, 6, RED)
        cv.circle(px, py, 6, INK, fill=False)
        cv.text(px - 3, py - 3, str(num), 1, (255, 255, 255))
    cv.border(x, y, w, h, INK, 1)


# ------------------------------------------------------------ data --------
# (region code, story text). Region codes: EA East Asia, SA South Asia,
# CA Central Asia, ME Middle East, EU Europe, AF Africa, NA North America,
# LA Latin America, OC Oceania, GL Global.
FIELDS = [
    ("ELECTIONS", [
        ("EA", "TAIWAN KMT WINS 11 OF 22 MAYOR, COUNTY POSTS"),
        ("EA", "TAIWAN NUCLEAR REFERENDUM PASSES, 62% YES"),
        ("EU", "SPAIN VOTES IN SNAP ELECTION; 38.7M ELIGIBLE"),
        ("OC", "NZ ELECTION DEADLOCKED; OUTSIDER IS KINGMAKER"),
    ]),
    ("POLITICS", [
        ("ME", "NETANYAHU OFFERS RIVAL EISENKOT FIRST PM TURN"),
        ("NA", "US SPENDING TALKS STALL BEFORE DEC 11 DEADLINE"),
        ("SA", "INDIA DELIMITATION ROW: AAP ATTACKS BJP PLAN"),
        ("ME", "ERDOGAN APPROVES MECCA DEFENCE PACT"),
    ]),
    ("CONFLICT", [
        ("ME", "HORMUZ: TWO MORE TANKERS HIT MINES, CATCH FIRE"),
        ("ME", "GAZA FUNERALS FOR TWO MSF WATCHMEN KILLED"),
        ("EU", "UKRAINE DEEP STRIKES GROW ACROSS RUSSIA"),
        ("ME", "HOUTHIS CLAIM MISSILES AT RIYADH AIRPORT"),
        ("LA", "BRAZILIANS DUPED INTO FIGHTING FOR RUSSIA"),
    ]),
    ("DISASTERS", [
        ("CA", "KUNAR SCHOOL BLAST KILLS 10, WOUNDS 110"),
        ("SA", "KARACHI COLLAPSE TOLL RISES TO 11"),
        ("NA", "LA M5.0 QUAKE, M4.5 AFTERSHOCK; NONE HURT"),
        ("EA", "KAMCHATKA M6.7 QUAKE, 188 KM DEEP"),
    ]),
    ("MARKETS", [
        ("EA", "CHINA INDUSTRIAL PROFITS SURGE 20.1% IN OCT"),
        ("EA", "MEITUAN SWINGS TO Q3 PROFIT AS PRICE WAR COOLS"),
        ("NA", "NVIDIA SHARES FALL ON ACCOUNTING PROBE REPORTS"),
    ]),
    ("TECHNOLOGY", [
        ("NA", "HACKERS BREACH US AIR FORCE CLOUD ONE"),
        ("NA", "AI MATHS PROOFS STIR ENCRYPTION FEARS"),
        ("EU", "DUROV WARNS OUTDATED IPHONES FACE HACKING"),
        ("EA", "DRIVERLESS TRACTORS START AT HUBEI CARGO HUB"),
    ]),
    ("SPORT", [
        ("EU", "DAVIS CUP: SPAIN BEAT BRITAIN 2-0, REACH FINAL"),
        ("EU", "BRENTFORD STUN MAN UTD 4-0 AT OLD TRAFFORD"),
        ("EU", "REAL MADRID LOSE 1-2 TO ALAVES"),
        ("EU", "PADERBORN THRASH SCHALKE 8-1"),
        ("SA", "PANT PASSES STOKES AS TOP WTC SIX-HITTER"),
        ("CA", "GUKESH-SINDAROV GAME 4 DRAWN, SCORES 2-2"),
        ("AF", "BERKANE BEAT COLOMBE 4-1 IN CAF CHAMPIONS LEAGUE"),
    ]),
    ("CULTURE", [
        ("NA", "MACY'S 100TH PARADE STEPS OFF AFTER STORM DELAY"),
        ("EU", "YAIZA NATIVITY SCENE OPENS WITH VOLCANO"),
    ]),
    ("SCIENCE", [
        ("GL", "RED GIANT SEEN DEVOURING COMPANION STAR"),
        ("GL", "SOLAR CELLS HIT CERTIFIED 30.8% EFFICIENCY"),
    ]),
    ("SPACE", [
        ("GL", "HERA SEES DART ASTEROID CRATER UP CLOSE"),
    ]),
    ("HEALTH", [
        ("EU", "T-CELL THERAPY REACHES FIRST UK PATIENTS"),
        ("NA", "IOWA: NASA AIDS SAFE DISPOSAL OF OLD EXPLOSIVES"),
    ]),
    ("CLIMATE", [
        ("NA", "THANKSGIVING FLOODS HIT NEW JERSEY, NEW YORK"),
        ("GL", "STRONG EL NINO SHAPES WET US WINTER OUTLOOK"),
        ("SA", "CYCLONE AKVAN WEAKENS AFTER INDIA LANDFALL"),
    ]),
    ("TRANSPORT", [
        ("EU", "FUERTEVENTURA STRIKE COVER ENDS NOV 30"),
        ("SA", "AYODHYA-JANAKPUR RAIL BOOKINGS OPEN"),
        ("NA", "LAX FLIGHTS UNAFFECTED BY LA QUAKE"),
    ]),
    ("CRIME & LAW", [
        ("EU", "AI USE DISRUPTED 25 COURT CASES IN ENGLAND"),
        ("EU", "SARAJEVO PROBES ZUPANIC FOR INCITEMENT"),
        ("ME", "KUWAIT DRONE ATTACK KILLS TWO ITALIANS"),
    ]),
    ("SOCIETY", [
        ("EU", "UK NET MIGRATION LOWEST SINCE 1997"),
        ("EU", "SPAIN HOUSING CRISIS DRIVES SNAP VOTE"),
    ]),
]

REGIONS = ["EAST ASIA", "SOUTH ASIA", "CENTRAL ASIA", "MIDDLE EAST",
           "EUROPE", "AFRICA", "NORTH AMERICA", "LATIN AMERICA",
           "OCEANIA", "GLOBAL"]

TIMELINE = [
    ("01:15", "KAMCHATKA", "M6.7 QUAKE, 188 KM DEEP (SUN LOCAL)"),
    ("08:00", "TAIPEI", "RESULTS: KMT 11 OF 22; REFERENDUM PASSES"),
    ("08:30", "NEW YORK", "MACY'S 100TH PARADE STEPS OFF (SAT)"),
    ("09:00", "MADRID", "POLLS OPEN IN SNAP ELECTION (CET)"),
    ("09:30", "LOS ANGELES", "M5.0 QUAKE, M4.5 AFTERSHOCK (SAT)"),
    ("10:00", "GAZA", "FUNERALS FOR TWO MSF WATCHMEN"),
    ("13:00", "WELLINGTON", "KINGMAKER TALKS AFTER DEADLOCK"),
    ("19:00", "BOLOGNA", "DAVIS CUP FINAL DAY"),
    ("20:00", "MADRID", "POLLS CLOSE; FIRST RESULTS DUE"),
]

# Small scenes strip: (draw function, caption)
STRIP_SCENES = [
    (scene_nuke, "TAIWAN: NUCLEAR VOTE"),
    (scene_volcano, "KAMCHATKA M6.7"),
    (scene_balloon, "MACY'S 100TH PARADE"),
    (scene_tennis, "DAVIS CUP FINAL"),
    (scene_goal, "BRENTFORD 4-0 UTD"),
    (scene_cricket, "PANT'S RECORD SIX"),
    (scene_asteroid, "HERA AT ASTEROID"),
    (scene_solar, "SOLAR CELLS 30.8%"),
    (scene_tractor, "DRIVERLESS TRACTOR"),
    (scene_cyclone, "CYCLONE AKVAN"),
]

# Top stories: (draw function, headline, deck)
TOP_STORIES = [
    (scene_ballot, "SPAIN VOTES IN SNAP ELECTION",
     "38.7M CHOOSE 350 SEATS; FAR RIGHT IN SIGHT OF POWER"),
    (scene_tanker, "TWO MORE TANKERS HIT MINES IN HORMUZ",
     "IRGC NAVY: SHIPS EXPLODED AND CAUGHT FIRE NEAR KHASAB"),
    (scene_quake, "LA SHAKEN BY M5.0 QUAKE, M4.5 AFTERSHOCK",
     "STRONGEST SINCE 2014; NO INJURIES, LAX GLASS BROKEN"),
]

# ------------------------------------------------------------ layout ------

def draw_masthead(cv):
    cv.text_center(512, 12, "THE WORLD IN ONE DAY", 4, INK)
    cv.text_center(512, 44, "SUNDAY 29 NOVEMBER 2026", 2, RED)
    cv.text_center(512, 62,
                   "49 STORIES - 10 REGIONS - 15 FIELDS - 13 SCENES",
                   1, BLUE)
    cv.rect(8, 74, 1008, 2, INK)


def draw_top_stories(cv):
    y = 84
    h = 154
    for i, (fn, headline, deck) in enumerate(TOP_STORIES):
        x = 8 + i * 338
        w = 330
        cv.border(x, y, w, h, INK, 1)
        cv.rect(x + 1, y + 1, w - 2, 99, PAPER)
        fn(cv, x + 4, y + 4, w - 8, 92)
        cv.rect(x, y + 100, w, 1, INK)
        lines = cv.wrap(headline, 26)
        ly = y + 106
        for ln in lines[:2]:
            cv.text(x + 6, ly, ln, 2, INK)
            ly += 15
        cv.text(x + 6, y + 140, deck, 1, GREY)


def draw_map_panel(cv):
    x, y, w, h = 8, 246, 632, 150
    cv.border(x, y, w, h, INK, 1)
    cv.rect(x + 1, y + 1, w - 2, 17, INK)
    cv.text(x + 6, y + 4, "THE WORLD TODAY: 10 PLACES", 2, (255, 255, 255))
    draw_map(cv, x + 4, y + 22, w - 8, 104)
    cv.text(x + 6, y + 130,
            "1 TAIPEI  2 MADRID  3 HORMUZ  4 LOS ANGELES  5 KAMCHATKA", 1, INK)
    cv.text(x + 6, y + 140,
            "6 GAZA  7 NEW DELHI  8 WELLINGTON  9 KARACHI  10 BOLOGNA", 1, INK)


def draw_timeline(cv):
    x, y, w, h = 648, 246, 368, 150
    cv.border(x, y, w, h, INK, 1)
    cv.rect(x + 1, y + 1, w - 2, 17, RED)
    cv.text(x + 6, y + 4, "THE DAY, HOUR BY HOUR (LOCAL)", 2, (255, 255, 255))
    ly = y + 24
    for t, place, what in TIMELINE:
        cv.text(x + 6, ly, t, 1, RED)
        cv.text(x + 44, ly, place + " - " + what, 1, INK)
        ly += 13
    cv.text(x + 6, y + 140, "(SAT) = SATURDAY EVENT, REPORTED SUNDAY", 1, GREY)


def draw_scenes_strip(cv):
    y = 404
    h = 88
    for i, (fn, cap) in enumerate(STRIP_SCENES):
        x = 8 + i * 101
        w = 97
        cv.border(x, y, w, h, INK, 1)
        fn(cv, x + 2, y + 2, w - 4, 62)
        lines = cv.wrap(cap, 15)
        ly = y + 66
        for ln in lines[:2]:
            cv.text(x + 3, ly, ln, 1, INK)
            ly += 8


def draw_fields(cv):
    y0 = 500
    for idx, (name, stories) in enumerate(FIELDS):
        r, c = divmod(idx, 3)
        x = 8 + c * 338
        y = y0 + r * 100
        w, h = 330, 96
        cv.border(x, y, w, h, INK, 1)
        cv.rect(x + 1, y + 1, w - 2, 17, BLUE)
        cv.text(x + 6, y + 4, name, 2, (255, 255, 255))
        cv.text(x + w - 6 - cv.text_w(str(len(stories)), 1), y + 6,
                str(len(stories)), 1, (255, 255, 255))
        ly = y + 21
        for code, text in stories:
            line = "[" + code + "] " + text
            if len(line) > 53:
                line = line[:53]
            cv.text(x + 5, ly, line, 1, INK)
            ly += 9


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_top_stories(cv)
    draw_map_panel(cv)
    draw_timeline(cv)
    draw_scenes_strip(cv)
    draw_fields(cv)
    cv.text_center(512, 1006,
                   "DRAWN FROM REPORTS OF SUNDAY 29 NOVEMBER 2026",
                   1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    write_png(cv, os.path.join(out_dir, "entry.png"))
    n_stories = sum(len(s) for _, s in FIELDS)
    print("stories=%d fields=%d regions=%d scenes=%d" %
          (n_stories, len(FIELDS), len(REGIONS), 3 + len(STRIP_SCENES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
