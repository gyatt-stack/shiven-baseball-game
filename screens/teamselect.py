import pygame as p

from data.players import gethitters, getrotation
from data.teams import getrankedteams
from ui import style as u


class TeamSelectScreen:
    def __init__(self, game):
        self.game = game
        self.teams = getrankedteams()
        self.ids = [0, 1]
        self.active = 0
        self.mode = "QUICK"

    def update(self, dt):
        pass

    def open(self, mode):
        self.mode = mode
        self.active = 0
        self.pick_hitter = mode in ("PRACTICE", "DERBY")
        self.hitter_index = 0
        self.solo = mode in ("PRACTICE", "DERBY", "MANAGER", "SEASON", "CUP")
        self.game.changescreen("teamselect")

    def handleevent(self, e):
        if e.type != p.KEYDOWN:
            return
        k = e.key
        if k in u.BACK:
            self.game.changescreen("mainmenu")
        elif k in (p.K_TAB,) + u.UP + u.DOWN and not self.solo:
            self.active ^= 1
        elif self.pick_hitter and k in u.UP + u.DOWN:
            self.hitter_index = u.nav(k, self.hitter_index, 9)
            self.game.sound("menu_move")
        elif k in u.LEFT + u.RIGHT + (p.K_r,):
            i = self.active
            d = -1 if k in u.LEFT else 1
            if k == p.K_r:
                import random

                self.ids[i] = random.randrange(len(self.teams))
            else:
                self.ids[i] = (self.ids[i] + d) % 30
            if self.ids[0] == self.ids[1]:
                self.ids[1 - i] = (self.ids[1 - i] + d) % 30
            self.game.sound("menu_move")
        elif k in u.OK:
            first, second = (self.teams[i] for i in self.ids)
            if self.mode in ("MANAGER", "CUP", "SEASON"):
                self.game.screens["league"].new(first)
                return
            self.game.gamedata = dict(
                mode=self.mode,
                userteam=first,
                hitter_index=self.hitter_index,
                cputeam=second,
                innings=self.game.profile["innings"],
                difficulty=self.game.profile["difficulty"],
            )
            if self.solo:
                self.game.start()
            else:
                self.game.changescreen("difficulty")

    def draw(self, s):
        u.head(
            s,
            "CHOOSE YOUR CLUB" if self.solo else "SET THE MATCHUP",
            self.mode + "    /    30 CLUBS",
        )
        for i, idx in enumerate(self.ids):
            if i == 1 and self.solo:
                u.panel(s, (657, 135, 570, 494), u.NAVY)
                t = self.teams[self.ids[0]]
                u.text(
                    s,
                    "CHOOSE YOUR HITTER" if self.pick_hitter else "STARTING NINE",
                    686,
                    171,
                    32,
                    u.WHITE,
                    "display",
                )
                u.right(s, "CON    POW    SPD", 1198, 171, 18, u.AQUA)
                for j, h in enumerate(gethitters(t["abbr"])):
                    y = 222 + j * 41
                    if self.pick_hitter and self.hitter_index == j:
                        u.panel(s, (674, y - 19, 535, 38), u.PANEL, u.AQUA)
                    u.text(s, f"{j + 1}    {h['position']}", 687, y, 19, u.MUTED)
                    u.text(s, h["name"], 756, y, 21, u.WHITE, "body")
                    for a, key in enumerate(("contact", "power", "speed")):
                        u.mid(s, h[key], 1097 + a * 44, y, 21, u.GOLD)
                continue
            t = self.teams[idx]
            x = 52 + i * 605
            u.panel(s, (x, 135, 570, 494), u.NAVY, u.FIRE if i == self.active else u.LINE)
            if i == self.active:
                u.slant(s, (x + 16, 145, 155, 39), u.FIRE)
            tag = (
                "YOUR CLUB"
                if self.solo
                else ("PLAYER 1", "PLAYER 2")[i]
                if self.mode == "VERSUS"
                else ("YOU  /  AWAY", "CPU  /  HOME")[i]
            )
            u.mid(s, tag, x + 93, 164, 21, u.INK if i == self.active else u.MUTED)
            u.right(s, "RANK   " + str(t["ranking"]).zfill(2), x + 537, 165, 22, u.AQUA)
            u.emblem(s, t, x + 94, 272, 63)
            u.text(s, t["city"].upper(), x + 179, 218, 24, u.MUTED)
            u.text(s, t["name"].upper(), x + 176, 269, 57, u.WHITE, "display", width=360)
            u.text(s, t["stadium"], x + 179, 319, 18, u.AQUA, "body", width=350)
            for j, r in enumerate(("offense", "pitching", "defense", "speed")):
                y = 382 + j * 38
                u.text(s, r.upper(), x + 37, y, 20)
                u.meter(s, x + 147, y - 4, 310, t[r], color=u.AQUA if j % 2 == 0 else u.FIRE)
                u.right(s, t[r], x + 529, y, 23)
            u.text(s, "ACE", x + 38, 559, 18, u.MUTED)
            u.text(s, getrotation(t["abbr"])[0]["name"], x + 100, 558, 22)
            u.text(s, "OVR", x + 400, 560, 20, u.GOLD)
            u.right(s, t["overall"], x + 536, 556, 56, u.GOLD, "display")
        u.foot(
            s,
            [("A / D", "Change club")]
            + (
                [("W / S", "Hitter")]
                if self.pick_hitter
                else []
                if self.solo
                else [("TAB", "Switch sides")]
            )
            + [("R", "Random"), ("ENTER", "Continue"), ("ESC", "Back")],
        )
