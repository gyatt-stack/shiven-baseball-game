"""Shared camera work for live games, player lock, and solo drills."""

import math
from functools import lru_cache

import pygame as p

from engine.rules import HITS, clamp, pci_radius
from ui.motion import BAT_ORIGINS, NUMBERS, batter_pose, pitcher_pose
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


@lru_cache(6)
def sheet(name):
    return p.image.load(ART / "art" / (name + ".webp")).convert_alpha()


@lru_cache(96)
def pitcher(frame, color):
    sprite = kit(frame, color, "delivery")
    return p.transform.smoothscale(sprite, (144, 144))


def jersey(club):
    if not club:
        return FIRE
    primary, secondary = club["primary"], club["secondary"]
    return tuple(secondary if max(secondary) >= 135 and sum(secondary) < 650 else primary)


@lru_cache(18)
def fabric(frame, atlas):
    """Separate saturation from neutral highlights once per pose."""
    cell = sheet(atlas).subsurface((frame % 3 * 512, frame // 3 * 512, 512, 512)).copy()
    if atlas == "delivery" and frame == 4:
        # The live pitch replaces the painted baseball on the release drawing.
        cell.fill((0, 0, 0, 0), (149, 104, 49, 52))
    dye = p.Surface((512, 512))
    if atlas != "plate" or frame != 4:
        for y in range(348 if atlas == "plate" else 267):
            for x in range(512):
                r, g, b, a = cell.get_at((x, y))
                if a > 48 and b > max(r, g) + 16:
                    value = min(255, round((b - r) * 1.5))
                    dye.set_at((x, y), (value,) * 3)
                    cell.set_at((x, y), (r, r, min(b, r + 8), a))
    return cell, dye


@lru_cache(72)
def kit(frame, color, atlas="plate"):
    base, dye = fabric(frame, atlas)
    sprite = base.copy()
    layer = dye.copy()
    layer.fill(color, special_flags=p.BLEND_RGB_MULT)
    sprite.blit(layer, (0, 0), special_flags=p.BLEND_RGB_ADD)
    return sprite


@lru_cache(1)
def warm_up():
    art("diamond")
    art("lights")
    sheet("defense")
    for i in range(6):
        action_cell(i)
    for atlas in ("hitter", "delivery", "plate"):
        for frame in range(3 if atlas == "plate" else 0, 6):
            fabric(frame, atlas)


@lru_cache(12)
def shadow(width, height):
    surface = p.Surface((width, height), p.SRCALPHA)
    for inset in range(6):
        reach = surface.get_rect().inflate(-inset * width // 12, -inset * height // 7)
        p.draw.ellipse(surface, (18, 12, 14, 28 + inset * 15), reach)
    return surface


@lru_cache(6)
def action_cell(index):
    # Ignore the sheet's two-pixel dividers and translucent background.
    cell = sheet("paths").subsurface((index % 3 * 256 + 3, index // 3 * 256 + 3, 250, 250)).copy()
    for y in range(250):
        for x in range(250):
            if cell.get_at((x, y)).a < 184:
                cell.set_at((x, y), (0, 0, 0, 0))
    return cell


@lru_cache(200)
def uniform(frame, height, color, flip, rear=False):
    if rear or frame == 5:
        sprite = p.transform.smoothscale(kit(frame, color), (height, height))
        return p.transform.flip(sprite, flip, False) if flip else sprite
    cell = (
        action_cell(frame - 6)
        if frame >= 6
        else sheet("defense").subsurface((frame % 3 * 512, frame // 3 * 512, 512, 512))
    )
    sprite = p.transform.smoothscale(cell, (height, height))
    # Recolor the saturated blue fabric only, preserving highlights and skin.
    if frame < 4 or frame >= 6:
        for y in range(height):
            for x in range(height):
                r, g, b, a = sprite.get_at((x, y))
                saturation = max(0, b - max(r, g))
                if a and saturation > 8:
                    sprite.set_at(
                        (x, y), (*[min(255, int(r + saturation * v / 200)) for v in color], a)
                    )
    return p.transform.flip(sprite, flip, False) if flip else sprite


def figure(s, frame, x, y, height, club=None, flip=False, rear=False):
    size = round(height)
    sprite = uniform(frame, size, jersey(club), flip, rear)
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


@lru_cache(96)
def pci_graphic(radius, scheme="CLASSIC"):
    """Outer contact boundary and inner barrel, drawn with supersampled edges."""
    w = radius * 2
    h = round(w * 0.68)
    canvas = p.Surface((2 * w + 28, 2 * h + 28), p.SRCALPHA)
    cx, cy = canvas.get_rect().center
    edge, core = {"CLASSIC": (AQUA, GOLD), "ICE": (WHITE, AQUA), "GOLD": (GOLD, GOLD)}[scheme]
    for scale, col, width in ((1, edge, 4), (0.52, core, 7)):
        rx, ry = round(w * scale), round(h * scale)
        rect = p.Rect(cx - rx, cy - ry, rx * 2, ry * 2)
        for angle in (0, math.pi):
            span = 0.78 if scale == 1 else 1.1
            for color, thick in (((3, 12, 24, 192), width + 5), (col, width)):
                p.draw.arc(canvas, color, rect, angle - span, angle + span, thick)
    for delta, size in ((-0.24, 6), (0, 10), (0.24, 6)):
        y = cy + round(delta * h)
        p.draw.circle(canvas, INK, (cx, y), size + 3)
        p.draw.circle(canvas, core, (cx, y), size)
    return p.transform.smoothscale_by(canvas, 0.5)


def bat_cursor(s, aim, contact=80, difficulty=1, power=False, protect=False, scheme="CLASSIC"):
    graphic = pci_graphic(round(pci_radius(contact, difficulty, power, protect)), scheme)
    s.blit(graphic, graphic.get_rect(center=V(C) + aim))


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


@lru_cache(40)
def uniform_batter(frame, left, number, primary, trim):
    sprite = p.transform.flip(kit(frame, trim, "hitter"), left, False)
    x, y, w, h, angle = NUMBERS[frame]
    if left:
        x, angle = 512 - x, -angle
    # Print directly on the fabric, after reflection, with contrasting piping.
    ink = WHITE if sum(trim) < 500 else INK
    outline = primary if ink == WHITE and sum(primary) < 310 else INK if ink == WHITE else WHITE
    face = font(86)
    for color, offsets in ((outline, ((-2, 0), (2, 0), (0, -2), (0, 2))), (ink, ((0, 0),))):
        digits = face.render(str(number), True, color)
        digits = digits.subsurface(digits.get_bounding_rect())
        label = p.transform.rotate(
            p.transform.smoothscale(digits, (w if int(number) > 9 else w // 2, h)), angle
        )
        for dx, dy in offsets:
            sprite.blit(label, label.get_rect(center=(x + dx, y + dy)))
    return sprite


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
    contact=80,
    difficulty=1,
    power=False,
    protect=False,
    scheme="CLASSIC",
    venue="lights",
):
    s.blit(art(venue), (0, 0))
    for x, y, sc in (
        (460, 347, 0.76),
        (821, 347, 0.76),
        (130, 369, 0.97),
        (1150, 369, 0.97),
        (324, 335, 0.48),
        (962, 335, 0.48),
        (666, 333, 0.41),
    ):
        figure(s, 0, x, y, 56 * sc, club)
    arm = pitcher_pose(wind, pct)
    mound = pitcher(arm, jersey(club))
    s.blit(shadow(95, 13), (592, 363))
    s.blit(mound, mound.get_rect(midbottom=(640, 372)))
    batting_club = batting_club or {"primary": NAVY, "secondary": FIRE}
    pose = batter_pose(pct, swing)
    hitter = uniform_batter(
        pose, left, number, tuple(batting_club["primary"]), jersey(batting_club)
    )
    start = BAT_ORIGINS[pose]
    if left:
        start = 1280 - 512 - start
    ground = 648 if pose < 3 else 654
    s.blit(shadow(327, 32), (759 if left else 194, ground - 17))
    s.blit(hitter, (start, ground - 495))
    figure(s, 3, 675 if not left else 605, 877, 322, club, rear=True)
    figure(s, 4, 770 if not left else 510, 904, 291, rear=True)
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
            bat_cursor(s, cursor, contact, difficulty, power, protect, scheme)
    if target and pct >= 0:
        t = clamp(pct, 0, 1)
        if guide:
            p.draw.circle(s, WHITE, (640 + target.x, 446 + target.y), 13, 2)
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


def project(flight, seconds):
    """Project a fair ray onto the illustrated diamond using base and wall landmarks."""
    x, y, z = flight.position(seconds)
    angle = flight.spray / 45
    side = abs(angle)
    distance = math.hypot(x, y)
    bag = 127.28 - 37.28 * side
    middle = V(640 + angle * 251, 307 + 129 * side)
    wall = V(640 + angle * 546, 96 + 99 * side**2)
    if distance <= bag:
        point = BASES[0].lerp(middle, distance / bag)
    else:
        delta = (distance - bag) / (flight.fence - bag)
        point = middle + (wall - middle) * min(1.13, delta)
    return point, z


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
    batting_club=None,
    flight=None,
    throw=None,
    runner_t=None,
):
    """Project the ground path and a separate, ballistic height for the fly ball."""
    s.blit(art("diamond"), (0, 0))
    t = clamp(t, 0, 1)
    if actors is None:
        actors = {k: V(pos) for k, pos in SPOTS.items()}
        nearest = sorted(actors, key=lambda k: actors[k].distance_to(end))
        if flight:
            first = flight.fielder()
            nearest.remove(first)
            nearest.insert(0, first)
        for i, k in enumerate(nearest[:2]):
            f = actors[k]
            dist = f.distance_to(end)
            actors[k] = (
                f.lerp(end, min(1, t * (1.36 if i == 0 else 0.67)))
                if kind not in HITS
                else f.lerp(end, min(0.90, t * 133 / (1 + dist)))
            )
    if throw is not None:
        actors["1B" if controlled != "1B" else "P"] = BASES[1].copy()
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
        facing_left = end.x < pos.x
        if throw is not None and k == controlled:
            frame, facing_left = 11, BASES[1].x < pos.x
        elif frame == 2 and flight and flight.roller:
            frame = 10
        elif frame == 1 and int(t * 18) % 2:
            frame = 9
        figure(s, frame, pos.x, pos.y, round((43 + pos.y * 0.041) / 4) * 4, club, facing_left)
    if moves is None:
        moves = [
            (i, min(4, i + HITS.get(kind, 0)), False)
            for i in [0] + [j + 1 for j, v in enumerate(existing) if v is not None]
        ]
    for start_base, destination, retired in moves:
        if retired and t > 0.92:
            continue
        progress = t if runner_t is None else runner_t
        if start_base and kind in ("SAC FLY", "FLY OUT"):
            progress = max(0, (t - 0.62) / 0.38)
        leg = start_base + progress * (destination - start_base)
        i = min(int(leg), 3)
        pos = BASES[i].lerp(BASES[i + 1], leg - i)
        frame = (
            (6, 7, 8, 7)[int(leg * 32) % 4] if destination != start_base and 0 < progress < 1 else 5
        )
        figure(s, frame, pos.x - 12, pos.y, 60, batting_club, i in (1, 2))
    if flight is not None:
        elapsed = t * flight.field_time
        ground, height = project(flight, elapsed)
        if throw is not None:
            ground = end.lerp(BASES[1], throw)
            height = 4 + 52 * throw * (1 - throw)
        else:
            # Short trail of actual trajectory samples, not an outcome-specific arc.
            for i in range(5, 0, -1):
                past, z = project(flight, max(0, elapsed - i * 0.032))
                pos = past - V(0, min(past.y - 20, z * 1.36))
                p.draw.circle(s, GOLD, pos, 7 - i)
        center = ground - V(0, min(ground.y - 20, height * 1.36))
    else:
        ground = start.lerp(end, t)
        height = loft if loft is not None else 128
        center = ground - V(0, min(ground.y - 20, 4 * t * (1 - t) * height))
    if throw is None:
        p.draw.ellipse(s, GOLD, (end.x - 24, end.y - 11, 48, 22), 3)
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
