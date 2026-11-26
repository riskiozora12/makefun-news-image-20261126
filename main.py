#!/usr/bin/env python3
"""The World in One Day -- Thursday 26 November 2026.

A deterministic newspaper front page: 42 dated stories from 10 regions,
drawn with a hand-built 5x7 bitmap font and a hand-written PNG encoder.
Standard library only, no network, no randomness: two runs write the
same bytes to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import hashlib
import os
import struct
import sys
import zlib

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 26
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (255, 255, 255)
INK = (12, 12, 12)
RED = (168, 24, 24)
GREY = (110, 110, 110)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one row per string, '#' = ink. Uppercase, digits and
# the punctuation the headlines need. Unknown characters draw as '?'.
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

GLYPH_W = 5
GLYPH_H = 7
ADVANCE = 6  # glyph width + 1 pixel gap, in font units


def text_width(text, scale):
    """Pixel width of text at the given scale (no trailing gap)."""
    if not text:
        return 0
    return len(text) * ADVANCE * scale - scale


def draw_glyph(buf, x, y, rows, scale, color):
    for r in range(GLYPH_H):
        row = rows[r]
        for c in range(GLYPH_W):
            if row[c] != "1":
                continue
            px = x + c * scale
            py = y + r * scale
            for dy in range(scale):
                base = ((py + dy) * PAGE_W + px) * 3
                for dx in range(scale):
                    off = base + dx * 3
                    buf[off] = color[0]
                    buf[off + 1] = color[1]
                    buf[off + 2] = color[2]


def draw_text(buf, x, y, text, scale, color):
    cx = x
    for ch in text:
        rows = FONT.get(ch, FONT["?"])
        draw_glyph(buf, cx, y, rows, scale, color)
        cx += ADVANCE * scale
    return cx


def draw_text_centered(buf, y, text, scale, color):
    x = (PAGE_W - text_width(text, scale)) // 2
    draw_text(buf, x, y, text, scale, color)


def fill_rect(buf, x, y, w, h, color):
    for row in range(y, y + h):
        base = (row * PAGE_W + x) * 3
        for col in range(w):
            off = base + col * 3
            buf[off] = color[0]
            buf[off + 1] = color[1]
            buf[off + 2] = color[2]


# ---------------------------------------------------------------- news
# 42 stories, all dated Thursday 26 November 2026, in 10 regions.
# Each entry: (region, headline). Story 01 is the lead, drawn large at
# the top and not repeated in its region list.
LEAD = (
    "US PROPOSES NEW TARIFFS ON 14 PARTNERS",
    "CHINA UP TO 40%, INDIA 25%; CHINA, EU AND BRAZIL REJECT PLAN",
)

SECTIONS = [
    ("NORTH AMERICA", [
        "NASDAQ NEARS BEAR MARKET AS AI STOCK SELL-OFF DEEPENS",
        "JENSEN HUANG RETURNS AS NVIDIA CEO AMID US SCRUTINY",
        "FCC APPROVES SPACEX PLAN FOR ONE MILLION SATELLITES",
        "HUAWEI FOUND GUILTY OF STEALING US TRADE SECRETS",
        "MACY'S POSTPONES 100TH THANKSGIVING PARADE OVER STORMS",
    ]),
    ("MIDDLE EAST", [
        "HOUTHIS ATTACK SAUDI PORTS AND RAS TANURA REFINERY",
        "US TELLS CITIZENS TO LEAVE IRAN AS WAR FEARS GROW",
        "ISRAELI STRIKES IN GAZA KILL HAMAS SECURITY CHIEF",
        "JUDGES SUGGEST DROPPING MOST SERIOUS NETANYAHU CHARGE",
        "IRAQ COURT BACKS FEDERAL CONTROL OF KURDISTAN OIL",
        "ISIL SUICIDE ATTACK KILLS TWO IN NORTHEAST SYRIA",
    ]),
    ("EUROPE", [
        "EU LEADERS MEET OVER EUR 2 TRILLION BUDGET, UKRAINE LOAN",
        "UK ENERGY BILLS TO RISE 26% IN JANUARY, OFGEM SAYS",
        "UK NET MIGRATION FALLS TO 77,000, LOWEST SINCE 1997",
        "SPAIN VOTES SUNDAY WITH RIGHT FAVOURED AFTER 8 YEARS",
        "GREEK WORKERS STRIKE OVER LIVING COSTS; 15,000 MARCH",
        "POUNDLAND COLLAPSES INTO ADMINISTRATION; 11,000 JOBS AT RISK",
    ]),
    ("EAST ASIA", [
        "KIM JONG UN VOWS MORE NUCLEAR WEAPONS",
        "CHINA INVESTIGATES SHANGHAI PARTY CHIEF CHEN JINING",
        "HONG KONG MARKS YEAR SINCE FIRE KILLED 168",
        "BANK OF KOREA RAISES RATE TO 3.25%, HIGHEST IN 2 YEARS",
        "KIM DO-YEONG WINS SECOND KBO MVP AWARD",
    ]),
    ("SOUTH ASIA", [
        "FIRST PAKISTANI ASTRONAUT REACHES CHINA'S SPACE STATION",
        "BANGLADESH GARMENT WORKERS PROTEST MINIMUM WAGE RISE",
        "NEPAL BEGINS DECLARING MISSING FLOOD VICTIMS DEAD",
        "HASINA RETURN DISPUTE BETWEEN INDIA AND BANGLADESH",
    ]),
    ("SOUTHEAST ASIA", [
        "INDONESIA GOLD MINE FLOOD KILLS AT LEAST 13",
        "FIRE AT BANGKOK OIL REFINERY INJURES SEVEN",
    ]),
    ("AFRICA", [
        "DR CONGO EBOLA CASES PASS 12,000 IN WORST OUTBREAK",
        "COURT THROWS OUT REPORT BEHIND RAMAPHOSA IMPEACHMENT PUSH",
        "DRONE ATTACKS KILL AT LEAST 15 IN SUDAN'S BLUE NILE",
        "COURT GIVES AFRICA CUP TITLE BACK TO SENEGAL",
        "NIGERIA SEIZES $220 MILLION OF METHAMPHETAMINE",
    ]),
    ("OCEANIA & PACIFIC", [
        "AUSTRALIA AND SOLOMON ISLANDS SIGN SECURITY TREATY",
        "AUSTRALIA PROJECTED TO MISS 2035 EMISSIONS TARGET",
    ]),
    ("LATIN AMERICA", [
        "BRAZIL WITHDRAWS AMBASSADOR TO ARGENTINA",
        "COLOMBIAN POLICE FREE 76 SUPERMARKET HOSTAGES",
        "PUERTO RICO COURT CANCELS LUMA ENERGY CONTRACT",
    ]),
    ("SCIENCE & SPACE", [
        "NEW IMAGES SHOW CRATER FROM NASA ASTEROID IMPACT",
        "PHYSICISTS TRAP AND COOL A POSITRON NEAR ABSOLUTE ZERO",
        "ESA'S EUCLID TELESCOPE FINDS ITS FIRST COMET",
    ]),
]

FOOTER = "SOURCES: REUTERS, BBC, CNBC, AL JAZEERA, AFP, THE GUARDIAN, EURONEWS, FRANCE 24"


def story_total():
    return 1 + sum(len(heads) for _, heads in SECTIONS)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(buf):
    raw = bytearray()
    stride = PAGE_W * 3
    for y in range(PAGE_H):
        raw.append(0)  # filter: none
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", PAGE_W, PAGE_H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- page
def render():
    buf = bytearray(PAPER * (PAGE_W * PAGE_H))
    y = 20

    # Masthead.
    draw_text_centered(buf, y, "THE WORLD IN ONE DAY", 4, INK)
    y += 28 + 6
    dateline = "THURSDAY 26 NOVEMBER 2026 - %d STORIES, %d REGIONS" % (
        story_total(), len(SECTIONS))
    draw_text_centered(buf, y, dateline, 2, INK)
    y += 14 + 6
    fill_rect(buf, MARGIN, y, CONTENT_W, 4, INK)
    y += 4 + 8

    # Lead story.
    draw_text(buf, MARGIN, y, "LEAD STORY - UNITED STATES", 2, RED)
    y += 14 + 4
    draw_text_centered(buf, y, LEAD[0], 3, INK)
    y += 21 + 3
    draw_text_centered(buf, y, LEAD[1], 2, INK)
    y += 14 + 8
    fill_rect(buf, MARGIN, y, CONTENT_W, 2, INK)
    y += 2 + 8

    # Region sections.
    number = 2  # story 01 is the lead above
    header_h = 19
    line_pitch = 15  # 14px glyphs + 1px gap: dense front-page leading
    for region, heads in SECTIONS:
        fill_rect(buf, MARGIN, y, CONTENT_W, header_h, INK)
        label = "%s - %d STORIES" % (region, len(heads))
        draw_text(buf, MARGIN + 8, y + 3, label, 2, PAPER)
        y += header_h + 2
        for head in heads:
            line = "%02d. %s" % (number, head)
            assert text_width(line, 2) <= CONTENT_W, line
            draw_text(buf, MARGIN, y, line, 2, INK)
            number += 1
            y += line_pitch
        y += 2

    assert number - 1 == story_total(), (number, story_total())
    assert y <= PAGE_H - 12, "page overflow: y=%d" % y

    # Footer sources line.
    draw_text_centered(buf, PAGE_H - 12, FOOTER, 1, GREY)
    return buf


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print("wrote %s (%d bytes, sha256 %s)" % (
        path, len(png), hashlib.sha256(png).hexdigest()))
    print("stories: %d, regions: %d" % (story_total(), len(SECTIONS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
