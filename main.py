#!/usr/bin/env python3
"""news-image-20261128 — "THREE CRISES, ONE SATURDAY"

Draws a 1024x1024 news poster PNG for Saturday 28 November 2026.
Pure Python 3 stdlib: own 5x7 bitmap font, own PNG encoder, no I/O
besides writing /output/entry.png (dir from MAKEFUN_OUTPUT_DIR).
Fully deterministic: no random, no time, no network, no system fonts.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY_TOP = (14, 22, 38)      # #0E1626 gradient top
NAVY_BOT = (10, 15, 26)      # #0A0F1A gradient bottom
PANEL = (16, 26, 43)         # #101A2B
SEA = (22, 39, 60)           # #16273C
LAND = (44, 62, 85)          # #2C3E55
COAST = (74, 96, 118)        # #4A6076
CREAM = (245, 241, 232)      # #F5F1E8
GREY = (154, 167, 184)       # #9AA7B8
DIVIDER = (51, 71, 94)       # #33475E
GRID = (34, 52, 74)          # #22344A
RED = (255, 77, 77)          # #FF4D4D node 1
AMBER = (255, 176, 32)       # #FFB020 node 2
CYAN = (56, 189, 248)        # #38BDF8 node 3
YELLOW = (242, 183, 5)       # #F2B705 dateline
DARK = (11, 18, 32)          # #0B1220

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost column).
FONT = {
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
    'a': (0x00, 0x0E, 0x01, 0x0F, 0x11, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x0E, 0x11, 0x10, 0x10, 0x11, 0x0E),
    'd': (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x0E, 0x11, 0x1F, 0x10, 0x11, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x1A, 0x15, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x1E, 0x11, 0x11, 0x11, 0x11, 0x11),
    'o': (0x00, 0x0E, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10),
    'q': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x01),
    'r': (0x00, 0x16, 0x19, 0x10, 0x10, 0x10, 0x10),
    's': (0x00, 0x0F, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    't': (0x04, 0x04, 0x1F, 0x04, 0x04, 0x04, 0x03),
    'u': (0x00, 0x11, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'x': (0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'y': (0x00, 0x11, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x1F, 0x02, 0x04, 0x08, 0x10, 0x1F),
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
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ',': (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '-': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '\u00b7': (0x00, 0x00, 0x00, 0x0C, 0x0C, 0x00, 0x00),  # middle dot
    '\u2014': (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),  # em dash
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def _idx(x, y):
    return (y * W + x) * 3


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = _idx(x, y)
        buf[i], buf[i + 1], buf[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(W, x1); y1 = min(H, y1)
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = _idx(x0, y)
        buf[i:i + len(row)] = row


def hline(x0, x1, y, c):
    fill_rect(x0, y, x1, y + 1, c)


def vline(x, y0, y1, c):
    fill_rect(x, y0, x + 1, y1, c)


def draw_line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def fill_circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)


def circle(cx, cy, r, c):
    # Midpoint circle outline, 1 px.
    x, y, d = r, 0, 1 - r
    while x >= y:
        for px, py in ((cx + x, cy + y), (cx + y, cy + x), (cx - y, cy + x),
                       (cx - x, cy + y), (cx - x, cy - y), (cx - y, cy - x),
                       (cx + y, cy - x), (cx + x, cy - y)):
            set_px(px, py, c)
        y += 1
        if d <= 0:
            d += 2 * y + 1
        else:
            x -= 1
            d += 2 * (y - x) + 1


def fill_polygon(pts, c, outline=None):
    # Scanline fill for a simple polygon.
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)
    if outline:
        n = len(pts)
        for i in range(n):
            draw_line(pts[i][0], pts[i][1], pts[(i + 1) % n][0],
                      pts[(i + 1) % n][1], outline)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, align='left'):
    if align == 'center':
        x -= text_w(s, scale) // 2
    elif align == 'right':
        x -= text_w(s, scale)
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = g[row]
            if not bits:
                continue
            for col in range(5):
                if bits & (1 << (4 - col)):
                    fill_rect(cx + col * scale, y + row * scale,
                              cx + (col + 1) * scale, y + (row + 1) * scale, c)
        cx += 6 * scale


# ---------------------------------------------------------------- map data
# Stylised continents (rough polygons, readable as a world map).
# All inside the map frame (x 50-974, y 268-568); node sites sit on land.
N_AMERICA = [(69, 307), (166, 276), (262, 284), (310, 323), (281, 371),
             (223, 394), (166, 386), (108, 355), (69, 331)]
S_AMERICA = [(281, 465), (339, 457), (368, 489), (348, 544), (310, 560),
             (281, 513)]
EUROPE = [(493, 292), (550, 276), (589, 292), (570, 323), (522, 331),
          (493, 315)]
AFRICA = [(493, 371), (570, 363), (618, 386), (608, 450), (550, 489),
          (512, 450), (493, 402)]
ASIA = [(618, 284), (762, 268), (907, 292), (936, 355), (858, 394),
        (782, 410), (724, 414), (666, 406), (637, 394), (608, 371),
        (608, 331)]
AUSTRALIA = [(810, 513), (907, 505), (926, 536), (858, 552), (810, 536)]

NODES = [
    # (x, y, number, colour, label, label_mode)
    # Labels 'below' (bukan 'right'): label di kanan node 2 menabrak cincin
    # radar node 1, dan label node 1 menabrak cincinnya sendiri.
    (762, 371, '1', RED, 'KUNAR', 'below'),
    (666, 394, '2', AMBER, 'RIYADH', 'below'),
    (531, 307, '3', CYAN, 'TIRANA', 'below'),
]


def draw_node(x, y, num, c, label, mode):
    # Radar rings (deterministic concentric circles) + halo + filled dot.
    circle(x, y, 32, c)
    circle(x, y, 22, c)
    fill_circle(x, y, 16, c)          # halo disc (same hue, drawn under)
    fill_circle(x, y, 12, c)
    fill_circle(x, y, 12, DARK)      # dark inner disc so the digit pops
    fill_circle(x, y, 11, c)
    draw_text(x, y - 7, num, 2, DARK, align='center')
    if mode == 'right':
        draw_text(x + 26, y - 8, label, 2, CREAM)
    else:  # 'below': centred under the rings, clear of the coastline
        draw_text(x, y + 48, label, 2, CREAM, align='center')


# ---------------------------------------------------------------- poster
def build():
    # Vertical gradient background (quantised per row, deterministic).
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                  for i in range(3))
        row = bytes(c) * W
        i = y * W * 3
        buf[i:i + len(row)] = row

    # --- masthead ---
    draw_text(W // 2, 24, 'THE WORLD TODAY', 6, CREAM, align='center')
    hline(120, 960, 86, DIVIDER)
    draw_text(W // 2, 98, 'SATURDAY \u00b7 28 NOVEMBER 2026', 3, YELLOW,
              align='center')

    # --- headline ---
    draw_text(W // 2, 128, 'SCHOOL BLAST KILLS 10', 7, CREAM, align='center')
    draw_text(W // 2, 184, 'IN AFGHANISTAN', 7, CREAM, align='center')
    draw_text(W // 2, 240, 'Three crises in one Saturday \u2014 Kunar, Riyadh, Tirana',
              2, GREY, align='center')

    # --- world map ---
    fill_rect(50, 268, 974, 568, SEA)
    # graticule
    for gx in range(50, 975, 96):
        vline(gx, 268, 568, GRID)
    for gy in range(268, 569, 76):
        hline(50, 974, gy, GRID)
    for pts in (N_AMERICA, S_AMERICA, EUROPE, AFRICA, ASIA, AUSTRALIA):
        fill_polygon(pts, LAND, outline=COAST)
    # map frame
    hline(50, 974, 268, DIVIDER)
    hline(50, 974, 567, DIVIDER)
    vline(50, 268, 568, DIVIDER)
    vline(973, 268, 568, DIVIDER)
    for (x, y, num, c, label, mode) in NODES:
        draw_node(x, y, num, c, label, mode)

    # --- story blocks ---
    blocks = [
        (RED, 'KUNAR, AFGHANISTAN',
         'Blast at a school kills 10, wounds 110;',
         'mining explosives depot blamed for negligence'),
        (AMBER, 'RIYADH, SAUDI ARABIA',
         'Air defences intercept Houthi missiles;',
         'cruise missile aimed at the capital'),
        (CYAN, 'TIRANA, ALBANIA',
         'Protests turn violent on Independence Day;',
         'thousands demand PM Rama resign'),
    ]
    y = 600
    for i, (c, title, f1, f2) in enumerate(blocks):
        if i:
            hline(80, 1000, y - 18, DIVIDER)
        draw_text(80, y, str(i + 1), 6, c)
        draw_text(150, y + 4, title, 3, CREAM)
        draw_text(150, y + 52, f1, 2, GREY)
        draw_text(150, y + 78, f2, 2, GREY)
        y += 110

    # --- ticker ---
    hline(80, 1000, 940, DIVIDER)
    draw_text(W // 2, 956, 'ALSO: Biggest US bank failure in two years \u2014',
              2, GREY, align='center')
    draw_text(W // 2, 980,
              'United Fidelity closed \u00b7 M6.7 quake in Kamchatka, Russia',
              2, GREY, align='center')

    # --- footer ---
    draw_text(W // 2, 1002, 'SOURCES: AP \u00b7 REUTERS', 2, GREY,
              align='center')


# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    c = struct.pack('>I', len(data)) + typ + data
    return c + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter 0
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    build()
    data = encode_png()
    with open(os.path.join(out_dir, 'entry.png'), 'wb') as f:
        f.write(data)


if __name__ == '__main__':
    main()
