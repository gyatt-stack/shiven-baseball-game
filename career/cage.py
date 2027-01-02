"""Five live pitches, with workout rewards handled only by the career screen."""

import pygame as p

from career.progression import college
from data.players import gethitters
from data.teams import getrankedteams, getteam
from engine.gameplay import Gameplay
from ui import style as u


def venue_for(phase):
    if phase in ("MAJORS", "POSTSEASON", "OFFSEASON"):
        return "lights"
    if phase in ("A", "AA", "AAA"):
        return "minors"
    return "college" if phase in ("COLLEGE", "DRAFT") else "school"


class Cage(Gameplay):
    total = 5
    goal = 3

    def __init__(self, game, player, ratings):
        team = getteam(player.get("club")) or getrankedteams()[12]
        other = next(t for t in getrankedteams() if t != team)
        lineup = list(gethitters(team["abbr"]))
        lineup[0] = dict(
            lineup[0],
            name=player["first_name"] + " " + player["last_name"],
            number=player["number"],
            bats=player["bats"],
            contact=ratings["CON"],
            power=ratings["POW"],
            speed=ratings["SPD"],
        )
        super().__init__(
            game,
            dict(
                mode="CAGE",
                userteam=team,
                cputeam=other,
                innings=1,
                difficulty=game.profile["difficulty"],
                lineups=[lineup, gethitters(other["abbr"])],
            ),
        )
        self.venue = venue_for(player["career_phase"])
        if self.venue == "school":
            self.m.teams = (dict(team, primary=(35, 26, 68), secondary=(167, 113, 247)), other)
        elif self.venue == "college":
            self.m.teams = (dict(team, **college(player)), other)

    def reset(self):
        super().reset()
        self.pitcher = dict(self.pitcher, name="Pitching machine")

    def act(self, power=False, protect=False):
        if self.state == "RESULT" and self.count >= self.total:
            self.done = True
            return
        super().act(power, protect)

    def handle(self, e):
        if self.done:
            return
        if e.type in (p.MOUSEMOTION, p.MOUSEBUTTONDOWN):
            self.pointer(e)
        if e.type == p.KEYDOWN:
            if e.key in u.OK or (self.state == "PITCH" and e.key in (p.K_x, p.K_c)):
                self.act(e.key == p.K_x, e.key == p.K_c)

    def draw(self, s):
        super().draw(s)
        u.panel(s, (24, 19, 360, 94), u.INK)
        u.text(s, "BATTING CAGE", 42, 44, 20, u.AQUA, "display")
        u.right(s, f"{self.count} / {self.total} PITCHES", 364, 44, 18)
        u.text(s, f"{self.contacts} / {self.goal} FAIR BALLS", 42, 81, 29, u.WHITE, "display")
        u.panel(s, (925, 666, 355, 52), u.INK)
        u.right(s, "ESC   Leave drill", 1248, 691, 20, u.AQUA)
