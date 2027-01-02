"""Scoring shared by interactive pitches, quick simulation, and the bullpen."""

import math
import random
from dataclasses import dataclass

from data.players import getbullpen, gethitters, getrotation

HITS = {"SINGLE": 1, "DOUBLE": 2, "TRIPLE": 3, "HOME RUN": 4}
OUTS = ("GROUND OUT", "FLY OUT", "LINE OUT", "STRIKEOUT")
PITCHES = ("FASTBALL", "SLIDER", "CHANGEUP", "CURVE")
# Pixel offsets from the middle of the 144 x 184 strike zone.
ZONE = (72, 92)


def clamp(value, low, high):
    return min(high, max(low, value))


@dataclass(frozen=True)
class Pitch:
    name: str
    x: float
    y: float
    mph: int
    seconds: float

    @property
    def inside(self):
        return abs(self.x) <= ZONE[0] and abs(self.y) <= ZONE[1]

    @property
    def reach(self):
        """How far the ball misses the nearest edge, in units of a batter's reach."""
        return math.hypot(max(0, abs(self.x) - ZONE[0]), max(0, abs(self.y) - ZONE[1])) / 60

    def position(self, t):
        """Perspective from the mound, with late spin and gravity."""
        side, drop = ((0, 6), (74, 26), (-22, 47), (32, 96))[PITCHES.index(self.name)]
        arc = t * (1 - t)
        u = 0.36 * t + 0.64 * t * t
        return (
            620 + (20 + self.x) * u + side * arc * 2.6,
            271 + (175 + self.y) * u - drop * arc * 2.7,
        )


def make_pitch(rng, pitcher, difficulty=1, aim=None, kind=None, tired=0, cage=False):
    if kind is None:
        kind = rng.choices(range(4), [50, 23, 16, 11])[0]
    if aim is None:
        x, y = rng.uniform(-62, 62), rng.uniform(-82, 82)
        control = pitcher.get("control", 80)
        if not cage and rng.random() < clamp(0.42 + (80 - control) * 0.0018, 0.32, 0.55):
            if rng.random() < 0.54:
                x = rng.choice((-1, 1)) * rng.uniform(79, 131)
            else:
                y = rng.choice((-1, 1)) * rng.uniform(99, 145)
        # A selected location is intent, not a guaranteed strike. Keep cage feeds hittable.
        if not cage:
            spread = 3 + (100 - control) * 0.38 + tired * 15
            x, y = (clamp(rng.gauss(v, spread), -155, 155) for v in (x, y))
    else:
        spread = 7 + (100 - pitcher.get("control", 80)) * 0.31 + kind * 2 + tired * 20
        x, y = (clamp(rng.gauss(v, spread), -155, 155) for v in aim)
    mph = round(
        91
        + (pitcher.get("velocity", 82) - 80) * 0.35
        + rng.uniform(-2, 2)
        - (0, 7, 10, 14)[kind]
        - 3 * tired
    )
    secs = (1.18, 0.98, 0.84, 0.72)[difficulty] * 94 / mph
    return Pitch(PITCHES[kind], x, y, mph, secs)


def batted_ball(rng, quality, power=80, defense=80):
    """Contact quality affects hit probability as well as extra bases."""
    q = clamp(quality, 0, 1)
    hit = clamp(0.092 + 0.635 * q**1.55 + (power - 80) * 0.002 - (defense - 80) * 0.003, 0.04, 0.82)
    if rng.random() >= hit:
        return rng.choices(OUTS[:3], [max(1, 6 - 4 * q), 3, 1 + 2 * q])[0]
    if q > 0.62 and rng.random() < clamp((q - 0.62) * 0.95 + (power - 80) * 0.005, 0.015, 0.49):
        return "HOME RUN"
    return rng.choices(["SINGLE", "DOUBLE", "TRIPLE"], [92 - 29 * q, 7 + 27 * q, 1 + 2 * q])[0]


def pci_radius(contact, difficulty, power=False, protect=False):
    """Semi-major axis of the contact envelope at ideal swing timing."""
    size = 0.69 if power else 1.18 if protect else 1
    return max(24, (124, 103, 89, 77)[difficulty] * size + (contact - 80) * 0.82)


def swing(
    rng,
    timing,
    distance,
    hitter,
    defense,
    difficulty=1,
    power=False,
    derby=False,
    *,
    live=False,
    protect=False,
):
    window = (0.28, 0.235, 0.195, 0.16)[difficulty] * (0.66 if power else 1.15 if protect else 1)
    radius = pci_radius(hitter["contact"], difficulty, power, protect)
    error = ((timing / window) ** 2 + (distance / radius) ** 2) ** 0.5
    if error > 1.18:
        return "STRIKE", 0
    q = clamp(1 - 0.68 * error + (0.045 if power else -0.14 if protect else 0), 0, 1)
    if error > 1 or (error > 0.5 and rng.random() < 0.48 * error):
        return "FOUL", q
    if live:
        return "CONTACT", q
    if derby:
        return ("HOME RUN" if q > 0.68 else "FLY OUT"), q
    return batted_ball(rng, q, hitter["power"] + 8 * power, defense), q


def computer(rng, pitch, hitter, defense, difficulty=1, tired=0, repeat=0, *, live=False):
    """The CPU chases some balls and punishes repeated pitches over the middle."""
    central = max(0, 1 - (abs(pitch.x) / 82 + abs(pitch.y) / 103) / 2)
    reach = min(1, pitch.reach)
    chase = (0.35 - 0.035 * difficulty) * (1 - 0.78 * reach)
    if rng.random() > (0.63 + central * 0.19 if pitch.inside else chase):
        return ("STRIKE" if pitch.inside else "BALL"), 0
    adjust = (
        (hitter["contact"] - 80) * 0.003
        + (difficulty - 1) * 0.04
        + 0.05 * repeat
        - 0.003 * (pitch.mph - 89)
    )
    # Recognizing a repeated pitch cannot put it back within reach.
    contact = (
        clamp(0.76 + adjust, 0.28, 0.95)
        if pitch.inside
        else clamp(0.59 + adjust, 0.20, 0.88) * (1 - reach)
    )
    if rng.random() >= contact:
        return "STRIKE", 0
    if rng.random() < 0.33 + 0.25 * reach:
        return "FOUL", 0
    quality = 0.37 + 0.29 * central + adjust + 0.13 * tired
    if not pitch.inside:
        quality = min(quality, 0.34 - 0.24 * reach)
    q = clamp(rng.gauss(quality, 0.2) * (1 - 0.5 * reach), 0.02, 0.99)
    if live:
        return "CONTACT", q
    return batted_ball(rng, q, hitter["power"], defense), q


class Match:
    """The away lineup is side 0. No pygame or wall clock state in the rules."""

    def __init__(self, away, home, innings=9, rng=None, lineups=None, starters=None):
        self.teams = (away, home)
        self.length = innings
        self.rng = rng or random.Random()
        self.lineups = lineups or [gethitters(t["abbr"]) for t in self.teams]
        self.stats = [
            [
                dict(
                    name=p["name"],
                    position=p["position"],
                    ab=0,
                    h=0,
                    r=0,
                    rbi=0,
                    bb=0,
                    so=0,
                    hr=0,
                    double=0,
                    triple=0,
                )
                for p in order
            ]
            for order in self.lineups
        ]
        starters = starters or [0, 0]
        self.staff = [
            [getrotation(t["abbr"])[i]] + getbullpen(t["abbr"])
            for t, i in zip(self.teams, starters)
        ]
        self.pitcher_index = [0, 0]
        self.pitch_counts = [0, 0]
        self.total_pitches = [0, 0]
        self.starter_stats = [dict(outs=0, k=0, hits=0, walks=0, pitches=0) for _ in self.teams]
        self.inning = 1
        self.side = 0
        self.order = [0, 0]
        self.runs = [0, 0]
        self.hits = [0, 0]
        self.lines = [[0], []]
        self.bases = [None, None, None]
        self.balls = self.strikes = self.outs = 0
        self.done = False
        self.history = []
        self.last = "Play ball"
        self.last_scored = 0
        self.note = ""

    @property
    def hitter(self):
        return self.lineups[self.side][self.order[self.side]]

    @property
    def pitcher(self):
        i = 1 - self.side
        return self.staff[i][self.pitcher_index[i]]

    @property
    def fatigue(self):
        i = 1 - self.side
        start = 64 if not self.pitcher_index[i] else 18
        return clamp((self.pitch_counts[i] - start) / (98 - start if start == 64 else 17), 0, 1)

    def relieve(self, side):
        if self.pitcher_index[side] + 1 >= len(self.staff[side]):
            return False
        self.pitcher_index[side] += 1
        self.pitch_counts[side] = 0
        self.note = self.staff[side][self.pitcher_index[side]]["name"] + " enters in relief"
        return True

    def _score(self, runner):
        self.stats[self.side][runner]["r"] += 1
        self.runs[self.side] += 1
        self.lines[self.side][-1] += 1
        self.last_scored += 1

    def _walk(self, batter):
        for base in range(3):
            self.bases[base], batter = batter, self.bases[base]
            if batter is None:
                return
        self._score(batter)

    def _advance(self, batter, n):
        occupied = [None] * 3
        for i in (2, 1, 0):
            runner = self.bases[i]
            if runner is None:
                continue
            target = i + n
            if n < 3 and i < 2 and target <= 2:
                speed = self.lineups[self.side][runner]["speed"]
                if (target == 2 or occupied[2] is None) and self.rng.random() < 0.25 + (
                    speed - 75
                ) * 0.006 + 0.15 * (self.outs == 2):
                    target += 1
            if target >= 3:
                self._score(runner)
                if (
                    n != 4
                    and self.side == 1
                    and self.inning >= self.length
                    and self.runs[1] > self.runs[0]
                ):
                    break
            else:
                occupied[target] = runner
        if n == 4:
            self._score(batter)
        else:
            occupied[n - 1] = batter
        self.bases = occupied

    def steal_second(self, speed):
        """Return None when the base is unavailable. A third out ends the half."""
        runner = self.bases[0]
        if self.done or runner is None or self.bases[1] is not None:
            return None
        self.bases[0] = None
        safe = self.rng.random() < clamp(0.27 + speed * 0.006, 0.48, 0.90)
        self.last = "STOLEN BASE" if safe else "CAUGHT STEALING"
        self.last_scored = 0
        self.history.append(
            (self.inning, self.side, self.stats[self.side][runner]["name"], self.last, 0)
        )
        if safe:
            self.bases[1] = runner
        else:
            self.outs += 1
            if not self.pitcher_index[1 - self.side]:
                self.starter_stats[1 - self.side]["outs"] += 1
            if self.outs == 3:
                self.balls = self.strikes = 0
                self._next_half()
        return safe

    def _next_half(self):
        if self.inning >= self.length and (
            self.runs[1] > self.runs[0] or (self.side == 1 and self.runs[0] > self.runs[1])
        ):
            self.done = True
            return
        self.outs = 0
        self.bases = [None] * 3
        self.inning += self.side
        self.side = 1 - self.side
        self.lines[self.side].append(0)
        if self.inning > self.length:
            self.bases[1] = (self.order[self.side] - 1) % 9

    def grounder(self, allow_double=True):
        first, second, third = self.bases
        if self.outs == 2:
            return "GROUND OUT"
        twin = allow_double and first is not None and self.rng.random() < 0.45
        if twin:
            self.outs += 1
            self.bases[0] = None
            if self.outs == 2:
                return "DOUBLE PLAY"
        if third is not None and (
            (first is not None and second is not None) or self.rng.random() < 0.48
        ):
            self._score(third)
            third = None
        if second is not None and third is None and (first is not None or self.rng.random() < 0.55):
            third, second = second, None
        if first is not None and not twin:
            second = first
        self.bases = [None, second, third]
        return "DOUBLE PLAY" if twin else "GROUND OUT"

    def tag_up(self, depth, arm):
        if self.outs == 2:
            return "FLY OUT"
        if depth is None:
            depth = self.rng.random()
        for base in (2, 1):
            runner = self.bases[base]
            if runner is None or (base == 1 and self.bases[2] is not None):
                continue
            speed = self.lineups[self.side][runner]["speed"]
            if depth + (speed - arm) * 0.006 < (0.39 if base == 2 else 0.72):
                continue
            self.bases[base] = None
            if base == 2:
                self._score(runner)
            else:
                self.bases[2] = runner
        return "SAC FLY" if self.last_scored else "FLY OUT"

    def record(self, outcome, *, depth=None, arm=None, allow_double=True):
        if self.done:
            return
        self.last_scored = 0
        self.note = ""
        side = self.side
        field = 1 - side
        before = self.bases.copy()
        idx = self.order[side]
        rec = self.stats[side][idx]
        self.pitch_counts[field] += 1
        self.total_pitches[field] += 1
        starter = self.starter_stats[field] if self.pitcher_index[field] == 0 else None
        outs_before = self.outs
        if starter is not None:
            starter["pitches"] += 1
        self.last = outcome
        if outcome == "BALL":
            self.balls += 1
            if self.balls < 4:
                return
            outcome = "WALK"
        if outcome == "FOUL":
            self.strikes = min(2, self.strikes + 1)
            return
        if outcome == "STRIKE":
            self.strikes += 1
            if self.strikes < 3:
                return
            outcome = "STRIKEOUT"
        if outcome == "WALK":
            rec["bb"] += 1
            self._walk(idx)
        elif outcome in HITS:
            rec["ab"] += 1
            rec["h"] += 1
            self.hits[side] += 1
            if outcome != "SINGLE":
                rec[{"HOME RUN": "hr", "DOUBLE": "double", "TRIPLE": "triple"}[outcome]] += 1
            self._advance(idx, HITS[outcome])
        elif outcome in OUTS:
            if outcome == "GROUND OUT":
                outcome = self.grounder(allow_double)
            elif outcome == "FLY OUT":
                outcome = self.tag_up(
                    depth, arm if arm is not None else self.teams[field]["defense"]
                )
            rec["ab"] += int(outcome != "SAC FLY")
            rec["so"] += int(outcome == "STRIKEOUT")
            self.outs += 1
        else:
            raise ValueError(outcome)
        if starter is not None:
            starter["outs"] += self.outs - outs_before
            starter["k"] += int(outcome == "STRIKEOUT")
            starter["hits"] += int(outcome in HITS)
            starter["walks"] += int(outcome == "WALK")
        self.last = outcome
        if outcome != "DOUBLE PLAY":
            rec["rbi"] += self.last_scored
        # Freeze destinations before a third out clears the diamond.
        self.moves = [(0, HITS.get(outcome, 1), outcome not in HITS and outcome != "WALK")]
        for start, runner in enumerate(before, 1):
            if runner is None:
                continue
            retired = outcome == "DOUBLE PLAY" and start == 1
            end = 2 if retired else self.bases.index(runner) + 1 if runner in self.bases else 4
            self.moves.append((start, end, retired))
        self.history.append((self.inning, side, rec["name"], outcome, self.last_scored))
        self.balls = self.strikes = 0
        self.order[side] = (idx + 1) % 9
        if side == 1 and self.inning >= self.length and self.runs[1] > self.runs[0]:
            self.done = True
            self.note = "Walk-off win"
        elif self.outs >= 3:
            self._next_half()
        if not self.done and self.pitch_counts[field] >= (35 if self.pitcher_index[field] else 97):
            self.relieve(field)

    def sim(self, half=False):
        start = (self.inning, self.side)
        while not self.done and (not half or start == (self.inning, self.side)):
            p = make_pitch(self.rng, self.pitcher, tired=self.fatigue)
            result, _ = computer(
                self.rng, p, self.hitter, self.teams[1 - self.side]["defense"], tired=self.fatigue
            )
            self.record(result)
