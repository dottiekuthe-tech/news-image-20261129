#!/usr/bin/env python3
"""news-image-20261129: a newspaper front page summing up Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page with six verified stories from
29 November 2026 and writes it to /output/entry.png.

Everything is hand-written with the standard library only:
  * a 5x7 bitmap font drawn pixel by pixel,
  * a PNG encoder built from zlib and struct,
  * no network, no clock, no randomness.
Running the program twice writes byte-identical output.

Stories (each verified against a primary source on 29 Nov 2026):
  1. Spain: PP (133) and Vox (52) win a majority; Sanchez concedes. (Reuters/EFE)
  2. Pakistan sends troops to Saudi Arabia under the Mecca defence pact. (Reuters)
  3. Iran says two tankers hit mines in the Strait of Hormuz. (IRGC/Xinhua)
  4. Israel approves a pilot Gaza stabilisation force. (Reuters)
  5. Drone strikes kill 14 civilians in Sudan's West Kordofan. (AFP/The Hindu)
  6. Japan's births rise for the first time in 11 years. (The Japan Times)
"""

import os
import shutil
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---- palette ---------------------------------------------------------------
PAPER = (246, 241, 229)
INK = (25, 25, 25)
RED = (155, 27, 30)
BLUE = (34, 64, 92)
GREY = (90, 86, 76)
RULE = (201, 191, 168)
LIGHT = (232, 226, 210)

# ---- 5x7 bitmap font -------------------------------------------------------
# Each glyph is 7 rows of 5 characters; "#" is ink, "." is empty.
# Written from scratch for this entry (uppercase, lowercase, digits, punctuation).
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def char_width(scale, spacing):
    return 5 * scale + spacing


def text_width(text, scale, spacing=2):
    if not text:
        return 0
    return len(text) * char_width(scale, spacing) - spacing


def wrap_text(text, max_width, scale, spacing=2):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    unit = char_width(scale, spacing)
    max_chars = max(1, (max_width + spacing) // unit)
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= max_chars:
                line = trial
            else:
                if line:
                    lines.append(line)
                # A single over-long word is hard-split.
                while len(word) > max_chars:
                    lines.append(word[:max_chars])
                    word = word[max_chars:]
                line = word
        if line:
            lines.append(line)
    return lines


# ---- canvas ----------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set_pixel(xx, yy, colour)

    def hline(self, x, y, w, colour, thickness=1):
        self.fill_rect(x, y, w, thickness, colour)

    def vline(self, x, y, h, colour, thickness=1):
        self.fill_rect(x, y, thickness, h, colour)

    def draw_char(self, x, y, ch, scale, colour):
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, colour)

    def draw_text(self, x, y, text, scale, colour, spacing=2):
        cx = x
        for ch in text:
            self.draw_char(cx, y, ch, scale, colour)
            cx += char_width(scale, spacing)
        return cx

    def draw_text_centered(self, cx, y, text, scale, colour, spacing=2):
        x = cx - text_width(text, scale, spacing) // 2
        self.draw_text(x, y, text, scale, colour, spacing)
        return x

    def draw_lines(self, x, y, lines, scale, colour, leading=None, spacing=2):
        if leading is None:
            leading = 7 * scale + 4
        for line in lines:
            self.draw_text(x, y, line, scale, colour, spacing)
            y += leading
        return y


# ---- stories ----------------------------------------------------------------
# (number, kicker, headline, summary, source line)
STORIES = [
    ("01", "SPAIN - ELECTION",
     "Spain swings right as Sanchez concedes defeat",
     "The People's Party won 133 seats and far-right Vox 52, giving the right "
     "a majority in the 350-seat parliament. Sanchez conceded after eight "
     "years in power.",
     "29 Nov 2026 | Reuters / EFE"),
    ("02", "MIDDLE EAST",
     "Pakistan sends troops to Saudi Arabia",
     "Islamabad announced the first deployment under the Mecca defence pact "
     "with Saudi Arabia and Turkey, as Houthi attacks on the kingdom continue.",
     "29 Nov 2026 | Reuters"),
    ("03", "THE GULF",
     "Iran says two tankers hit mines in Hormuz",
     "Iran's Revolutionary Guards said two oil tankers struck naval mines and "
     "caught fire in the Strait of Hormuz. The claim could not be verified.",
     "29 Nov 2026 | IRGC / Xinhua"),
    ("04", "GAZA",
     "Israel approves pilot Gaza stabilisation force",
     "Israel's cabinet approved an initial pilot of the International "
     "Stabilization Force to enter Gaza with one mission: disarming Hamas.",
     "29 Nov 2026 | Reuters"),
    ("05", "SUDAN",
     "Drone strikes kill 14 civilians in West Kordofan",
     "Two drone strikes hit a market vehicle and a restaurant in West "
     "Kordofan, monitors said, blaming army drones. The army denies it.",
     "29 Nov 2026 | AFP / The Hindu"),
    ("06", "JAPAN",
     "Japan's births rise for first time in 11 years",
     "Births to Japanese nationals in Japan rose to 320,458 in the first half "
     "of 2026, up 1,379 on a year earlier, health ministry data showed.",
     "29 Nov 2026 | The Japan Times"),
]


def draw_story(canvas, x, y, width, story, headline_scale, summary_scale):
    number, kicker, headline, summary, source = story
    # Number chip + kicker.
    canvas.fill_rect(x, y, 34, 22, RED)
    canvas.draw_text_centered(x + 17, y + 4, number, 2, PAPER, spacing=1)
    canvas.draw_text(x + 44, y + 4, kicker, 2, RED, spacing=2)
    y += 28
    canvas.hline(x, y, width, RULE, 2)
    y += 10
    lines = wrap_text(headline, width, headline_scale)
    y = canvas.draw_lines(x, y, lines, headline_scale, INK,
                           leading=7 * headline_scale + 3)
    y += 6
    lines = wrap_text(summary, width, summary_scale)
    y = canvas.draw_lines(x, y, lines, summary_scale, INK,
                           leading=7 * summary_scale + 2)
    y += 8
    canvas.draw_text(x, y, source, 2, GREY, spacing=2)
    return y + 7 * 2 + 4


def draw_page():
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    margin = 40
    inner = WIDTH - 2 * margin  # 944

    # --- masthead -----------------------------------------------------------
    y = 30
    canvas.draw_text_centered(WIDTH // 2, y, "THE WORLD TODAY", 6, INK, spacing=4)
    y += 7 * 6 + 12
    canvas.hline(margin, y, inner, INK, 4)
    y += 8
    canvas.hline(margin, y, inner, INK, 1)
    y += 12
    canvas.draw_text_centered(WIDTH // 2, y, "SUNDAY 29 NOVEMBER 2026", 3, RED, spacing=3)
    y += 7 * 3 + 10
    canvas.draw_text_centered(WIDTH // 2, y,
                              "SIX STORIES FROM ONE DAY AROUND THE WORLD",
                              2, GREY, spacing=2)
    y += 7 * 2 + 12
    canvas.hline(margin, y, inner, INK, 2)
    y += 14

    # --- lead story: Spain, full width --------------------------------------
    lead_end = draw_story(canvas, margin, y, inner, STORIES[0], 4, 2)
    y = lead_end + 10
    canvas.hline(margin, y, inner, INK, 2)
    y += 14

    # --- middle stories: two columns, two rows ------------------------------
    col_w = (inner - 32) // 2
    col_x = [margin, margin + col_w + 32]
    row1_end = max(
        draw_story(canvas, col_x[0], y, col_w, STORIES[1], 3, 2),
        draw_story(canvas, col_x[1], y, col_w, STORIES[2], 3, 2),
    )
    # Light horizontal rule separating the two rows of the grid.
    canvas.hline(margin, row1_end + 6, inner, RULE, 2)
    row2_y = row1_end + 14
    row2_end = max(
        draw_story(canvas, col_x[0], row2_y, col_w, STORIES[3], 3, 2),
        draw_story(canvas, col_x[1], row2_y, col_w, STORIES[4], 3, 2),
    )
    y = row2_end + 8
    canvas.hline(margin, y, inner, INK, 2)
    y += 14

    # --- bottom story: Japan, full width ------------------------------------
    end = draw_story(canvas, margin, y, inner, STORIES[5], 3, 2)
    y = end + 10

    # --- footer ---------------------------------------------------------------
    canvas.hline(margin, y, inner, INK, 2)
    y += 12
    canvas.draw_text_centered(
        WIDTH // 2, y,
        "All six stories were first reported on Sunday 29 November 2026.",
        2, GREY, spacing=2)
    y += 7 * 2 + 8
    canvas.draw_text_centered(WIDTH // 2, y, "THE WORLD TODAY - 29 NOVEMBER 2026",
                              2, GREY, spacing=2)
    return canvas


# ---- PNG encoder (hand-written) --------------------------------------------
def png_chunk(chunk_type, data):
    chunk = struct.pack(">I", len(data)) + chunk_type + data
    chunk += struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    return chunk


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for row in range(canvas.height):
        raw.append(0)  # filter type: None
        start = row * stride
        raw += canvas.pixels[start:start + stride]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", ihdr)
    png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += png_chunk(b"IEND", b"")
    return png


# ---- main --------------------------------------------------------------------
def clear_output_dir(path):
    """Remove the contents of path only; never remove path itself."""
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.remove(target)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clear_output_dir(out_dir)
    canvas = draw_page()
    data = encode_png(canvas)
    with open(os.path.join(out_dir, "entry.png"), "wb") as handle:
        handle.write(data)


if __name__ == "__main__":
    main()
