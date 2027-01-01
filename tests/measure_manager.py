"""Repeat the round two review with one fresh, seeded PA per matchup."""

import random
from collections import Counter

from data.teams import getrankedteams
from engine.manager import Manager
from engine.rules import Match
from tests.measure_balance import line


def sample(side, plan, n=30000):
    teams = getrankedteams()
    counts = Counter()
    for i in range(n):
        m = Match(teams[i % 30], teams[(i * 7 + 3) % 30], 9, rng=random.Random(i))
        m.side = side
        m.lines = [[0], [0]]
        g = Manager.__new__(Manager)
        g.m = m
        g.plan = plan
        g.play_batter()
        counts[m.last] += 1
    return counts


if __name__ == "__main__":
    for side, plans in enumerate(
        (("Swing away", "Work count", "Power"), ("Mix", "Attack", "Paint"))
    ):
        for i, label in enumerate(plans):
            print(label, line(sample(side, i)), flush=True)
