"""Player lock advances the same live box score used by Quick Play."""

import random

import pygame as p

from career.cage import venue_for
from career.progression import LEVELS, college
from data.players import gethitters
from data.teams import getrankedteams, getteam
from engine.fielding import FlyBall
from engine.gameplay import Gameplay
from engine.rules import clamp, computer, make_pitch
from ui import ballpark as park
from ui import style as u

SCHOOLS = [
    ("OAK", "Oak Hill", "Owls"),
    ("PNE", "Pine Valley", "Bears"),
    ("CST", "Coast Ridge", "Ospreys"),
    ("WST", "West River", "Wolves"),
]
FIRST = "Arin Marco Felix Priyesh Darius Malik Gio Ruben Nico Beau Jae Luca Theo Emilio August Jules Koa Orion".split()
LAST = "Fujita Ibarra Khatri Adeyemi Vazquez Baek Cardenas Whittaker Marlowe Paredes Morita McKenna Parkhurst Dalal Kessler Nguyen".split()


def school_roster(match, side, club, year, skip_first):
    """Stable names within one school year, including bullpen and box score."""
    rng = random.Random(f"{club['fullname']}:{year}")
    names = [f"{first} {last}" for last in LAST for first in FIRST]
    rng.shuffle(names)
    for i, row in enumerate(match.lineups[side]):
        if skip_first and not i:
            continue
        name = names.pop()
        match.lineups[side][i] = dict(row, name=name)
        match.stats[side][i]["name"] = name
    match.staff[side] = [dict(row, name=names.pop()) for row in match.staff[side]]


class PlayerLock(Gameplay):
    def __init__(self, game, d, ratings, starts, full=False):
        self.bats = d["role"] != "STARTING PITCHER"
        self.starts = starts
        self.full = full and starts
        self.catches = self.steals = 0
        self.ratings = ratings
        self.field_pos = (
            d["position"]
            if d["position"] in park.SPOTS and d["position"] not in ("C", "P")
            else "CF"
        )
        self.throws = set()
        self.fielded = set()
        self.run_choices = set()
        self.name = d["first_name"] + " " + d["last_name"]
        team = getteam(d.get("club")) or getrankedteams()[12]
        other = [t for t in getrankedteams() if t != team][
            (d["record_wins"] + d["record_losses"] + 7) % 29
        ]
        d1 = dict(team)
        if d["career_phase"] not in (*LEVELS, "POSTSEASON"):
            if d["career_phase"] == "COLLEGE":
                d1.update(college(d))
                d1["fullname"] = d1["city"] + " " + d1["name"]
            else:
                d1.update(
                    abbr="RAV",
                    city="Redmond Ridge",
                    name="Ravens",
                    fullname="Redmond Ridge Ravens",
                    primary=(35, 26, 68),
                    secondary=(167, 113, 247),
                )
        line = list(gethitters(team["abbr"]))
        penalty = max(0, 45 - d["energy"]) // 3
        if self.bats:
            line[0] = dict(
                line[0],
                name=self.name,
                number=d["number"],
                bats=d["bats"],
                position=self.field_pos,
                contact=ratings["CON"] - penalty,
                power=ratings["POW"] - penalty,
                speed=ratings["SPD"] - penalty,
            )
        setup = dict(
            mode="CAREER",
            userteam=team,
            cputeam=other,
            innings=9 if d["career_phase"] in (*LEVELS, "POSTSEASON") else 7,
            lineups=[line, gethitters(other["abbr"])],
            difficulty=game.profile["difficulty"],
        )
        super().__init__(game, setup)
        if self.bats:
            d1["defense"] = clamp(d1["defense"] + round((ratings["ARM"] - 75) * 0.16), 35, 99)
        phase = d["career_phase"]
        self.venue = venue_for(phase)
        self.playoffs = phase in ("POSTSEASON", "DIAMOND1250")
        gap = {
            "REGULAR": 23,
            "QUALIFIER": 21,
            "DIAMOND1250": 18,
            "COLLEGE": 15,
            "A": 11,
            "AA": 7,
            "AAA": 4,
        }.get(phase, 0)
        if gap:

            def develop(row):
                return {
                    k: max(35, v - gap)
                    if k in ("power", "contact", "speed", "velocity", "control", "arm", "fielding")
                    else v
                    for k, v in row.items()
                }

            other = dict(other, defense=max(35, other["defense"] - gap))
            d1["defense"] = max(35, d1["defense"] - gap)
            for side in (0, 1):
                self.m.lineups[side] = [
                    h if side == 0 and i == 0 and self.bats else develop(h)
                    for i, h in enumerate(self.m.lineups[side])
                ]
                self.m.staff[side] = [develop(h) for h in self.m.staff[side]]
            if gap >= 15:
                abbr, school, mascot = SCHOOLS[(d["season_game"] - 1) % len(SCHOOLS)]
                school += " University" if phase == "COLLEGE" else " High"
                other.update(abbr=abbr, city=school, name=mascot, fullname=f"{school} {mascot}")
                school_roster(self.m, 0, d1, d["year"], self.bats)
                school_roster(self.m, 1, other, d["year"], False)
        self.m.teams = (d1, other)
        if starts:
            self.m.staff[0][0] = dict(
                self.m.staff[0][0],
                name=self.name,
                control=ratings["CTL"] - penalty,
                velocity=ratings["VEL"] - penalty,
            )
        self.seek()

    def seek(self):
        """Simulate teammates. Only stop when this character has control."""
        m = self.m
        while not m.done:
            if m.side == 0 and self.bats:
                if m.order[0] == 0:
                    break
                if (
                    m.bases[0] == 0
                    and m.bases[1] is None
                    and len(m.history) not in self.run_choices
                ):
                    self.run_choices.add(len(m.history))
                    self.reset()
                    self.state = "STEAL"
                    return
            if m.side == 1:
                if (
                    self.starts
                    and m.pitcher_index[0] == 0
                    and (self.full or (m.inning % 2 and m.inning not in self.throws))
                ):
                    break
                if (
                    self.bats
                    and not self.full
                    and not (self.starts and m.pitcher_index[0] == 0)
                    and self.game.profile["fielding"]
                    and m.inning in (2, 5, 8)
                    and m.inning not in self.fielded
                ):
                    self.fielded.add(m.inning)
                    self.reset()
                    self.state = "DEFENSE"
                    self.fly = FlyBall(
                        self.field_pos, self.ratings["SPD"], self.ratings["FLD"], m.rng, self.skill
                    )
                    return
            pitch = make_pitch(m.rng, m.pitcher, tired=m.fatigue)
            outcome, _ = computer(
                m.rng, pitch, m.hitter, m.teams[1 - m.side]["defense"], tired=m.fatigue
            )
            m.record(outcome)
        if m.done:
            self.done = True
        else:
            self.reset()

    def resolve(self):
        inning = self.m.inning
        count = len(self.m.history)
        super().resolve()
        if not self.batting and len(self.m.history) != count:
            self.throws.add(inning)

    def act(self, power=False, protect=False):
        if self.state == "RESULT":
            self.seek()
        elif self.state == "DEFENSE":
            self.fly.dive_for_ball()
        elif self.state == "STEAL":
            self.attempt_run(False)
        else:
            super().act(power, protect)

    def attempt_run(self, go):
        m = self.m
        if go:
            safe = m.steal_second(self.ratings["SPD"])
            self.steals += int(bool(safe))
            self.game.sound("safe_call" if safe else "out_call")
            self.message = m.last
            self.state = "RESULT"
        else:
            self.seek()

    def update(self, dt):
        if self.paused or self.done:
            return
        if self.state != "DEFENSE":
            return super().update(dt)
        caught = self.fly.update(dt, p.key.get_pressed())
        if caught is not None:
            self.catches += int(caught)
            self.m.record(
                "FLY OUT" if caught else "SINGLE", depth=self.fly.depth, arm=self.ratings["ARM"]
            )
            self.game.sound("glove_pop" if caught else "safe_call")
            self.message = (
                "DIVING CATCH" if caught and self.fly.dive else "CATCH" if caught else "BASE HIT"
            )
            self.feedback = "Defense   /   " + self.field_pos
            self.state = "FIELD_RESULT"

    def handle(self, e):
        if self.done:
            return
        if e.type in (p.MOUSEMOTION, p.MOUSEBUTTONDOWN):
            if self.paused:
                if not self.menu_click(e, 3):
                    return
                e = p.event.Event(p.KEYDOWN, key=p.K_RETURN)
            elif self.state == "FIELD_RESULT" and e.type == p.MOUSEBUTTONDOWN and e.button == 1:
                self.seek()
                return
            else:
                self.pointer(e)
                return
        if e.type != p.KEYDOWN:
            return
        k = e.key
        if k in (p.K_ESCAPE, p.K_p):
            self.paused = not self.paused
            self.choice = 0
            return
        if self.paused:
            self.choice = u.nav(k, self.choice, 3)
            if k in u.OK:
                self.paused = False
                if self.choice == 1:
                    self.simmed = True
                    self.m.sim()
                    self.done = True
                if self.choice == 2:
                    return "ABANDON"
            return
        if self.state == "STEAL" and k == p.K_s:
            self.attempt_run(True)
        elif self.state == "FIELD_RESULT" and k in u.OK:
            self.seek()
        elif k == p.K_r and self.state == "RESULT" and self.replay and self.exit_velocity:
            self.state = "REPLAY"
            self.clock = 0
        elif k in u.OK or (self.state == "PITCH" and k in (p.K_x, p.K_c)):
            self.act(k == p.K_x, k == p.K_c)
        elif self.state == "READY" and p.K_1 <= k <= p.K_4:
            self.kind = k - p.K_1

    def draw(self, s):
        m = self.m
        if self.state in ("DEFENSE", "FIELD_RESULT", "STEAL"):
            if self.state == "STEAL":
                park.overhead(
                    s,
                    park.BASES[0],
                    park.BASES[0],
                    0,
                    "",
                    m.bases,
                    club=m.teams[1],
                    batting_club=m.teams[0],
                )
                park.callout(
                    s, "STEAL SECOND?", f"Speed  {self.ratings['SPD']}     /     {m.outs} outs"
                )
                park.instructions(s, "S   Steal second    /    ENTER   Hold", "ESC   Pause")
            else:
                self.fly.draw(s, m.bases, self.m.teams[0], self.m.teams[1])
                if self.state == "FIELD_RESULT":
                    park.callout(s, self.message, self.feedback)
                    park.instructions(s, "ENTER   Continue", f"{self.field_pos}   /   {self.name}")
            park.score(s, m.teams, m.runs, m.inning, m.side, (m.balls, m.strikes), m.outs, m.bases)
        else:
            super().draw(s)
        if self.paused:
            u.board(
                s,
                "PLAYER LOCK",
                "Leaving rolls back this game only.",
                ["RESUME", "SIM TO FINAL", "LEAVE WITHOUT SAVING"],
                self.choice,
            )
