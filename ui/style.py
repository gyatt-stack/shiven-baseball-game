"""1280 x 720 design space. Cache art, icons and fonts across all modes."""

from functools import lru_cache
from pathlib import Path

import pygame as p

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets"
INK = (6, 15, 29)
NAVY = (10, 26, 46)
PANEL = (16, 37, 60)
LINE = (47, 75, 96)
WHITE = (255, 249, 229)
MUTED = (166, 194, 205)
FIRE = (255, 101, 47)
AQUA = (59, 231, 207)
GOLD = (255, 203, 87)
RED = (255, 111, 103)
UP = (p.K_UP, p.K_w)
DOWN = (p.K_DOWN, p.K_s)
LEFT = (p.K_LEFT, p.K_a)
RIGHT = (p.K_RIGHT, p.K_d)
OK = (p.K_RETURN, p.K_SPACE, p.K_KP_ENTER)
BACK = (p.K_ESCAPE, p.K_BACKSPACE)


@lru_cache(150)
def font(size, style="bold"):
    name = {"bold": "Barlow-Bold", "display": "Barlow-BlackItalic", "body": "DM-Sans"}[style]
    return p.font.Font(ART / "fonts" / (name + ".ttf"), size)


def text(s, word, x, y, size=24, color=WHITE, style="bold", align="left", width=None):
    word = str(word)
    f = font(size, style)
    if width and f.size(word)[0] > width:
        f = font(max(10, int(size * width / f.size(word)[0])), style)
    t = f.render(word, True, color)
    r = t.get_rect(centery=round(y))
    setattr(r, align, round(x))
    s.blit(t, r)
    return r


def mid(s, word, x, y, size=24, color=WHITE, style="bold", width=None):
    return text(s, word, x, y, size, color, style, "centerx", width)


def right(s, word, x, y, size=24, color=WHITE, style="bold", width=None):
    return text(s, word, x, y, size, color, style, "right", width)


@lru_cache(90)
def _icon(name, size, color):
    ico = p.image.load_sized_svg(
        ART / "icons" / (name + ".svg"), (size * 2, size * 2)
    ).convert_alpha()
    ico.fill((*color, 255), special_flags=p.BLEND_RGBA_MULT)
    ico.fill((*color, 0), special_flags=p.BLEND_RGB_MAX)
    return p.transform.smoothscale(ico, (size, size))


def icon(s, name, x, y, color=WHITE, size=26):
    ico = _icon(name, size, tuple(color))
    s.blit(ico, ico.get_rect(center=(x, y)))


@lru_cache(10)
def art(name):
    return p.transform.smoothscale(
        p.image.load(ART / "art" / (name + ".webp")).convert(), (1280, 720)
    )


@lru_cache(20)
def shade(w=1280, h=720, alpha=145):
    v = p.Surface((w, h), p.SRCALPHA)
    v.fill((*INK, alpha))
    return v


def panel(s, r, fill=PANEL, edge=None, radius=6):
    r = p.Rect(r)
    p.draw.rect(s, fill, r, border_radius=radius)
    if edge:
        p.draw.rect(s, edge, r, 1, border_radius=radius)
    return r


def slant(s, rect, color=FIRE, k=12):
    x, y, w, h = rect
    p.draw.polygon(s, color, [(x + k, y), (x + w, y), (x + w - k, y + h), (x, y + h)])


def button(s, box, label, active=False, symbol=None, end="", size=26):
    r = p.Rect(box)
    if active:
        slant(s, r, FIRE)
    else:
        slant(s, r, PANEL)
    fg = INK if active else WHITE
    if symbol:
        icon(s, symbol, r.x + 34, r.centery, INK if active else AQUA, 26)
    left = r.x + (58 if symbol else 24)
    reserve = 26
    if end:
        end_rect = right(
            s, end, r.right - 23, r.centery, 21, INK if active else AQUA, width=int(r.w * 0.5)
        )
        reserve += end_rect.width + 12
    text(s, label, left, r.centery - 1, size, fg, "display", width=r.right - left - reserve)
    return r


def head(s, title, extra="", bg="harbor"):
    s.blit(art(bg), (0, 0))
    s.blit(shade(1280, 720, 211), (0, 0))
    slant(s, (43, 38, 11, 47), FIRE, 9)
    text(s, title, 68, 57, 56, WHITE, "display", width=785)
    if extra:
        right(s, extra, 1228, 62, 23, AQUA, width=345)
    p.draw.line(s, LINE, (50, 107), (1230, 107), 2)


def foot(s, items):
    p.draw.rect(s, INK, (0, 662, 1280, 58))
    x = 42
    for key, label in items:
        w = font(18).size(key)[0] + 18
        panel(s, (x, 677, w, 28), PANEL, LINE, 4)
        mid(s, key, x + w / 2, 690, 18, AQUA)
        x = text(s, label, x + w + 8, 690, 17, WHITE, "body").right + 26


def meter(s, x, y, w, val, limit=100, color=AQUA, h=7):
    panel(s, (x, y, w, h), LINE)
    if val > 0:
        panel(s, (x, y, int(min(1, val / limit) * w), h), color)


def emblem(s, team, x, y, r=52):
    p.draw.circle(s, INK, (x, y), r)
    p.draw.circle(s, team["secondary"], (x, y), r - 2)
    p.draw.circle(s, team["primary"], (x, y), r - 6)
    mid(s, team["abbr"], x, y - 1, int(r * 0.84), WHITE, "display", r * 1.62)


def board_rect(count, index):
    return p.Rect(392, (720 - 140 - count * 56) // 2 + 110 + index * 56, 496, 46)


def board(s, label, subtitle, options, selected):
    s.blit(shade(1280, 720, 178), (0, 0))
    h = 140 + len(options) * 56
    y = (720 - h) // 2
    panel(s, (352, y, 576, h), NAVY, LINE)
    mid(s, label, 640, y + 42, 46, WHITE, "display", 510)
    mid(s, subtitle, 640, y + 82, 18, MUTED, "body", 520)
    for i, option in enumerate(options):
        button(s, board_rect(len(options), i), option, i == selected)


def nav(key, index, n):
    return (index + int(key in DOWN) - int(key in UP)) % n
