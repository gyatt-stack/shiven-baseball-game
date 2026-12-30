"""Deterministic arcade balance checks. Run python -m tests.measure_balance from the repo root."""

import random
from collections import Counter

from data.teams import getrankedteams
from engine.manager import Manager
from engine.rules import HITS, Match, Pitch, computer, swing


def line(counts):
    pa = sum(counts.values())
    ab = pa - counts["WALK"] - counts["SAC FLY"]
    hits = sum(counts[k] for k in HITS)
    bases = sum(counts[k] * n for k, n in HITS.items())
    return (
        f"AVG {hits / max(1, ab):.3f}  OBP {(hits + counts['WALK']) / pa:.3f}  "
        f"SLG {bases / max(1, ab):.3f}  BB {counts['WALK'] / pa:.2%}  "
        f"K {counts['STRIKEOUT'] / pa:.2%}  AB {ab}"
    )


def location(x, y, n=20000):
    rng = random.Random(321)
    batter = dict(contact=80, power=80)
    counts = Counter()
    for _ in range(n):
        balls = strikes = 0
        while True:
            pitch = Pitch("FASTBALL", x, y, 91, 1.0)
            result, _ = computer(rng, pitch, batter, 80, difficulty=3, repeat=3)
            if result == "BALL":
                balls += 1
                if balls == 4:
                    counts["WALK"] += 1
                    break
            elif result == "STRIKE":
                strikes += 1
                if strikes == 3:
                    counts["STRIKEOUT"] += 1
                    break
            elif result == "FOUL":
                strikes = min(2, strikes + 1)
            else:
                counts[result] += 1
                break
    return counts


def plan(side, selection, n=8000):
    rng = random.Random(256)
    clubs = getrankedteams()
    counts = Counter()
    manager = Manager.__new__(Manager)
    manager.plan = selection
    while sum(counts.values()) < n:
        m = Match(*rng.sample(clubs, 2), rng=rng)
        manager.m = m
        m.side = side
        m.lines = [[0], [0]]
        while m.side == side and sum(counts.values()) < n:
            manager.play_batter()
            counts[m.last] += 1
    return counts


def swings(skill, sigma, power, n=20000):
    rng = random.Random(432)
    outcomes = random.Random(732)
    counts = Counter()
    for _ in range(n):
        timing = rng.gauss(0, 0.10 * sigma)
        distance = abs(rng.gauss(0, 48 * sigma))
        outcome, _ = swing(outcomes, timing, distance, dict(contact=80, power=80), 80, skill, power)
        counts[outcome] += 1
    return sum(HITS.get(k, 0) * v for k, v in counts.items()) / n


if __name__ == "__main__":
    for x, y in [(0, 0), (70, 89), (145, 145)]:
        print((x, y), line(location(x, y)))
    for side in (0, 1):
        for selection in range(3):
            print("bat" if side == 0 else "pitch", selection, line(plan(side, selection)))
    for skill in (0, 3):
        for sigma in (0.20, 0.65, 1.35):
            print(
                "level",
                skill,
                "scatter",
                sigma,
                "bases per swing (contact, power)",
                *(round(swings(skill, sigma, power), 3) for power in (False, True)),
            )
