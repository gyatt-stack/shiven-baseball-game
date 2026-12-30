"""Shared camera work for live games, player lock, and solo drills."""

import math
import random
from functools import lru_cache

import pygame as p

from engine.rules import HITS, clamp
from ui.style import (
    AQUA,
    ART,
    FIRE,
    GOLD,
    INK,
    LINE,
    NAVY,
    WHITE,
    art,
    font,
    mid,
    panel,
    right,
    shade,
    slant,
    text,
)

V = p.Vector2
BASES = [V(640, 632), V(891, 436), V(640, 307), V(388, 436), V(640, 632)]
SPOTS = {
    "P": (640, 442),
    "C": (640, 659),
    "1B": (892, 394),
    "2B": (761, 317),
    "SS": (526, 317),
    "3B": (385, 394),
    "LF": (339, 242),
    "CF": (640, 183),
    "RF": (946, 242),
}
C = (640, 446)


@lru_cache(3)
def sheet(name):
    return p.image.load(ART / "art" / (name + ".webp")).convert_alpha()


@lru_cache(24)
def player(name, frame, height):
    # The three painted poses have unequal transparent margins.
    left, end = (
        ((0, 495), (506, 979), (989, 1536))
        if name == "swing"
        else ((0, 510), (515, 978), (986, 1536))
    )[frame]
    src = sheet(name).subsurface(left, 0, end - left, 1024)
    return p.transform.smoothscale(src, (round((end - left) * height / 1024), height))


def clay(s, x, y, rx, ry, rng):
    p.draw.ellipse(s, (123, 63, 42), (x - rx, y - ry + 4, 2 * rx, 2 * ry))
    p.draw.ellipse(s, (181, 98, 54), (x - rx, y - ry, 2 * rx, 2 * ry))
    p.draw.ellipse(s, (196, 114, 67), (x - rx * 0.96, y - ry * 0.9, 1.92 * rx, 1.8 * ry))
    for _ in range(int(rx * 10)):
        dx, dy = rng.uniform(-1, 1), rng.uniform(-1, 1)
        if dx * dx + dy * dy < 0.95:
            a = int(x + rx * dx)
            b = int(y + ry * dy)
            if 0 <= b < 720:
                p.draw.line(
                    s,
                    rng.choice(((208, 129, 84), (171, 96, 60), (193, 108, 57))),
                    (a, b),
                    (a + rng.randint(1, 5), b),
                )


@lru_cache(1)
def stadium():
    s = p.Surface((1280, 720)).convert()
    s.blit(p.transform.smoothscale(art("harbor"), (1280, 588)), (0, -110))
    s.blit(
        p.transform.smoothscale(art("harbor").subsurface((0, 458, 1280, 262)), (1280, 458)),
        (0, 262),
    )
    rng = random.Random(8)
    p.draw.ellipse(s, (167, 84, 46), (-48, 310, 1376, 69))
    p.draw.ellipse(s, (186, 102, 53), (-48, 312, 1376, 62))
    clay(s, 640, 358, 132, 22, rng)
    p.draw.rect(s, WHITE, (619, 347, 42, 4))
    clay(s, 640, 733, 569, 232, rng)
    for sign in (-1, 1):
        p.draw.line(s, WHITE, (640, 607), (640 + sign * 640, 369), 4)
        p.draw.lines(
            s,
            (239, 207, 162),
            True,
            [(640 + sign * x, y) for x, y in [(93, 543), (290, 543), (412, 701), (120, 701)]],
            5,
        )
    p.draw.polygon(s, (117, 65, 46), [(560, 568), (720, 568), (720, 606), (640, 645), (560, 606)])
    p.draw.polygon(s, WHITE, [(560, 564), (720, 564), (720, 602), (640, 640), (560, 602)])
    return s


@lru_cache(200)
def uniform(frame, height, color, flip):
    cell = sheet("defense").subsurface((frame % 3 * 512, frame // 3 * 512, 512, 512))
    sprite = p.transform.smoothscale(cell, (height, height))
    # Recolor the saturated blue fabric only, preserving highlights and skin.
    if frame < 4:
        for y in range(height):
            for x in range(height):
                r, g, b, a = sprite.get_at((x, y))
                saturation = max(0, b - max(r, g))
                if a and saturation > 8:
                    sprite.set_at(
                        (x, y), (*[min(255, int(r + saturation * v / 200)) for v in color], a)
                    )
    return p.transform.flip(sprite, flip, False) if flip else sprite


def figure(s, frame, x, y, height, club=None, flip=False):
    color = tuple(club["secondary"]) if club else FIRE
    if club and max(color) < 130:
        color = tuple(club["primary"])
    size = round(height)
    sprite = uniform(frame, size, color, flip)
    rect = sprite.get_rect(midbottom=(round(x), round(y)))
    p.draw.ellipse(
        s,
        (40, 58, 34),
        (rect.centerx - size * 0.31, rect.bottom - size * 0.095, size * 0.62, size * 0.095),
    )
    s.blit(sprite, rect)


@lru_cache(1)
def strike_grid():
    overlay = p.Surface((144, 184), p.SRCALPHA)
    overlay.fill((3, 13, 34, 62))
    for i in (1, 2):
        p.draw.line(overlay, (*WHITE, 104), (48 * i, 0), (48 * i, 184))
        p.draw.line(overlay, (*WHITE, 104), (0, 61 * i), (144, 61 * i))
    return overlay


def bat_cursor(s, aim):
    x, y = V(C) + aim
    for col, thickness in ((INK, 6), (GOLD, 3)):
        for start in (-0.96, math.pi - 0.96):
            p.draw.arc(s, col, (x - 48, y - 29, 96, 58), start, start + 1.92, thickness)
    for ox in (0, -11, 11):
        p.draw.circle(s, GOLD, (x + ox, y), 4 if not ox else 2)


def ball(s, pos, r=10):
    center = (round(pos[0]), round(pos[1]))
    p.draw.circle(s, INK, center, r + 2)
    p.draw.circle(s, (229, 227, 206), center, r)
    p.draw.circle(s, (255, 255, 246), (center[0] - 1, center[1] - 1), r - 1)
    if r >= 9:
        for angle in (0.76, 3.9):
            p.draw.arc(
                s,
                (195, 47, 32),
                p.Rect(center[0] - r * 0.82, center[1] - r * 0.82, 1.64 * r, 1.64 * r),
                angle,
                angle + 1.35,
                2,
            )


@lru_cache(72)
def uniform_batter(frame, left, number, primary, trim):
    sprite = player("swing", frame, 514).copy()
    # The printed patch lives in a different part of each swing pose.
    if frame:
        center, size, angle = (
            ((101, 229), (38, 34), -4) if frame == 1 else ((151, 200), (52, 55), 14)
        )
        patch = p.Surface(size, p.SRCALPHA)
        p.draw.rect(patch, primary, patch.get_rect(), border_radius=5)
        p.draw.rect(patch, trim, patch.get_rect(), 2, 5)
        digits = font(size[1] - 4).render(str(number), True, WHITE if sum(primary) < 510 else INK)
        if left:
            digits = p.transform.flip(digits, True, False)
        patch.blit(digits, digits.get_rect(center=patch.get_rect().center))
        patch = p.transform.rotate(patch, angle)
        sprite.blit(patch, patch.get_rect(center=center))
    return p.transform.flip(sprite, left, False)


def plate(
    s,
    cursor,
    target=None,
    pct=-1,
    wind=0,
    swing=0,
    guide=True,
    pitching=False,
    show_zone=True,
    club=None,
    left=False,
    batting_club=None,
    number=18,
):
    s.blit(stadium(), (0, 0))
    for x, y, sc in (
        (469, 318, 0.72),
        (829, 318, 0.72),
        (180, 348, 0.93),
        (1140, 348, 0.93),
        (355, 291, 0.5),
        (980, 291, 0.5),
    ):
        figure(s, 0, x, y, 56 * sc, club)
    mound = player("pitch", 2 if pct >= 0 or wind > 0.77 else int(wind > 0.11), 127)
    s.blit(mound, mound.get_rect(midbottom=(640, 358)))
    batting_club = batting_club or {"primary": NAVY, "secondary": FIRE}
    hitter = uniform_batter(
        2 if swing > 0.5 else int(swing > 0 or pct > 0.38),
        left,
        number,
        tuple(batting_club["primary"]),
        tuple(batting_club["secondary"]),
    )
    center = 919 if left else 361
    p.draw.ellipse(s, (114, 70, 47), (center - 145, 621, 277, 28))
    s.blit(hitter, hitter.get_rect(midbottom=(center, 659)))
    if show_zone:
        zone = p.Rect(568, 354, 144, 184)
        overlay = strike_grid()
        s.blit(overlay, zone)
        p.draw.rect(s, WHITE, zone, 2, 3)
    x, y = V(C) + cursor
    if pct < 0 or not pitching:
        if pitching:
            p.draw.circle(s, INK, (x, y), 19, 5)
            p.draw.circle(s, AQUA, (x, y), 19, 3)
            for d in (-1, 1):
                p.draw.line(s, WHITE, (x + d * 11, y), (x + d * 26, y), 2)
                p.draw.line(s, WHITE, (x, y + d * 11), (x, y + d * 26), 2)
        else:
            bat_cursor(s, cursor)
    if target and pct >= 0:
        t = clamp(pct, 0, 1)
        if guide:
            p.draw.circle(s, GOLD, (640 + target.x, 446 + target.y), 15, 2)
        for step in (3, 2, 1):
            before = target.position(max(0, t - step * 0.034))
            p.draw.circle(s, GOLD, before, int((4 + 8 * t) * (1 - 0.18 * step)))
        ball(s, target.position(t), int(5 + t * t * 14))


def bases(s, x, y, occupied):
    for i, (dx, dy) in enumerate(((21, 0), (0, -19), (-21, 0))):
        cx, cy = x + dx, y + dy
        pts = [(cx - 10, cy), (cx, cy - 9), (cx + 10, cy), (cx, cy + 9)]
        p.draw.polygon(s, GOLD if occupied[i] is not None else LINE, pts)
        p.draw.polygon(s, WHITE, pts, 1)


def score(s, teams, runs, inning, side, count, outs, runners):
    panel(s, (26, 23, 326, 86), INK)
    for i in (0, 1):
        t = teams[i]
        y = 45 + i * 40
        p.draw.rect(s, t["secondary"], (31, y - 16, 6, 33))
        text(s, t["abbr"], 49, y, 27, WHITE, "display")
        right(s, runs[i], 147, y, 30, WHITE)
        if side == i:
            p.draw.polygon(s, FIRE, [(110, y - 5), (117, y), (110, y + 5)])
    p.draw.line(s, LINE, (161, 31), (161, 100))
    mid(s, ("TOP " if side == 0 else "BOT ") + str(inning), 205, 45, 20, AQUA)
    mid(s, f"{count[0]} - {count[1]}", 205, 82, 29)
    bases(s, 295, 63, runners)
    for i in range(3):
        p.draw.circle(s, FIRE if i < outs else LINE, (279 + i * 16, 90), 5)


def landing(kind, side=0.0):
    h = {
        "HOME RUN": 58,
        "TRIPLE": 139,
        "DOUBLE": 190,
        "SINGLE": 266,
        "GROUND OUT": 386,
        "LINE OUT": 327,
        "FLY OUT": 212,
        "SAC FLY": 165,
    }.get(kind, 355)
    return V(640 + side * (660 - h * 0.68), h + abs(side) * 76)


def overhead(
    s,
    start,
    end,
    t,
    kind,
    existing=(None, None, None),
    actors=None,
    controlled=None,
    loft=None,
    moves=None,
    club=None,
):
    """Project the ground path and a separate, ballistic height for the fly ball."""
    s.blit(art("diamond"), (0, 0))
    t = clamp(t, 0, 1)
    if actors is None:
        actors = {k: V(pos) for k, pos in SPOTS.items()}
        nearest = sorted(actors, key=lambda k: actors[k].distance_to(end))
        for i, k in enumerate(nearest[:2]):
            f = actors[k]
            dist = f.distance_to(end)
            actors[k] = (
                f.lerp(end, min(1, t * (1.36 if i == 0 else 0.67)))
                if kind not in HITS
                else f.lerp(end, min(0.90, t * 133 / (1 + dist)))
            )
    figure(s, 4, 675, 662, 62)
    for k, pos in sorted(actors.items(), key=lambda a: a[1][1]):
        if k == controlled:
            p.draw.ellipse(s, AQUA, (pos.x - 27, pos.y - 10, 54, 19), 4)
        offset = pos.distance_to(SPOTS[k])
        frame = (
            3
            if k == "C"
            else 2
            if pos.distance_to(end) < 32 and t > 0.65
            else 1
            if offset > 3
            else 0
        )
        figure(s, frame, pos.x, pos.y, round((43 + pos.y * 0.041) / 4) * 4, club, end.x < pos.x)
    if moves is None:
        moves = [
            (i, min(4, i + HITS.get(kind, 0)), False)
            for i in [0] + [j + 1 for j, v in enumerate(existing) if v is not None]
        ]
    for start_base, destination, retired in moves:
        if retired and t > 0.92:
            continue
        progress = t
        if start_base and kind in ("SAC FLY", "FLY OUT"):
            progress = max(0, (t - 0.62) / 0.38)
        leg = start_base + progress * (destination - start_base)
        i = min(int(leg), 3)
        pos = BASES[i].lerp(BASES[i + 1], leg - i)
        figure(s, 5, pos.x - 12, pos.y, 60, None, i in (1, 2))
    mark = tuple(map(int, end))
    p.draw.ellipse(s, GOLD, (mark[0] - 24, mark[1] - 11, 48, 22), 3)
    ground = start.lerp(end, t)
    height = (
        loft if loft is not None else 35 if kind in ("GROUND OUT", "DOUBLE PLAY", "SINGLE") else 128
    )
    center = ground - V(0, min(ground.y - 20, 4 * t * (1 - t) * height))
    p.draw.ellipse(s, INK, (ground.x - 8, ground.y - 3, 16, 7))
    p.draw.circle(s, GOLD, center, 14, 2)
    ball(s, center, 9)


def callout(s, headline, detail="", color=FIRE):
    slant(s, (392, 95, 496, 60), INK)
    slant(s, (392, 95, 18, 60), color)
    mid(s, headline, 640, 123, 42, color, "display", 422)
    if detail:
        panel(s, (411, 155, 458, 33), NAVY)
        mid(s, detail, 640, 170, 18, WHITE, width=440)


def instructions(s, left_line, right_line):
    s.blit(shade(1280, 56, 237), (0, 664))
    text(s, left_line, 30, 690, 22, WHITE, width=712)
    right(s, right_line, 1250, 690, 21, AQUA, width=490)
