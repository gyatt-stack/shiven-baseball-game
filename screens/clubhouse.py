"""Settings, a permanent card binder, and shareable fixed-pitch challenges."""

import random

import pygame as p

from data.players import gethitters
from data.teams import getrankedteams
from engine.audio import LEVELS as GAINS
from screens.difficulty import LENGTHS, LEVELS
from ui import style as u

CARDS = [(team, h) for team in getrankedteams() for h in gethitters(team["abbr"])]
OPTIONS = [
    ("difficulty", "DIFFICULTY", list(range(4))),
    ("innings", "GAME LENGTH", LENGTHS),
    ("guide", "PITCH LOCATION GUIDE", [True, False]),
    ("sound", "ALL AUDIO", [True, False]),
    ("fielding", "MANUAL FIELDING", [True, False]),
    ("fullscreen", "FULLSCREEN", [True, False]),
]


MIX = [(key, key.upper(), list(range(0, 101, 5))) for key in GAINS] + [
    ("pci", "PCI COLORS", ["CLASSIC", "ICE", "GOLD"])
]


class Clubhouse:
    def __init__(self, game):
        self.game = game

    def open(self, mode):
        self.mode = mode
        self.selected = 0
        self.page = 0
        self.code = ""
        self.msg = ""
        self.profile = self.game.profile
        self.game.changescreen("clubhouse")

    def update(self, dt):
        pass

    def handleevent(self, e):
        if e.type != p.KEYDOWN:
            return
        k = e.key
        d = self.profile
        if k == p.K_ESCAPE:
            self.game.changescreen("mainmenu")
        elif self.mode == "SETTINGS":
            if k == p.K_TAB:
                self.page = 1 - self.page
                self.selected = 0
                return
            rows = MIX if self.page else OPTIONS
            self.selected = u.nav(k, self.selected, len(rows))
            if k in u.OK + u.RIGHT + u.LEFT:
                key, _, choices = rows[self.selected]
                if key == "fullscreen":
                    self.game.togglefullscreen()
                else:
                    step = -1 if k in u.LEFT else 1
                    if key in GAINS:
                        d[key] = max(0, min(100, d[key] + step * 5))
                    else:
                        d[key] = choices[(choices.index(d[key]) + step) % len(choices)]
                    self.game.audio.refresh()
                    self.game.save()
                self.game.sound("menu_select")
        elif self.mode == "PACKS":
            if k in u.OK:
                stock = list(set(range(len(CARDS))) - set(d["cards"]))
                if not stock:
                    self.msg = "Collection complete"
                elif d["credits"] < 1:
                    self.msg = "Finish a game or a derby to earn a credit."
                else:
                    new = random.sample(stock, min(3, len(stock)))
                    d["cards"] = new + d["cards"]
                    d["credits"] -= 1
                    self.page = 0
                    self.game.save()
                    self.game.sound("cheer")
                    self.msg = "New cards added to your collection"
            elif k in u.LEFT + u.RIGHT:
                self.page = (self.page + (-1 if k in u.LEFT else 1)) % max(
                    1, (len(d["cards"]) + 2) // 3
                )
        elif self.mode == "CHALLENGE":
            if k == p.K_BACKSPACE:
                self.code = self.code[:-1]
            elif k in u.OK:
                if self.code and len(self.code) != 8:
                    self.msg = "Enter all eight digits or clear the code for a new round."
                    return
                seed = int(self.code[:4]) if self.code else random.randrange(1000, 10000)
                clubs = getrankedteams()
                self.game.gamedata = dict(
                    mode=self.mode,
                    seed=seed,
                    target=int(self.code[4:] or 0),
                    userteam=clubs[0],
                    cputeam=clubs[1],
                    difficulty=1,
                    innings=1,
                    return_to="mainmenu",
                )
                self.game.start()
            elif getattr(e, "unicode", "") in list("0123456789") and len(self.code) < 8:
                self.code += e.unicode
                self.msg = ""

    def draw(self, s):
        d = self.profile
        footer = [("ESC", "Back")]
        if self.mode == "SETTINGS":
            u.head(s, "AUDIO & PCI" if self.page else "SETTINGS", "SAVED ON THIS DEVICE")
            for i, (key, name, _) in enumerate(MIX if self.page else OPTIONS):
                value = (
                    f"{d[key]}%"
                    if key in GAINS
                    else d[key]
                    if key == "pci"
                    else LEVELS[d[key]]
                    if key == "difficulty"
                    else str(d[key])
                    if key == "innings"
                    else "ON"
                    if d[key]
                    else "OFF"
                )
                u.button(
                    s,
                    (162, 132 + 76 * i, 945, 64),
                    name,
                    i == self.selected,
                    end="<   " + value + "   >",
                )
            u.mid(
                s,
                "Master controls the full mix. Set a level to 0 to mute it."
                if self.page
                else "The pitch guide marks the ball’s destination. Local VS hides it for both players.",
                640,
                613,
                18,
                u.MUTED,
                "body",
            )
            footer += [
                ("TAB", "General" if self.page else "Audio & PCI"),
                ("W / S", "Navigate"),
                ("A / D", "Change"),
            ]
        elif self.mode == "PACKS":
            u.head(
                s,
                "PLAYER PACKS",
                str(d["credits"]) + " CREDITS    /    " + str(len(d["cards"])) + " OF 270 CARDS",
                "storm",
            )
            for j in range(3):
                x = 148 + j * 333
                idx = self.page * 3 + j
                if idx >= len(d["cards"]):
                    u.panel(s, (x, 166, 309, 370), u.NAVY, u.LINE)
                    u.icon(s, "cards", x + 155, 304, u.AQUA, 82)
                    u.mid(s, "OPEN A PACK", x + 155, 414, 29, u.WHITE, "display")
                    continue
                team, h = CARDS[d["cards"][idx]]
                rating = h["overall"]
                edge = u.GOLD if rating >= 90 else u.AQUA if rating >= 82 else u.MUTED
                u.panel(s, (x, 166, 309, 370), team["primary"], edge)
                u.slant(s, (x + 8, 175, 81, 69), edge)
                u.mid(s, rating, x + 47, 208, 42, u.INK, "display")
                u.right(s, h["position"], x + 278, 207, 28)
                u.emblem(s, team, x + 155, 288, 67)
                u.panel(s, (x + 10, 369, 289, 156), u.INK)
                u.mid(s, h["name"].upper(), x + 155, 405, 34, edge, "display", 268)
                u.mid(s, team["fullname"], x + 155, 446, 18, u.WHITE, "body", 267)
                u.mid(
                    s,
                    f"CON  {h['contact']}     POW  {h['power']}     SPD  {h['speed']}",
                    x + 155,
                    491,
                    19,
                )
            u.mid(
                s,
                self.msg
                or "Each credit unlocks three new hitters. Earn credits by finishing games.",
                640,
                586,
                21,
                u.AQUA,
                "body",
            )
            footer += [("ENTER", "Open pack"), ("A / D", "Browse collection")]
        else:
            u.head(s, "FRIEND CHALLENGE", "10 PITCHES    /    DISTANCE DERBY", "diamond")
            u.mid(s, "BEAT THEIR DISTANCE", 640, 215, 59, u.WHITE, "display")
            u.mid(
                s,
                "Start a round, then share your code so a friend gets the same 10 pitches.",
                640,
                283,
                22,
                u.MUTED,
                "body",
            )
            u.mid(
                s, "Only home runs count. Each foot adds one point.", 640, 319, 21, u.MUTED, "body"
            )
            code = self.code.ljust(8, "_")
            u.panel(s, (373, 366, 534, 126), u.NAVY, u.LINE)
            u.mid(s, code[:4] + " – " + code[4:], 640, 423, 64, u.GOLD)
            u.mid(
                s,
                self.msg
                or "Enter a friend's eight digits or leave this blank for a new challenge.",
                640,
                549,
                21,
                u.WHITE,
                "body",
            )
            footer += [("ENTER", "Play"), ("BACKSPACE", "Correct digit")]
        u.foot(s, footer)
