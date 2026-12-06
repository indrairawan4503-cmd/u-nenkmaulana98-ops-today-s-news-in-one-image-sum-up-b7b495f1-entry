#!/usr/bin/env python3
"""Variant C - news-image 6 Dec 2026: banner-lead broadsheet.

Sums up the world news of Sunday 6 December 2026 as one dense
newspaper front page: masthead, a wide banner lead on the Pakistan
mine attack with a drawn desert-night scene, a two-column story
grid, a "WORLD IN BRIEF" sidebar, and a "DAY IN NUMBERS" strip.
34 stories across 8 regions, every one sourced and dated
6 December 2026.

Pure Python 3.13 standard library. Own minimal PNG encoder
(zlib + struct) and own 5x7 bitmap font. Fully deterministic:
no timestamps, no randomness, no network, no dict-order dependence.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (253, 251, 243)
INK = (22, 22, 22)
RED = (172, 32, 32)
NAVY = (23, 47, 96)
NIGHT = (13, 22, 52)
GREY = (96, 92, 84)
RULE = (158, 152, 138)
LIGHT_RULE = (205, 200, 186)
GOLD = (212, 160, 28)
GOLD_DARK = (176, 128, 16)
SAND = (196, 158, 96)
SAND_DARK = (150, 116, 66)
EARTH = (94, 70, 44)
WHITE = (255, 255, 255)
STEEL = (180, 186, 196)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one row per string, "#" = ink. All drawn text is
# uppercased first (newspaper caps style).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ";": (".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(s, scale, max_w):
    """Greedy word wrap of uppercased text; returns list of lines."""
    max_chars = max(1, max_w // (6 * scale))
    lines, cur = [], ""
    for word in s.upper().split():
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c, t=1):
        self.rect(x0, y, x1 - x0, t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.rect(x, y0, t, y1 - y0, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ox in range(t):
                for oy in range(t):
                    self.set(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def circle(self, cx, cy, r, c):
        for deg in range(720):
            a = deg * math.pi / 360.0
            self.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), c)

    def tri(self, p1, p2, p3, c):
        xs = (p1[0], p2[0], p3[0])
        ys = (p1[1], p2[1], p3[1])
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        d = ((p2[1] - p3[1]) * (p1[0] - p3[0])
             + (p3[0] - p2[0]) * (p1[1] - p3[1]))
        if d == 0:
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                a = ((p2[1] - p3[1]) * (x - p3[0])
                     + (p3[0] - p2[0]) * (y - p3[1])) / d
                b = ((p3[1] - p1[1]) * (x - p3[0])
                     + (p1[0] - p3[0]) * (y - p3[1])) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.set(x, y, c)

    def text(self, x, y, s, scale, color, bold=False):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for cc, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + cc * scale, y + r * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + cc * scale + 1, y + r * scale,
                                      scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, color, bold=False):
        w = text_width(s.upper(), scale)
        return self.text(cx - w // 2, y, s, scale, color, bold)


# ---------------------------------------------------------------- stories
# (region tag, headline, one-line summary, source). All first reported
# Sunday 6 December 2026; events that happened on Saturday are worded
# as "on Saturday, reported Sunday" in the lead text.
LEAD_HEADLINE = "EIGHT HOSTAGES KILLED IN ATTACK ON PAKISTAN MINE"
LEAD_SUMMARY = (
    "Eight hostages killed in a militant attack on the Reko Diq "
    "copper-gold mine in Balochistan on Saturday, reported Sunday. "
    "Pakistan says all seven gunmen and one soldier were killed."
)
LEAD_SOURCE = "PAKISTAN ARMY / REUTERS - 6 DEC 2026"
LEAD_STAT = "8 HOSTAGES KILLED - 7 GUNMEN KILLED - 1 SOLDIER KILLED"

# Two-column grid: 20 blocks (2 cols x 10 rows).
GRID = [
    ("N. AMERICA", "WALTZ NAMED PRESS SECRETARY",
     "Trump names UN envoy Waltz to the job from 1 Jan.", "WHITE HOUSE"),
    ("N. AMERICA", "F-16 DOWN OVER HORMUZ",
     "Jet goes down; pilot rescued by a drone boat.", "US AIR FORCE"),
    ("N. AMERICA", "BOLTON JAILED SIX MONTHS",
     "Ex-Trump adviser sentenced over classified files.", "FEDERAL COURT"),
    ("N. AMERICA", "US LOSES 6,000 JOBS",
     "Economy sheds jobs in November, defying forecasts.", "US JOBS REPORT"),
    ("N. AMERICA", "BITCOIN BELOW $42,000",
     "First time under $42,000 in nearly three years.", "MARKET DATA"),
    ("MIDDLE EAST", "HAMAS CHIEF KILLED IN GAZA",
     "Israel says it killed military chief Nafez Sabih.", "IDF"),
    ("MIDDLE EAST", "HOUTHIS THREATEN RIYADH",
     "Saudi-led coalition responds to the new threats.", "GULF REPORT"),
    ("EUROPE", "600,000 RUSSIAN TROOPS KILLED",
     "MI6 chief gives the Ukraine war toll in a speech.", "MI6"),
    ("EUROPE", "RUSSIAN STRIKES KILL 12",
     "Kaniv dam targeted in strikes across Ukraine.", "UKRAINE REPORT"),
    ("EUROPE", "FIVE KILLED AT NUCLEAR CENTRE",
     "Incident at the secretive Sarov research centre.", "RUSSIAN REPORT"),
    ("EAST ASIA", "TUNNEL FIRE KILLS 26 IN CHINA",
     "Lorry tyre fire traps a bus in Fujian tunnel.", "CCTV"),
    ("EAST ASIA", "CHINA TESTED MISSILE DEFENCE",
     "Reuters reports a satellite interception test.", "REUTERS"),
    ("SOUTH ASIA", "NEPAL: 3,915 FLOOD MISSING DEAD",
     "August flood missing declared dead by Nepal.", "NEPAL GOVT"),
    ("SOUTH ASIA", "MEHNDI JOINS UNESCO LIST",
     "Indian henna art wins world heritage status.", "UNESCO"),
    ("AFRICA", "GAMBIA VOTES WITH MARBLES",
     "Barrow ahead in early counts, seeking third term.", "ELECTION REPORT"),
    ("WORLD", "PAPUA DEATH TOLL RISES TO 62",
     "Indonesia toll climbs after the Papua disaster.", "INDONESIA REPORT"),
    ("WORLD", "GAIA MAPS 2 BILLION STARS",
     "ESA releases its landmark star catalogue.", "ESA"),
    ("WORLD", "AUSTRALIA BANS UNDER-16S ONLINE",
     "Social media ban hits 1.5 million accounts.", "AUSTRALIA REPORT"),
    ("SPORT", "MAN UTD BEAT COVENTRY 3-1",
     "Kick-off delayed 95 minutes by fan protests.", "PREMIER LEAGUE"),
    ("SPORT", "CHELSEA THRASH LIVERPOOL 3-0",
     "Blues run riot at Stamford Bridge on Sunday.", "PREMIER LEAGUE"),
]

# Right-edge sidebar: 12 short brief items.
BRIEF = [
    ("N. AMERICA", "HOUSE DEMOCRATS WIN 258 SEATS",
     "Largest majority since 1992.", "US ELECTION"),
    ("N. AMERICA", "SCHUMER RE-ELECTED LEADER",
     "Senate Democrats back him 38-12.", "SENATE REPORT"),
    ("N. AMERICA", "MANGIONE SEEKS 25-YEAR MAX",
     "Lawyers ask for a 25-year maximum term.", "COURT REPORT"),
    ("N. AMERICA", "$1.5 TRILLION DEFENCE BUDGET",
     "Trump pushes for approval of the huge budget.", "WHITE HOUSE"),
    ("N. AMERICA", "NVIDIA DELAYS QUARTERLY FILING",
     "Discloses weaknesses in financial controls.", "COMPANY FILING"),
    ("MIDDLE EAST", "POPE CONDEMNS WEST BANK ATTACKS",
     "Calls attacks on churches 'racist'.", "VATICAN"),
    ("MIDDLE EAST", "FLOODS SWAMP GAZA TENT CAMPS",
     "Winter rain hits displaced families' camps.", "FIELD REPORT"),
    ("EAST ASIA", "ABBY CHOI MURDER CONVICTIONS",
     "Hong Kong court convicts ex-husband, in-laws.", "HONG KONG COURT"),
    ("AFRICA", "MIGRANT BOAT CAPSIZES",
     "Boat goes down off the Mauritania coast.", "COAST REPORT"),
    ("AFRICA", "SENEGAL MOURNS BARGNY DEAD",
     "President visits families after the tragedy.", "SENEGAL REPORT"),
    ("WORLD", "LAGARDE TO CHAIR WORLD FORUM",
     "Elected chair of the World Economic Forum.", "WEF"),
    ("SPORT", "HADJAR TAKES MAIDEN F1 POLE",
     "Abu Dhabi finale pole ahead of Verstappen.", "F1"),
]

# Day in numbers: only figures reported in the stories above.
NUMBERS = [
    ("26", "KILLED IN CHINA TUNNEL FIRE"),
    ("8", "HOSTAGES KILLED IN PAKISTAN"),
    ("600,000+", "RUSSIAN TROOPS KILLED, PER MI6"),
    ("6,000", "US JOBS LOST IN NOVEMBER"),
    ("258", "HOUSE SEATS FOR DEMOCRATS"),
    ("$42,000", "BITCOIN BELOW, FIRST IN 3 YEARS"),
]


# ---------------------------------------------------------------- drawing
def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, NAVY)
    cv.hline(cx - r, cx + r, cy - r // 2, NAVY)
    cv.hline(cx - r, cx + r, cy + r // 2, NAVY)
    cv.vline(cx, cy - r, cy + r, NAVY)
    # meridian: a vertical ellipse drawn as an arc of points
    rx = r // 2
    for deg in range(720):
        a = deg * math.pi / 360.0
        cv.set(int(cx + rx * math.cos(a)), int(cy + r * math.sin(a)), NAVY)


def draw_mine_scene(cv, x, y, w, h):
    """Desert-night scene at the Reko Diq mine: starry sky, crescent
    moon, dunes, a mine headframe tower, lit buildings and a truck."""
    cv.rect(x, y, w, h, NIGHT)
    # stars
    stars = [(18, 14), (52, 30), (88, 10), (130, 26), (168, 12),
             (205, 34), (245, 16), (282, 28), (30, 52), (150, 48),
             (225, 52), (265, 62), (70, 62), (105, 44)]
    for sx, sy in stars:
        cv.disc(x + sx, y + sy, 2, WHITE)
    cv.disc(x + 52, y + 30, 1, GOLD)
    cv.disc(x + 205, y + 34, 1, GOLD)
    # crescent moon
    cv.disc(x + w - 48, y + 30, 16, GOLD)
    cv.disc(x + w - 40, y + 24, 14, NIGHT)
    # far dunes
    cv.tri((x, y + h - 58), (x + 150, y + h - 58), (x + 75, y + h - 96),
           SAND_DARK)
    cv.tri((x + 130, y + h - 58), (x + w, y + h - 58), (x + w - 70, y + h - 88),
           SAND_DARK)
    # ground
    cv.rect(x, y + h - 58, w, 58, EARTH)
    cv.rect(x, y + h - 58, w, 3, SAND)
    # mine headframe tower (left of centre)
    tx, ty = x + 96, y + h - 58
    cv.line(tx - 26, ty, tx - 8, ty - 92, STEEL, 4)
    cv.line(tx + 26, ty, tx + 8, ty - 92, STEEL, 4)
    cv.line(tx - 26, ty, tx + 26, ty, STEEL, 3)
    cv.line(tx - 20, ty - 30, tx + 20, ty - 30, STEEL, 2)
    cv.line(tx - 16, ty - 60, tx + 16, ty - 60, STEEL, 2)
    cv.line(tx - 20, ty - 30, tx + 16, ty - 60, STEEL, 2)
    cv.line(tx + 20, ty - 30, tx - 16, ty - 60, STEEL, 2)
    cv.rect(tx - 14, ty - 100, 28, 10, STEEL)
    cv.disc(tx, ty - 104, 8, GOLD)
    cv.disc(tx, ty - 104, 4, NIGHT)
    # cable from wheel down to the shaft
    cv.line(tx, ty - 96, tx, ty, GOLD, 1)
    # shaft house with lit windows
    cv.rect(x + 150, ty - 34, 62, 34, INK)
    cv.rect(x + 150, ty - 34, 62, 3, STEEL)
    for wx in (158, 172, 186):
        cv.rect(x + wx, ty - 26, 8, 10, GOLD)
    cv.rect(x + 196, ty - 14, 12, 14, GOLD_DARK)
    # second small building
    cv.rect(x + 226, ty - 22, 44, 22, INK)
    cv.rect(x + 234, ty - 16, 8, 8, GOLD)
    cv.rect(x + 250, ty - 16, 8, 8, GOLD)
    # truck with headlights (right side)
    cv.rect(x + 236, ty - 18, 66, 12, STEEL)
    cv.rect(x + 236, ty - 26, 26, 8, STEEL)
    cv.disc(x + 250, ty - 4, 5, INK)
    cv.disc(x + 288, ty - 4, 5, INK)
    cv.disc(x + 304, ty - 14, 3, GOLD)
    cv.disc(x + 304, ty - 14, 6, GOLD_DARK)
    # fence posts along the ground
    for fx in range(x + 8, x + w - 8, 26):
        cv.vline(fx, ty - 12, ty, STEEL, 1)


def draw_masthead(cv):
    cv.text_centred(512, 8, "ONE DAY - ONE PAGE - THE WORLD IN BRIEF", 1, GREY)
    draw_globe(cv, 106, 52, 30)
    cv.text_centred(512, 26, "THE WORLD TODAY", 6, INK)
    cv.hline(18, 1006, 84, INK, 3)
    cv.hline(18, 1006, 90, INK, 1)
    # date bar
    cv.rect(18, 96, 988, 44, NAVY)
    cv.text(30, 113, "WORLD NEWS", 1, WHITE, bold=True)
    cv.text_centred(512, 109, "SUNDAY 6 DECEMBER 2026", 3, WHITE, bold=True)
    right = "34 STORIES - 8 REGIONS"
    cv.text(1006 - text_width(right, 1) - 12, 113, right, 1, WHITE, bold=True)


def draw_lead(cv):
    y0 = 150
    cv.text(18, y0, "LEAD STORY - SOUTH ASIA - PAKISTAN", 1, RED, bold=True)
    hy = y0 + 14
    for ln in wrap(LEAD_HEADLINE, 3, 648):
        cv.text(18, hy, ln, 3, INK, bold=True)
        hy += 24
    # scene panel on the right
    sx, sy, sw, sh = 690, y0, 316, 180
    draw_mine_scene(cv, sx, sy, sw, sh)
    cv.rect(sx, sy, sw, 1, RULE)
    cv.rect(sx, sy + sh - 1, sw, 1, RULE)
    cv.rect(sx, sy, 1, sh, RULE)
    cv.rect(sx + sw - 1, sy, 1, sh, RULE)
    cv.text_centred(sx + sw // 2, sy + sh + 8,
                    "REKO DIQ MINE, BALOCHISTAN, AT NIGHT", 1, GREY)
    # summary under the headline
    syy = hy + 6
    for ln in wrap(LEAD_SUMMARY, 2, 648):
        cv.text(18, syy, ln, 2, INK)
        syy += 17
    cv.text(18, syy + 6, LEAD_SOURCE, 1, RED, bold=True)
    cv.text(18, syy + 20, LEAD_STAT, 1, INK, bold=True)
    # second lead strip in the banner's left column: the Fort Hood
    # execution, the day's other major story (Saturday event, Sunday report)
    ay = 330
    cv.text(18, ay, "ALSO TODAY - UNITED STATES", 1, RED, bold=True)
    cv.text(18, ay + 13, "FORT HOOD ATTACKER EXECUTED BY FIRING SQUAD",
            2, INK, bold=True)
    cv.text(18, ay + 30,
            "FORMER MAJ. NIDAL HASAN EXECUTED ON SATURDAY, REPORTED SUNDAY.",
            1, INK)
    cv.text(18, ay + 39,
            "FIRST US MILITARY EXECUTION SINCE 1961; FIRST BY FIRING SQUAD SINCE 1945.",
            1, INK)
    cv.text(18, ay + 48, "US ARMY / CNN - 6 DEC 2026", 1, RED, bold=True)
    cv.hline(18, 1006, 390, INK, 2)
    cv.hline(18, 1006, 395, INK, 1)


def draw_block(cv, x, y, w, tag, headline, summary, source):
    cv.text(x, y, tag, 1, RED, bold=True)
    hy = y + 11
    for ln in wrap(headline, 1, w)[:2]:
        cv.text(x, hy, ln, 1, INK, bold=True)
        hy += 9
    sy = y + 30
    for ln in wrap(summary, 1, w)[:1]:
        cv.text(x, sy, ln, 1, GREY)
    cv.text(x, y + 39, source + " - 6 DEC 2026", 1, GREY)


def draw_grid(cv):
    y0 = 404
    row_h = 48
    cols = (18, 372)
    colw = 330
    for idx, (tag, headline, summary, source) in enumerate(GRID):
        col = idx % 2
        row = idx // 2
        x = cols[col]
        y = y0 + row * row_h
        draw_block(cv, x, y, colw, tag, headline, summary, source)
        if row < 9:
            cv.hline(x, x + colw, y + row_h - 5, LIGHT_RULE)
    cv.vline(360, y0, y0 + 10 * row_h - 6, LIGHT_RULE)
    cv.vline(708, y0, y0 + 10 * row_h - 6, LIGHT_RULE)


def draw_sidebar(cv):
    x = 716
    w = 290
    y0 = 404
    # header band
    cv.rect(x, y0, w, 22, NAVY)
    cv.text_centred(x + w // 2, y0 + 7, "WORLD IN BRIEF", 1, WHITE, bold=True)
    iy = y0 + 30
    item_h = 37
    for idx, (tag, headline, summary, source) in enumerate(BRIEF):
        y = iy + idx * item_h
        cv.text(x, y, tag, 1, RED, bold=True)
        hy = y + 9
        for ln in wrap(headline, 1, w)[:1]:
            cv.text(x, hy, ln, 1, INK, bold=True)
            hy += 9
        cv.text(x, y + 19, summary, 1, GREY)
        cv.text(x, y + 28, source + " - 6 DEC 2026", 1, GREY)
        if idx < len(BRIEF) - 1:
            cv.hline(x, x + w, y + item_h - 4, LIGHT_RULE)


def draw_numbers(cv):
    cv.text(18, 884, "DAY IN NUMBERS", 1, RED, bold=True)
    cv.rect(18, 892, 988, 58, NAVY)
    colw = 988 // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 18 + i * colw + 8
        cv.text(x, 902, num, 2, GOLD, bold=True)
        ly = 922
        for ln in wrap(label, 1, colw - 16):
            cv.text(x, ly, ln, 1, WHITE)
            ly += 9


def draw_footer(cv):
    cv.hline(18, 1006, 958, INK, 2)
    cv.text_centred(512, 968,
                    "EVERY STORY ABOVE WAS FIRST REPORTED ON SUNDAY 6 DECEMBER 2026.",
                    1, INK, bold=True)
    cv.text_centred(512, 984, "THE WORLD TODAY - SUNDAY 6 DECEMBER 2026",
                    1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_grid(cv)
    draw_sidebar(cv)
    draw_numbers(cv)
    draw_footer(cv)
    return cv


# ---------------------------------------------------------------- png
def write_png(path, w, h, rgb):
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3]
                   for y in range(h))
    comp = zlib.compress(raw, 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    cv = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, W, H, bytes(cv.px))
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(path, "rb") as f:
            data = f.read()
        with open(os.path.join(here, "entry.png"), "wb") as f:
            f.write(data)
    except Exception:
        pass


if __name__ == "__main__":
    main()
