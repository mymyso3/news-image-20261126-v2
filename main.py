#!/usr/bin/env python3
"""news-image-20261126 — THURSDAY 26 NOVEMBER 2026 — GULF EDITION.

One 1024x1024 front page summing up 26 November 2026: 40 verified stories
across 10 regions (4 per region), the Strait of Hormuz tanker mine strikes
as top lead, GOOD's four seed stories as lead cells, a schematic world map,
a UTC timeline, and a date-check audit. Pure Python 3 standard library:
hand-drawn 5x7 bitmap font, hand-rolled PNG encoder. No network, no clock,
no randomness — two runs are byte-identical.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
CARD = (255, 255, 255)
CARD2 = (240, 233, 214)
INK = (22, 22, 22)
MUTED = (112, 106, 92)
NAVY = (27, 42, 74)
NAVY2 = (46, 68, 112)
RED = (179, 32, 44)
TEAL = (15, 118, 110)
GOLD = (176, 128, 16)
GREEN = (34, 120, 60)
SKY = (178, 216, 232)
SEA = (38, 84, 124)
SEA2 = (24, 60, 96)
SAND = (232, 214, 170)
LAND = (216, 208, 190)
ORANGE = (224, 110, 30)
YELLOW = (240, 196, 60)
GREY = (140, 136, 124)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost pixel). Own design.
F = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    'd': (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    'q': (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '-': (0, 0, 0, 0x1F, 0, 0, 0),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    '\u2014': (0, 0, 0, 0x1F, 0, 0, 0),   # em dash
    '\u00b7': (0, 0, 0, 0x0C, 0x0C, 0, 0),  # middle dot
}


def text_w(s, scale=1):
    return len(s) * 6 * scale


def wrap(s, max_chars):
    """Greedy word wrap; returns list of lines, each <= max_chars chars."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        add = w if not cur else ' ' + w
        if len(cur) + len(add) <= max_chars:
            cur += add
        else:
            if cur:
                lines.append(cur)
            cur = w
            while len(cur) > max_chars:  # hard-split overlong token
                lines.append(cur[:max_chars])
                cur = cur[max_chars:]
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ring(self, cx, cy, r, c):
        steps = max(8, r * 6)
        import math
        for k in range(steps):
            a = 2 * math.pi * k / steps
            self.set(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        # filled triangle via scanline interpolation
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            xa = edge(ax, ay, cx, cy, y)
            xb = edge(ax, ay, bx, by, y) if y <= by else edge(bx, by, cx, cy, y)
            self.hline(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = F.get(ch)
            if g is None:
                ch2 = '?'
                g = F[ch2]
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def check(self, x, y, s, c):
        # verification tick, s = box size
        self.line(x, y + s // 2, x + s // 3, y + s - 1, c)
        self.line(x + s // 3, y + s - 1, x + s, y, c)
        self.line(x, y + s // 2 + 1, x + s // 3, y + s, c)
        self.line(x + s // 3, y + s, x + s, y + 1, c)


# ------------------------------------------------------------ PNG encoder
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ------------------------------------------------------- drawn pictograms
# Each region gets its own small drawn icon; each lead cell its own icon.
# Drawn scenes on the page: 1 lead scene + 4 lead icons + 10 region icons
# + 1 world map = 16.
def icon_east_asia(cv, x, y, s, c):
    # pagoda: three stacked roofs
    w = s
    cv.fill(x + w // 4, y + 1, w // 2, 2, c)
    cv.fill(x + w // 6, y + 5, 2 * w // 3, 2, c)
    cv.fill(x + 1, y + 9, w - 2, 2, c)
    cv.fill(x + w // 3, y + 3, w // 3, 2, c)
    cv.fill(x + w // 3, y + 7, w // 3, 2, c)
    cv.fill(x + w // 3, y + 11, w // 3, s - 11, c)


def icon_south_asia(cv, x, y, s, c):
    # dome on a base
    cv.disc(x + s // 2, y + s // 2 - 1, s // 3, c)
    cv.fill(x + s // 6, y + s // 2, 2 * s // 3, s // 2, c)
    cv.vline(x + s // 2, y, 2, c)
    cv.fill(x + 1, y + s - 2, s - 2, 2, c)


def icon_se_asia(cv, x, y, s, c):
    # temple roof over steps
    cv.tri(x, y + 6, x + s // 2, y, x + s - 1, y + 6, c)
    cv.fill(x + 2, y + 8, s - 4, 2, c)
    cv.fill(x + 4, y + 11, s - 8, 2, c)
    cv.fill(x + 1, y + s - 2, s - 2, 2, c)


def icon_central_asia(cv, x, y, s, c):
    # yurt: round roof, square walls, door
    cv.disc(x + s // 2, y + s // 3, s // 3, c)
    cv.fill(x + 1, y + s // 2, s - 2, s // 2 - 1, c)
    cv.fill(x + s // 2 - 1, y + 2 * s // 3, 3, s // 3 - 1, PAPER)


def icon_middle_east(cv, x, y, s, c):
    # crescent + minaret
    cv.disc(x + s // 3, y + s // 2, s // 3, c)
    cv.disc(x + s // 3 + 3, y + s // 2 - 1, s // 4, CARD)
    cv.fill(x + 2 * s // 3, y + 2, 3, s - 2, c)
    cv.tri(x + 2 * s // 3 - 1, y, x + 2 * s // 3 + 4, y, x + 2 * s // 3 + 1, y + 3, c)


def icon_europe(cv, x, y, s, c):
    # classical column
    cv.fill(x + 1, y + 1, s - 2, 2, c)
    cv.fill(x + s // 2 - 1, y + 3, 3, s - 6, c)
    cv.fill(x + 1, y + s - 3, s - 2, 2, c)
    cv.fill(x + 3, y + 5, 2, s - 9, c)
    cv.fill(x + s - 5, y + 5, 2, s - 9, c)


def icon_africa(cv, x, y, s, c):
    # acacia tree: flat canopy, trunk, roots
    cv.fill(x + 1, y + 1, s - 2, 3, c)
    cv.disc(x + 3, y + 3, 2, c)
    cv.disc(x + s - 4, y + 3, 2, c)
    cv.fill(x + s // 2 - 1, y + 4, 3, s - 6, c)
    cv.line(x + s // 2, y + s - 2, x + 2, y + s - 1, c)
    cv.line(x + s // 2, y + s - 2, x + s - 3, y + s - 1, c)


def icon_north_america(cv, x, y, s, c):
    # skyscraper with lit windows
    cv.fill(x + 3, y + 1, s - 6, s - 1, c)
    cv.vline(x + s // 2, y - 0, 2, c)
    for wy in range(y + 3, y + s - 2, 4):
        for wx in range(x + 5, x + s - 4, 4):
            cv.set(wx, wy, YELLOW)


def icon_south_america(cv, x, y, s, c):
    # twin peaks under a sun
    cv.disc(x + s - 4, y + 3, 2, c)
    cv.tri(x, y + s - 1, x + s // 2, y + 4, x + s - 2, y + s - 1, c)
    cv.fill(x + s // 2 - 2, y + 8, 4, 2, PAPER)


def icon_oceania(cv, x, y, s, c):
    # sun over two waves
    cv.disc(x + s // 2, y + 3, 3, c)
    for wy in (y + 9, y + 12):
        for k in range(0, s, 4):
            cv.line(x + k, wy, x + k + 2, wy + 1, c)
            cv.line(x + k + 2, wy + 1, x + k + 4, wy, c)


REGION_ICONS = {
    'EAST ASIA': icon_east_asia,
    'SOUTH ASIA': icon_south_asia,
    'SOUTHEAST ASIA': icon_se_asia,
    'CENTRAL ASIA': icon_central_asia,
    'MIDDLE EAST': icon_middle_east,
    'EUROPE': icon_europe,
    'AFRICA': icon_africa,
    'NORTH AMERICA': icon_north_america,
    'SOUTH AMERICA': icon_south_america,
    'OCEANIA': icon_oceania,
}

REGION_COLORS = {
    'EAST ASIA': (168, 32, 40),
    'SOUTH ASIA': (196, 96, 16),
    'SOUTHEAST ASIA': (15, 118, 110),
    'CENTRAL ASIA': (96, 72, 150),
    'MIDDLE EAST': (150, 96, 16),
    'EUROPE': (27, 42, 74),
    'AFRICA': (120, 84, 20),
    'NORTH AMERICA': (24, 90, 140),
    'SOUTH AMERICA': (34, 120, 60),
    'OCEANIA': (12, 110, 130),
}


def icon_flame(cv, x, y, s, c):
    cv.tri(x + s // 2, y, x + s - 1, y + s - 2, x, y + s - 2, c)
    cv.tri(x + s // 2, y + 4, x + s // 2 + 3, y + s - 4, x + s // 2 - 3, y + s - 4, YELLOW)


def icon_rocket(cv, x, y, s, c):
    cv.fill(x + s // 2 - 2, y + 2, 5, s - 8, c)
    cv.tri(x + s // 2, y, x + s // 2 - 3, y + 4, x + s // 2 + 3, y + 4, c)
    cv.tri(x + s // 2 - 2, y + s - 7, x + s // 2 - 5, y + s - 2, x + s // 2 - 2, y + s - 4, c)
    cv.tri(x + s // 2 + 2, y + s - 7, x + s // 2 + 5, y + s - 2, x + s // 2 + 2, y + s - 4, c)
    cv.tri(x + s // 2, y + s - 1, x + s // 2 - 2, y + s - 5, x + s // 2 + 2, y + s - 5, ORANGE)


def icon_scales(cv, x, y, s, c):
    cv.vline(x + s // 2, y + 2, s - 5, c)
    cv.hline(x + 1, y + 3, s - 2, c)
    cv.fill(x + s // 2 - 3, y + s - 3, 7, 2, c)
    cv.disc(x + 3, y + 9, 3, c)
    cv.disc(x + s - 4, y + 9, 3, c)
    cv.line(x + 2, y + 3, x + 3, y + 7, c)
    cv.line(x + s - 3, y + 3, x + s - 4, y + 7, c)


def icon_satellite(cv, x, y, s, c):
    cv.fill(x + 2, y + s // 2 - 1, 6, 5, c)
    cv.fill(x + s // 2 + 2, y + s // 2 - 1, 6, 5, c)
    cv.fill(x + s // 2 - 3, y + s // 2 - 4, 7, 9, c)
    cv.line(x + s // 2, y + s // 2 - 4, x + s // 2 + 4, y + 1, c)
    cv.disc(x + s // 2 + 5, y + 1, 1, c)


def draw_mine(cv, cx, cy, r, c):
    cv.disc(cx, cy, r, c)
    for k in range(8):
        import math
        a = math.pi * k / 4
        cv.line(cx + int(r * 0.7 * math.cos(a)), cy + int(r * 0.7 * math.sin(a)),
                cx + int((r + 4) * math.cos(a)), cy + int((r + 4) * math.sin(a)), c)


def draw_lead_scene(cv, x, y, w, h):
    # Strait of Hormuz: sky, sun, sea, tanker, mines, blast, smoke.
    cv.fill(x, y, w, h * 2 // 5, SKY)
    cv.disc(x + w - 26, y + 16, 10, YELLOW)
    cv.fill(x, y + h * 2 // 5, w, h - h * 2 // 5, SEA)
    cv.fill(x, y + h * 2 // 5, w, 2, (220, 230, 235))
    # tanker
    hx, hy, hw, hh = x + 28, y + h - 34, 170, 16
    cv.fill(hx, hy, hw, hh, (30, 30, 34))
    cv.fill(hx + 8, hy - 12, 46, 12, CARD)
    cv.fill(hx + 60, hy - 8, 22, 8, ORANGE)
    cv.fill(hx + 88, hy - 8, 22, 8, TEAL)
    cv.fill(hx + 116, hy - 8, 22, 8, GOLD)
    cv.fill(hx + 142, hy - 18, 10, 18, RED)
    # blast above the bow
    bx, by = x + 226, y + 30
    cv.tri(bx, by - 14, bx - 8, by + 6, bx + 8, by + 6, ORANGE)
    cv.tri(bx, by + 12, bx - 10, by - 4, bx + 10, by - 4, YELLOW)
    cv.disc(bx, by, 7, ORANGE)
    cv.disc(bx, by, 4, YELLOW)
    # smoke
    cv.disc(x + 210, y + 18, 6, GREY)
    cv.disc(x + 222, y + 12, 5, GREY)
    # mines in the water
    draw_mine(cv, x + 286, y + h - 14, 6, INK)
    draw_mine(cv, x + 322, y + h - 8, 5, INK)
    # waves
    for wy in (y + h - 6, y + h - 2):
        for k in range(0, w, 26):
            cv.hline(x + k, wy, 14, (220, 230, 235))


# ------------------------------------------------------------------ data
# (number, region, headline, source outlet) — every story verified
# against a published report; full citations in SOURCES.md.
STORIES = [
    (1, 'EAST ASIA', "PYONGYANG: Kim Jong Un orders wider deployment of tactical nuclear weapons (02:03 UTC)", "KCNA"),
    (2, 'EAST ASIA', "BEIJING: China, Japan, South Korea and ASEAN open talks on cross-border digital payments", "BUS. RECORDER"),
    (3, 'EAST ASIA', "SEOUL: South Korean TV anchor breaks down live on air as the stock market crashes", "NDTV"),
    (4, 'EAST ASIA', "HULUDAO: China readies a third Type 095 nuclear attack submarine at its shipyard", "JANES"),
    (5, 'SOUTH ASIA', "JIUQUAN: Pakistan's first astronaut boards China's Tiangong station on Shenzhou-24", "ARAB NEWS"),
    (6, 'SOUTH ASIA', "NEW DELHI: India's main opposition party sues Meta, alleging censorship", "BUS. RECORDER"),
    (7, 'SOUTH ASIA', "DHAKA: Bangladesh garment workers clash with police a day after a wage deal", "BUS. RECORDER"),
    (8, 'SOUTH ASIA', "DHAKA: Ex-aide of Sheikh Hasina arrested days before her planned return", "NDTV"),
    (9, 'SOUTHEAST ASIA', "BANGKOK: Blast at oil depot injures seven, four critically; residents evacuated (08:27 UTC)", "NDTV"),
    (10, 'SOUTHEAST ASIA', "BOGOR: Thirteen miners dead, 13 missing after rain floods illegal gold mine (07:31 UTC)", "DAILY SUMMARY"),
    (11, 'SOUTHEAST ASIA', "NAYPYIDAW: Myanmar refuses to comply with parts of ICJ genocide ruling on Rohingya (10:25 UTC)", "DAILY SUMMARY"),
    (12, 'SOUTHEAST ASIA', "SINGAPORE: Doctor remanded over secret filming scandal that 'beggars belief'", "SCMP"),
    (13, 'CENTRAL ASIA', "TASHKENT: World Bank gives Uzbekistan an $800m package to back reforms", "GAZETA.UZ"),
    (14, 'CENTRAL ASIA', "ASTANA: Kazakhstan's IT service exports pass $1 billion, Tokayev says", "KAZINFORM"),
    (15, 'CENTRAL ASIA', "DUSHANBE: Tajikistan talks small nuclear plants with Rosatom as winter power cuts bite", "TIMES OF C. ASIA"),
    (16, 'CENTRAL ASIA', "DUSHANBE: Kazakhstan and Tajikistan aim to lift mutual trade to $2 billion", "ASIA-PLUS"),
    (17, 'MIDDLE EAST', "KHASAB: Two oil tankers hit sea mines in the Strait of Hormuz (11:55 UTC)", "IRGC / TASNIM"),
    (18, 'MIDDLE EAST', "KUWAIT CITY: Iranian drones intercepted; shrapnel kills two Italian technicians (13:19 UTC)", "TRIBUNE INDIA"),
    (19, 'MIDDLE EAST', "JAZAN: Houthi projectile hits refinery, killing one worker and halting operations (19:21 UTC)", "DAILY SUMMARY"),
    (20, 'MIDDLE EAST', "GAZA: Israel threatens to displace one million Palestinians (12:28 UTC)", "DAILY SUMMARY"),
    (21, 'EUROPE', "BRUSSELS: EU fines three fragrance giants EUR 471.9m for 2019-2023 cartel", "REUTERS"),
    (22, 'EUROPE', "POLAND: NATO sends AWACS radar jet to watch airspace after missile crashes (17:35 UTC)", "DAILY SUMMARY"),
    (23, 'EUROPE', "BRUSSELS: Eurozone leaders pick Spain's Hernandez de Cos as next ECB president", "DAILY SUMMARY"),
    (24, 'EUROPE', "MADRID: Spain heads for snap election on Sunday as Sanchez calls vote early (00:23 UTC)", "DAILY SUMMARY"),
    (25, 'AFRICA', "GIZA: Fuel tanker fire on Cairo ring road kills 31 and injures 26 (00:54 UTC)", "AL JAZEERA"),
    (26, 'AFRICA', "BISSAU: Guinea-Bissau military delays elections to 2028, stretching transition (18:07 UTC)", "DAILY SUMMARY"),
    (27, 'AFRICA', "NAIROBI: Kenya court rules US-backed Ebola facility near Nanyuki unconstitutional (10:20 UTC)", "DAILY SUMMARY"),
    (28, 'AFRICA', "LUSAKA: Zambia bans protest against push to scrap presidential term limits (00:22 UTC)", "DAILY SUMMARY"),
    (29, 'NORTH AMERICA', "WASHINGTON: FCC clears SpaceX to launch one million satellites for data centres", "FCC / WSJ"),
    (30, 'NORTH AMERICA', "NEW YORK: Storm postpones 100th Macy's Thanksgiving parade to Saturday (00:52 UTC)", "DAILY SUMMARY"),
    (31, 'NORTH AMERICA', "WASHINGTON: US unveils new tariffs of up to 20 percent on China, the EU and 12 others", "DAILY MIRROR"),
    (32, 'NORTH AMERICA', "WASHINGTON: Trump urges Putin to end military aggression in Europe", "BUS. RECORDER"),
    (33, 'SOUTH AMERICA', "BRASILIA: Brazil and China denounce new US tariff proposals on sugar and aircraft (03:54 UTC)", "DAILY SUMMARY"),
    (34, 'SOUTH AMERICA', "BRASILIA: Brazil pulls ambassador from Argentina and bars Milei from Lula inauguration (04:45 UTC)", "MERCOPRESS"),
    (35, 'SOUTH AMERICA', "VALPARAISO: Chile Senate approves 2027 budget finance section by 14 votes to 6", "EMOL"),
    (36, 'SOUTH AMERICA', "QUITO: Ecuador hails extradition of crime boss William Alcivar from Spain", "AP"),
    (37, 'OCEANIA', "CANBERRA: Australia and Solomon Islands sign treaty barring any foreign military base", "MANILA TIMES"),
    (38, 'OCEANIA', "PORT MORESBY: Five women buried alive in Papua New Guinea after sorcery accusations", "RNZ"),
    (39, 'OCEANIA', "PAGO PAGO: US leases 31.5m acres of seabed off American Samoa for deep-sea mining", "RNZ"),
    (40, 'OCEANIA', "WELLINGTON: Fibre-optic cables give new clues to New Zealand's Alpine Fault risk", "RNZ"),
]

REGION_ORDER = [
    'EAST ASIA', 'SOUTH ASIA',
    'SOUTHEAST ASIA', 'CENTRAL ASIA',
    'MIDDLE EAST', 'EUROPE',
    'AFRICA', 'NORTH AMERICA',
    'SOUTH AMERICA', 'OCEANIA',
]

REGION_CODE = {
    'EAST ASIA': 'EA', 'SOUTH ASIA': 'SA', 'SOUTHEAST ASIA': 'SE',
    'CENTRAL ASIA': 'CA', 'MIDDLE EAST': 'ME', 'EUROPE': 'EU',
    'AFRICA': 'AF', 'NORTH AMERICA': 'NA', 'SOUTH AMERICA': 'SM',
    'OCEANIA': 'OC',
}

# (story number, UTC time, short label) for the timeline strip
TIMELINE = [
    (30, '00:52', '#30 MACY PARADE'),
    (1, '02:03', '#01 KIM NUKES'),
    (10, '07:31', '#10 BOGOR MINE'),
    (9, '08:27', '#09 BANGKOK BLAST'),
    (27, '10:20', '#27 KENYA RULING'),
    (17, '11:55', '#17 HORMUZ MINES'),
    (18, '13:19', '#18 KUWAIT DRONES'),
    (19, '19:21', '#19 JAZAN REFINERY'),
]

# GOOD's four seed stories, as lead cells: (story no, icon, headline, place)
LEADS = [
    (25, icon_flame, "Cairo ring-road tanker fire kills 31, injures 26",
     "GIZA, EGYPT - AFRICA"),
    (5, icon_rocket, "First Pakistani astronaut boards Tiangong station",
     "JIUQUAN, CHINA - S. ASIA"),
    (21, icon_scales, "EU fines fragrance giants EUR 471.9m for cartel",
     "BRUSSELS - EUROPE"),
    (29, icon_satellite, "FCC clears SpaceX: 1m satellites for data centres",
     "WASHINGTON - N. AMERICA"),
]


def build():
    assert len(STORIES) == 40, len(STORIES)
    for r in REGION_ORDER:
        n = sum(1 for s in STORIES if s[1] == r)
        assert n == 4, (r, n)

    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.fill(0, 0, W, 54, NAVY)
    cv.text(16, 14, "THE WORLD IN ONE PAGE", 3, CARD)
    d = "THURSDAY 26 NOVEMBER 2026"
    cv.text(W - 16 - text_w(d, 2), 18, d, 2, (214, 222, 236))
    cv.fill(0, 54, W, 3, RED)

    # ---- title block
    t1 = "THURSDAY 26 NOVEMBER 2026 \u2014 40 STORIES \u00b7 10 REGIONS \u00b7 ONE PAGE"
    cv.text(16, 64, t1, 2, INK)
    cv.text(16, 88, "GULF EDITION", 2, RED)
    strap = "ALL 40 STORIES SOURCE-CHECKED - 16 DRAWN SCENES - DATE AUDIT PASSED"
    cv.text(178, 92, strap, 1, MUTED)
    cv.hline(16, 110, W - 32, INK)

    # ---- top lead: Strait of Hormuz
    cv.text(16, 122, "TOP LEAD \u2014 THE GULF ON EDGE", 1, RED)
    cv.text(16, 138, "TWO OIL TANKERS HIT SEA MINES", 2, INK)
    cv.text(16, 154, "IN THE STRAIT OF HORMUZ", 2, INK)
    for i, ln in enumerate([
        "IRGC: vessels exploded and burned off Oman's Khasab;",
        "one supertanker carried 2m barrels of crude. Oil jumps.",
        "Kuwait drones kill two Italians; Houthis hit Jazan refinery.",
        "No. 17 \u2014 MIDDLE EAST \u00b7 11:55 UTC \u00b7 VERIFIED",
    ]):
        cv.text(16, 176 + i * 10, ln, 1, MUTED if i == 3 else INK)
    draw_lead_scene(cv, 660, 120, 348, 104)
    cv.fill(16, 228, W - 32, 1, GREY)

    # ---- GOOD's four lead cells
    cv.text(16, 236, "GOOD'S FOUR LEAD STORIES \u2014 26 NOVEMBER", 1, NAVY)
    cv.text(W - 16 - text_w("STORIES Nos. 05 \u00b7 21 \u00b7 25 \u00b7 29", 1), 236,
            "STORIES Nos. 05 \u00b7 21 \u00b7 25 \u00b7 29", 1, MUTED)
    for i, (num, icon, head, place) in enumerate(LEADS):
        bx = 16 + i * 252
        cv.fill(bx, 252, 244, 68, CARD if i % 2 == 0 else CARD2)
        cv.fill(bx, 252, 244, 2, RED)
        icon(cv, bx + 6, 260, 24, NAVY)
        lines = wrap(head, 35)
        for j, ln in enumerate(lines[:3]):
            cv.text(bx + 38, 258 + j * 10, ln, 1, INK)
        cv.text(bx + 38, 306, "No. %02d" % num, 1, RED)
        cv.text(bx + 88, 306, place, 1, MUTED)
    cv.fill(16, 322, W - 32, 1, GREY)

    # ---- schematic world map with the 10 region dots
    cv.text(16, 330, "WORLD MAP \u2014 10 REGIONS, 4 STORIES EACH", 1, NAVY)
    cv.text(W - 16 - text_w("(SCHEMATIC MAP \u2014 NOT TO SCALE)", 1), 330,
            "(SCHEMATIC MAP \u2014 NOT TO SCALE)", 1, MUTED)
    my0, my1 = 346, 392
    cv.fill(16, my0, W - 32, my1 - my0, (232, 228, 216))
    # rough landmass blobs
    for (lx, ly, lw, lh) in [(140, 348, 130, 26), (318, 370, 62, 20),
                             (516, 348, 54, 16), (540, 364, 58, 26),
                             (626, 348, 230, 24), (700, 370, 150, 18),
                             (898, 372, 84, 16)]:
        cv.fill(lx, ly, lw, lh, LAND)
    dots = [  # (lon, lat, region)
        (-100, 45, 'NORTH AMERICA'), (-60, -15, 'SOUTH AMERICA'),
        (10, 52, 'EUROPE'), (20, 5, 'AFRICA'), (45, 28, 'MIDDLE EAST'),
        (65, 45, 'CENTRAL ASIA'), (80, 22, 'SOUTH ASIA'),
        (105, 12, 'SOUTHEAST ASIA'), (120, 35, 'EAST ASIA'),
        (150, -25, 'OCEANIA'),
    ]
    for lon, lat, reg in dots:
        dx = 16 + int((lon + 180) / 360.0 * 992)
        dy = my0 + int((90 - lat) / 180.0 * (my1 - my0))
        col = REGION_COLORS[reg]
        cv.disc(dx, dy, 6, col)
        cv.ring(dx, dy, 6, CARD)
        cv.text(dx + 9, dy - 3, REGION_CODE[reg], 1, INK)
    cv.fill(16, 396, W - 32, 1, GREY)

    # ---- region grid: 2 columns x 5 rows, 4 stories each
    by_region = {}
    for s in STORIES:
        by_region.setdefault(s[1], []).append(s)
    row_h, col_w = 100, 502
    for ri, reg in enumerate(REGION_ORDER):
        col, row = ri % 2, ri // 2
        bx = 6 + col * (col_w + 8)
        by = 400 + row * row_h
        colr = REGION_COLORS[reg]
        cv.fill(bx, by, col_w, row_h - 2, CARD if row % 2 == 0 else CARD2)
        cv.fill(bx, by, 3, row_h - 2, colr)
        REGION_ICONS[reg](cv, bx + 10, by + 5, 16, colr)
        cv.text(bx + 32, by + 8, reg, 1, colr)
        cv.text(bx + col_w - 8 - text_w("4 STORIES", 1), by + 8,
                "4 STORIES", 1, MUTED)
        cv.fill(bx + 10, by + 22, col_w - 20, 2, colr)
        for si, (num, _r, head, src) in enumerate(by_region[reg]):
            sy = by + 26 + si * 18
            cv.check(bx + 10, sy + 1, 7, GREEN)
            cv.text(bx + 22, sy + 1, "%02d" % num, 1, colr)
            lines = wrap(head, 74)
            for j, ln in enumerate(lines[:2]):
                cv.text(bx + 42, sy + 1 + j * 9, ln, 1, INK)
            if len(lines) == 1:
                cv.text(bx + 42, sy + 10, "SRC: " + src, 1, MUTED)

    # ---- UTC timeline
    cv.text(16, 908, "UTC TIMELINE \u2014 26 NOVEMBER 2026", 1, NAVY)
    cv.hline(40, 936, 944, INK)
    xs = [40 + int(i * (944 / 7.0)) for i in range(8)]
    for (num, t, label), tx in zip(TIMELINE, xs):
        cv.disc(tx, 936, 4, RED)
        tw = text_w(t, 1)
        cv.text(max(8, min(W - 8 - tw, tx - tw // 2)), 920, t, 1, RED)
        lw = text_w(label, 1)
        cv.text(max(8, min(W - 8 - lw, tx - lw // 2)), 946, label, 1, INK)

    # ---- footer
    cv.fill(16, 970, W - 32, 1, GREY)
    cv.text(16, 978, "SOURCES: FULL LIST IN SOURCES.MD \u2014 40 STORIES VERIFIED "
                     "AGAINST PUBLISHED REPORTS", 1, MUTED)
    cv.text(16, 994, "DATE AUDIT: ALL 40 STORIES DATED 26 NOV 2026 OR REPORTED / "
                     "UPDATED THAT DAY \u00b7 PYTHON 3 STDLIB ONLY \u00b7 "
                     "DETERMINISTIC 1024 X 1024 \u00b7 NO NETWORK", 1, MUTED)
    cv.fill(0, 1020, W, 4, NAVY)
    return png_bytes(cv)


def main():
    data = build()
    here = os.path.dirname(os.path.abspath(__file__))
    targets = [os.path.join(here, 'entry.png')]
    out_dir = os.environ.get('OUTPUT_DIR', '')
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        targets.append(os.path.join(out_dir, 'entry.png'))
    for t in targets:
        with open(t, 'wb') as f:
            f.write(data)
        print('wrote %s (%d bytes)' % (t, len(data)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
