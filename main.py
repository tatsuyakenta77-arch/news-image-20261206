#!/usr/bin/env python3
"""Draw the front page of 6 December 2026 and write it to /output/entry.png.

Python 3.13, standard library only. No network, no files read, no clock:
the same code always draws the same pixels, so two runs write identical
bytes. The output file is written directly to its destination path (never
through a temporary file) and made readable by everyone.

Run locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# A 5x7 bitmap font, drawn by hand for this entry. Each glyph is seven rows
# of five cells; '#' is ink, '.' is blank. Only the characters the front
# page uses are defined.
# ---------------------------------------------------------------------------

_GLYPHS = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# Em dash and middle dot are spelled with plain characters the font has:
# "--" reads as a dash, and "·" is drawn as a small square by draw_text.
_EM_DASH = "--"


def _char_width(scale):
    return 6 * scale


def text_width(text, scale):
    """Pixel width of text at the given scale (6 units per character)."""
    return len(text) * _char_width(scale) - scale


def wrap_text(text, max_chars):
    """Wrap text into lines of at most max_chars characters, on word breaks."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


class Canvas:
    """A plain RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            base = (y * self.width + x) * 3
            self.pixels[base:base + 3] = colour

    def rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            row = colour * (x1 - x0)
            self.pixels[base:base + 3 * (x1 - x0)] = row

    def hline(self, x, y, w, colour, thickness=1):
        self.rect(x, y, w, thickness, colour)

    def vline(self, x, y, h, colour, thickness=1):
        self.rect(x, y, thickness, h, colour)

    def line(self, x0, y0, x1, y1, colour, thickness=1):
        """A straight line by Bresenham's walk, with square thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thickness // 2
        while True:
            self.rect(x0 - half, y0 - half, thickness, thickness, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, radius, colour, fill=False):
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill:
                    if d2 <= radius * radius:
                        self.set(xx, yy, colour)
                else:
                    if radius * radius - radius <= d2 <= radius * radius + radius:
                        self.set(xx, yy, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        """A filled triangle, scanline by scanline."""
        min_y = min(y0, y1, y2)
        max_y = max(y0, y1, y2)
        for yy in range(min_y, max_y + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or (yy == max_y and yy == max(ay, by)):
                    t = (yy - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.rect(xa, yy, xb - xa + 1, 1, colour)

    def draw_text(self, x, y, text, scale, colour):
        """Draw text with the 5x7 font; returns the pixel width drawn."""
        cursor = x
        for ch in text:
            glyph = _GLYPHS.get(ch.upper(), _GLYPHS["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cursor + col * scale, y + row * scale,
                                  scale, scale, colour)
            cursor += _char_width(scale)
        return cursor - x - scale

    def draw_centred(self, cx, y, text, scale, colour):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, colour)


# ---------------------------------------------------------------------------
# PNG encoding: a fixed, deterministic byte stream (no timestamps anywhere).
# ---------------------------------------------------------------------------

def _png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return chunk


def encode_png(canvas):
    width, height = canvas.width, canvas.height
    raw = bytearray()
    for yy in range(height):
        raw.append(0)  # filter: none, every row
        start = yy * width * 3
        raw += canvas.pixels[start:start + width * 3]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", ihdr)
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _png_chunk(b"IEND", b"")
    return png

# ---------------------------------------------------------------------------
# Palette and layout.
# ---------------------------------------------------------------------------

PAPER = bytes((245, 239, 224))   # newsprint cream
INK = bytes((20, 24, 32))        # near-black
NAVY = bytes((18, 33, 61))       # masthead blue
RED = bytes((178, 34, 34))       # headline red
WHITE = bytes((250, 250, 246))
GREY = bytes((90, 92, 96))
LIGHT = bytes((255, 252, 244))   # panel white
GOLD = bytes((201, 138, 20))
ORANGE = bytes((214, 96, 20))
TEAL = bytes((16, 110, 110))
GREEN = bytes((32, 120, 60))

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 24


# ---------------------------------------------------------------------------
# Pictograms: small scenes drawn from rectangles, lines and triangles,
# one per story, so each story reads from its picture as well as its words.
# ---------------------------------------------------------------------------

def draw_flag(cv, x, y, w, h):
    """A waving flag on a pole (United States story)."""
    cv.vline(x + 8, y, h, INK, 3)
    cv.rect(x + 11, y + 2, w - 14, h // 2, RED)
    cv.rect(x + 11, y + 2 + h // 2, w - 14, 4, WHITE)
    cv.rect(x + 11, y + 2 + h // 2 + 8, w - 14, 4, RED)
    cv.rect(x + 11, y + 2, (w - 14) // 2, h // 4, NAVY)
    for i in range(3):
        for j in range(2):
            cv.rect(x + 14 + i * 9, y + 5 + j * 7, 3, 3, WHITE)


def draw_flame(cv, x, y, w, h):
    """A fire in a tunnel mouth (China tunnel story)."""
    cv.rect(x, y + h - 14, w, 14, INK)                    # tunnel floor
    cv.rect(x, y, w, 8, INK)                             # tunnel roof
    cv.vline(x, y, h, INK, 6)
    cv.vline(x + w - 6, y, h, INK, 6)
    cx = x + w // 2
    cv.triangle(cx - 26, y + h - 14, cx, y + 6, cx + 26, y + h - 14, ORANGE)
    cv.triangle(cx - 15, y + h - 14, cx, y + 26, cx + 15, y + h - 14, GOLD)
    cv.triangle(cx - 7, y + h - 14, cx, y + 44, cx + 7, y + h - 14, RED)


def draw_mine(cv, x, y, w, h):
    """A mountain with a crossed pickaxe (Pakistan mine story)."""
    cv.triangle(x, y + h, x + w // 2, y + 8, x + w, y + h, GREY)
    cv.triangle(x + w // 4, y + h, x + w // 2, y + 30, x + w * 3 // 4, y + h, INK)
    cv.line(x + 6, y + h - 10, x + w - 10, y + 12, INK, 4)
    cv.line(x + w - 6, y + h - 10, x + 10, y + 12, INK, 4)
    cv.rect(x + w // 2 - 14, y + h - 8, 28, 8, GOLD)


def draw_podium(cv, x, y, w, h):
    """A press podium with microphones (Washington story)."""
    cv.rect(x + w // 2 - 22, y + 26, 44, h - 26, NAVY)
    cv.rect(x + w // 2 - 30, y + 18, 60, 10, NAVY)
    cv.line(x + w // 2 - 12, y + 20, x + w // 2 - 20, y + 2, INK, 3)
    cv.line(x + w // 2 + 12, y + 20, x + w // 2 + 20, y + 2, INK, 3)
    cv.circle(x + w // 2 - 20, y + 2, 4, INK, fill=True)
    cv.circle(x + w // 2 + 20, y + 2, 4, INK, fill=True)
    cv.draw_text(x + w // 2 - 15, y + 40, "USA", 2, WHITE)


def draw_bars(cv, x, y, w, h):
    """Rising casualty bars under a star (Ukraine war story)."""
    cv.hline(x, y + h - 4, w, INK, 3)
    heights = (18, 30, 44, 62)
    bw = w // 5
    for i, bh in enumerate(heights):
        bx = x + i * bw + 4
        cv.rect(bx, y + h - 4 - bh, bw - 8, bh, RED if i == 3 else NAVY)
    cx, cy = x + w - 14, y + 12
    cv.draw_text(cx - 6, cy - 6, "*", 2, GOLD)


def draw_coin(cv, x, y, w, h):
    """A falling coin chart (markets story)."""
    cv.circle(x + 20, y + 20, 18, GOLD, fill=True)
    cv.circle(x + 20, y + 20, 18, INK)
    cv.draw_text(x + 13, y + 12, "B", 2, NAVY)
    pts = [(x + 38, y + 8), (x + 52, y + 20), (x + 64, y + 16), (x + 78, y + 44)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(ax, ay, bx, by, RED, 3)
    cv.line(pts[-1][0] - 2, pts[-1][1], pts[-1][0] + 8, pts[-1][1] - 8, RED, 3)
    cv.line(pts[-1][0] - 2, pts[-1][1], pts[-1][0] + 8, pts[-1][1] + 6, RED, 3)
    cv.hline(x + 38, y + h - 6, w - 40, INK, 2)


def draw_skyline(cv, x, y, w, h):
    """A Gulf skyline: towers, a shield and a jet (lead story)."""
    base = y + h - 6
    cv.hline(x, base, w, INK, 3)
    towers = [(0, 46), (26, 78), (58, 58), (92, 88), (128, 64), (164, 96), (196, 52)]
    for tx, th in towers:
        cv.rect(x + tx, base - th, 22, th, NAVY)
        for wy in range(base - th + 8, base - 8, 12):
            cv.rect(x + tx + 4, wy, 5, 5, GOLD)
            cv.rect(x + tx + 13, wy, 5, 5, GOLD)
    # A shield over the skyline: the missile stopped.
    sx, sy = x + w // 2 + 30, y + 8
    cv.triangle(sx - 24, sy + 6, sx + 24, sy + 6, sx, sy + 46, TEAL)
    cv.rect(sx - 24, sy + 6, 48, 10, TEAL)
    cv.draw_centred(sx, sy + 16, "SAFE", 1, WHITE)
    # A missile trail arcing up and stopped short, top right.
    cv.line(x + w - 58, y + 62, x + w - 34, y + 34, RED, 3)
    cv.line(x + w - 34, y + 34, x + w - 12, y + 26, RED, 3)
    cv.circle(x + w - 12, y + 26, 4, RED, fill=True)


# ---------------------------------------------------------------------------
# The front page.
# ---------------------------------------------------------------------------

def draw_masthead(cv):
    cv.rect(0, 0, PAGE_W, 112, NAVY)
    cv.draw_centred(PAGE_W // 2, 16, "THE WORLD IN ONE DAY", 4, WHITE)
    cv.draw_centred(PAGE_W // 2, 62, "SUNDAY 6 DECEMBER 2026", 3, GOLD)
    cv.hline(0, 112, PAGE_W, RED, 6)


def draw_lead(cv, y):
    """The lead story band: the Middle East, three stories in one."""
    h = 196
    cv.rect(MARGIN, y, PAGE_W - 2 * MARGIN, h, LIGHT)
    cv.rect(MARGIN, y, PAGE_W - 2 * MARGIN, h, INK)  # border via outline
    cv.rect(MARGIN + 2, y + 2, PAGE_W - 2 * MARGIN - 4, h - 4, LIGHT)
    cv.rect(MARGIN, y, 10, h, RED)
    tx = MARGIN + 28
    cv.draw_text(tx, y + 16, "MIDDLE EAST ON EDGE", 2, RED)
    cv.draw_text(tx, y + 46, "MISSILE AT RIYADH STOPPED", 3, INK)
    cv.draw_text(tx, y + 76, "US F-16 DOWN, PILOT SAVED", 3, INK)
    deck = ("A Houthi missile aimed at the Saudi capital is intercepted. "
            "A US jet goes down in the Gulf and its pilot is rescued off "
            "Oman. At the Doha Forum, Iran says it can hit US bases.")
    lines = wrap_text(deck, 52)
    yy = y + 112
    for line in lines:
        cv.draw_text(tx, yy, line, 2, GREY)
        yy += 22
    draw_skyline(cv, PAGE_W - MARGIN - 268, y + 18, 244, h - 36)


def draw_panel(cv, x, y, w, h, kicker, colour, headline, deck, icon):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, h, INK)
    cv.rect(x + 2, y + 2, w - 4, h - 4, LIGHT)
    cv.hline(x, y, w, RED, 4)
    icon_w = 104
    tx = x + 18
    text_w = w - icon_w - 36
    cv.draw_text(tx, y + 16, kicker, 2, colour)
    max_chars = text_w // _char_width(3)
    lines = wrap_text(headline, max_chars)
    yy = y + 44
    for line in lines:
        cv.draw_text(tx, yy, line, 3, INK)
        yy += 26
    max_deck = text_w // _char_width(2)
    dlines = wrap_text(deck, max_deck)
    yy += 6
    for line in dlines:
        cv.draw_text(tx, yy, line, 2, GREY)
        yy += 21
    icon(cv, x + w - icon_w - 8, y + h - 92, icon_w - 8, 84)


def draw_footer(cv, y):
    cv.hline(MARGIN, y, PAGE_W - 2 * MARGIN, INK, 3)
    line1 = "ALSO: BOLTON JAILED 6 MONTHS - CHELSEA 3-0 LIVERPOOL -"
    line2 = "GUKESH DRAWS GAME 8 - LAGARDE TO LEAD WORLD ECONOMIC FORUM"
    cv.draw_centred(PAGE_W // 2, y + 12, line1, 2, INK)
    cv.draw_centred(PAGE_W // 2, y + 32, line2, 2, INK)
    cv.draw_centred(PAGE_W // 2, y + 52, "ALL STORIES REPORTED 6 DECEMBER 2026", 2, GREY)


def build_page():
    cv = Canvas(PAGE_W, PAGE_H, PAPER)
    draw_masthead(cv)
    draw_lead(cv, 130)
    panels = [
        ("UNITED STATES", RED, "FORT HOOD SHOOTER EXECUTED",
         "Nidal Hasan is put to death by firing squad at Fort Hood, Texas.",
         draw_flag),
        ("CHINA", ORANGE, "TUNNEL FIRE KILLS 26",
         "A truck blaze fills a Fujian expressway tunnel with smoke.",
         draw_flame),
        ("PAKISTAN", GOLD, "8 HOSTAGES KILLED AT GOLD MINE",
         "Militants storm the Reko Diq camp. All the gunmen are killed.",
         draw_mine),
        ("WASHINGTON", NAVY, "WALTZ IS NEW PRESS SECRETARY",
         "Trump picks UN envoy Mike Waltz for the White House podium.",
         draw_podium),
        ("UKRAINE WAR", TEAL, "600,000 RUSSIAN TROOPS KILLED",
         "The MI6 chief gives the toll as strikes hit Kyiv again.",
         draw_bars),
        ("MARKETS", GREEN, "BITCOIN BELOW $41,000",
         "Halved in a month as AI-encryption fears hit crypto.",
         draw_coin),
    ]
    grid_y = 342
    pw = (PAGE_W - 2 * MARGIN - 16) // 2
    ph = 194
    for i, (kicker, colour, headline, deck, icon) in enumerate(panels):
        px = MARGIN + (i % 2) * (pw + 16)
        py = grid_y + (i // 2) * (ph + 16)
        draw_panel(cv, px, py, pw, ph, kicker, colour, headline, deck, icon)
    draw_footer(cv, 956)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build_page())
    dest = os.path.join(out_dir, "entry.png")
    # Write straight to the destination path, never through a temp file,
    # so the grader reads exactly the bytes this program wrote.
    fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        view = memoryview(png)
        while view:
            written = os.write(fd, view)
            view = view[written:]
    finally:
        os.close(fd)
    os.chmod(dest, 0o644)
    size = os.path.getsize(dest)
    print(f"wrote {dest}: {size} bytes, 1024x1024 PNG")


if __name__ == "__main__":
    main()
