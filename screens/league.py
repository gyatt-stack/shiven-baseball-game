"""League saves are independent for Seasons, Manager and Championship."""

import random

import pygame as p

from data import schedules as sched
from data.players import gethitters, getroster, getrotation
from data.storage import SAVE, read, try_save
from data.teams import getteam
from engine.rules import Match
from ui import style as u

# Minimal state needed to finish a suspended game. No deserialized
# objects or executable RNG state are loaded from a save.
LIMITS = {"length": 9, "inning": 1000, "side": 1, "outs": 2, "balls": 3, "strikes": 2}
PAIRS = {"order": 8, "runs": 10000, "pitch_counts": 10000, "pitcher_index": 100}


def snapshot(match):
    return {k: getattr(match, k) for k in LIMITS} | {
        k: getattr(match, k).copy() for k in (*PAIRS, "bases")
    }


def valid_snapshot(d):
    if not isinstance(d, dict) or set(d) != set(LIMITS) | set(PAIRS) | {"bases"}:
        return False
    for k, limit in LIMITS.items():
        if type(d[k]) is not int or not int(k in ("length", "inning")) <= d[k] <= limit:
            return False
    for k, limit in PAIRS.items():
        if (
            type(d[k]) is not list
            or len(d[k]) != 2
            or any(type(i) is not int or not 0 <= i <= limit for i in d[k])
        ):
            return False
    b = d["bases"]
    return (
        isinstance(b, list)
        and len(b) == 3
        and all(i is None or type(i) is int and 0 <= i <= 8 for i in b)
    )


def valid_run(d):
    if not set(sched.create("SEA")) <= d.keys() or d["club"] not in sched.CLUBS:
        return False
    if any(
        type(d[k]) is not int or d[k] not in range(n)
        for k, n in (("day", 163), ("starter", 5), ("round", 4))
    ):
        return False
    if any(
        type(d[k]) is not dict
        or set(d[k]) != set(sched.CLUBS)
        or any(type(v) is not int for v in d[k].values())
        for k in ("wins", "diff")
    ):
        return False
    if any(type(d[k]) is not list for k in ("history", "pools", "lineup")):
        return False
    if not all(isinstance(s, str) for s in d["history"] + [d["last"], d["finished"]]):
        return False
    for ids, limit in ((d["lineup"], 13), (d.get("positions", list(range(9))), 9)):
        if (
            not isinstance(ids, list)
            or len(ids) != 9
            or len(set(ids)) != 9
            or any(type(i) is not int or not 0 <= i < limit for i in ids)
        ):
            return False
    if "checkpoint" in d and not valid_snapshot(d["checkpoint"]):
        return False
    if d["day"] == 162:
        if len(d["pools"]) != 2:
            return False
        for pool in d["pools"]:
            if not isinstance(pool, list) or any(k not in sched.CLUBS for k in pool):
                return False
            if not d["finished"] and len(pool) != (6, 4, 2, 1)[d["round"]]:
                return False
        if not d["finished"] and not sched.opponent(d):
            return False
    return True


class LeagueScreen:
    def __init__(self, game):
        self.game = game

    def open(self, mode):
        self.mode = mode
        self.path = SAVE / (mode.lower() + ".json")
        self.state = read(self.path, {}, valid_run, self.game.notify)
        if self.state.pop("in_progress", False) and not self.state["finished"]:
            setup = self.setup()
            point = self.state.get("checkpoint")
            m = Match(
                setup["userteam"],
                setup["cputeam"],
                setup["innings"],
                rng=random.Random(f"{self.state['club']}:{len(self.state['history'])}:{point}"),
                lineups=setup["lineups"],
                starters=setup["starters"],
            )
            if point:
                for key in (*LIMITS, *PAIRS, "bases"):
                    setattr(m, key, point[key])
                m.pitcher_index = [
                    min(i, len(staff) - 1) for i, staff in zip(m.pitcher_index, m.staff)
                ]
                m.lines = [[0], [0]]
            m.sim()
            self.complete(m.runs)
            self.game.notify(f"Interrupted game finished by simulation   {m.runs[0]} – {m.runs[1]}")
        if not self.state and self.path.exists():
            self.game.notify("Unreadable league save. Original retained.")
        self.page = 0
        self.edit = False
        self.confirm = False
        self.picked = None
        self.bench_index = None
        self.index = 0
        if not self.state:
            self.game.screens["teamselect"].open(mode)
        else:
            self.game.changescreen("league")

    def new(self, team):
        self.state = sched.create(team["abbr"], self.mode == "CUP")
        self.persist()
        self.game.changescreen("league")

    def persist(self):
        return try_save(self.path, self.state, valid_run, self.game.notify)

    def roster(self):
        team = getroster(self.state["club"])
        return team["hitters"] + team["bench"]

    def reserves(self):
        return [i for i in range(len(self.roster())) if i not in self.state["lineup"]]

    def setup(self):
        d = self.state
        team = d["club"]
        other = sched.opponent(d)
        roster = [
            dict(self.roster()[i], position=gethitters(team)[pos]["position"])
            for i, pos in zip(d["lineup"], d.get("positions", range(9)))
        ]
        return dict(
            mode=self.mode,
            return_to="league",
            userteam=getteam(team),
            cputeam=getteam(other),
            lineups=[roster, gethitters(other)],
            starters=[d["starter"], len(d["history"]) % 5],
            innings=9 if self.mode == "MANAGER" else self.game.profile["innings"],
            difficulty=self.game.profile["difficulty"],
        )

    def checkpoint(self, match):
        point = snapshot(match)
        if self.state.get("checkpoint") != point:
            self.state.update(in_progress=True, checkpoint=point)
            self.persist()

    def complete(self, scores):
        self.state.pop("checkpoint", None)
        self.state.pop("in_progress", None)
        sched.play_day(self.state, scores)
        self.persist()

    def simulate(self, days):
        for _ in range(days):
            if self.state["finished"]:
                break
            setup = self.setup()
            m = Match(
                setup["userteam"],
                setup["cputeam"],
                setup["innings"],
                lineups=setup["lineups"],
                starters=setup["starters"],
            )
            m.sim()
            sched.play_day(self.state, m.runs)
            if self.state["day"] >= 162:
                break
        self.persist()

    def handleevent(self, e):
        if e.type != p.KEYDOWN:
            return
        k = e.key
        d = self.state
        if self.confirm:
            if k == p.K_y:
                self.confirm = False
                self.page = self.index = 0
                self.game.screens["teamselect"].open(self.mode)
            if k in u.BACK + (p.K_n,):
                self.confirm = False
            return
        if self.edit:
            if self.bench_index is not None:
                reserves = self.reserves()
                self.bench_index = u.nav(k, self.bench_index, len(reserves))
                if k in u.OK:
                    d["lineup"][self.index] = reserves[self.bench_index]
                    self.bench_index = None
                elif k in u.BACK + (p.K_b,):
                    self.bench_index = None
                return
            self.index = u.nav(k, self.index, 10)
            if k in u.BACK:
                self.edit = False
                self.picked = None
                self.persist()
            elif k == p.K_b and self.mode == "MANAGER" and self.index < 9:
                self.picked = None
                self.bench_index = 0
            elif self.index == 9 and k in u.OK + u.RIGHT + u.LEFT:
                d["starter"] = (d["starter"] + (-1 if k in u.LEFT else 1)) % 5
            elif k in u.OK:
                if self.picked is None:
                    self.picked = self.index
                else:
                    i, j = self.index, self.picked
                    for order in (d["lineup"], d.setdefault("positions", list(range(9)))):
                        order[i], order[j] = order[j], order[i]
                    self.picked = None
            return
        if k in u.BACK:
            self.game.changescreen("mainmenu")
        elif k == p.K_n:
            self.confirm = True
        elif k == p.K_TAB:
            self.page = (self.page + 1) % 3
        elif not d["finished"]:
            if k == p.K_l:
                self.edit = True
            elif k == p.K_m:
                self.simulate(1)
            elif k == p.K_w:
                self.simulate(7)
            elif k == p.K_f and d["day"] < 162:
                self.simulate(162 - d["day"])
            elif k in u.OK:
                self.game.gamedata = self.setup()
                self.game.start()

    def update(self, dt):
        pass

    def draw(self, s):
        d = self.state
        club = d["club"]
        t = getteam(club)
        play = d["day"] == 162
        stage = sched.ROUNDS[d["round"]] if play else f"GAME   {d['day'] + 1} / 162"
        u.head(
            s,
            {"CUP": "CHAMPIONSHIP", "SEASON": "SEASONS", "MANAGER": "MANAGER"}[self.mode],
            stage,
            "diamond",
        )
        u.panel(s, (45, 126, 501, 512), u.NAVY)
        u.emblem(s, t, 126, 213, 60)
        u.text(s, t["fullname"].upper(), 202, 193, 32, u.WHITE, "display", width=319)
        u.text(
            s,
            "KNOCKOUT" if d["cup"] else f"{d['wins'][club]} W    {d['day'] - d['wins'][club]} L",
            202,
            235,
            25,
            u.AQUA,
        )
        u.text(s, "LATEST", 77, 307, 18, u.MUTED)
        u.text(s, d["last"], 77, 341, 25, u.GOLD, width=445)
        if not d["finished"]:
            other = getteam(sched.opponent(d))
            u.text(s, "NEXT OPPONENT", 77, 395, 19, u.AQUA)
            u.text(s, other["fullname"].upper(), 77, 436, 36, u.WHITE, "display", width=434)
            u.text(
                s, "SP   " + getrotation(club)[d["starter"]]["name"], 77, 480, 20, u.MUTED, "body"
            )
            manager = self.mode == "MANAGER"
            u.button(
                s,
                (73, 545, 438, 60),
                "MANAGE GAME" if manager else "PLAY GAME",
                True,
                "ball-baseball",
                "9 INN." if manager else str(self.game.profile["innings"]) + " INN.",
            )
        else:
            u.mid(s, d["finished"], 298, 432, 39, u.GOLD, "display", 423)
            u.mid(s, "Press N to start again", 298, 526, 21)
        u.panel(s, (566, 126, 665, 512), u.NAVY)
        if self.edit:
            u.text(s, "BATTING ORDER", 594, 160, 26, u.AQUA)
            for i, idx in enumerate(d["lineup"]):
                h = self.roster()[idx]
                pos = gethitters(club)[d.get("positions", range(9))[i]]["position"]
                u.button(
                    s,
                    (590, 191 + i * 39, 613, 35),
                    f"{i + 1}   {pos}     {h['name'].upper()}",
                    i == self.index,
                    end="SWAPPING"
                    if self.picked == i
                    else f"CON  {h['contact']}      POW  {h['power']}",
                    size=21,
                )
            u.button(
                s,
                (590, 555, 613, 53),
                "STARTER",
                self.index == 9,
                end=getrotation(club)[d["starter"]]["name"],
            )
            if self.bench_index is not None:
                choices = []
                for idx in self.reserves():
                    h = self.roster()[idx]
                    choices.append(
                        f"{h['name']}    /    CON {h['contact']}    POW {h['power']}    SPD {h['speed']}"
                    )
                current = self.roster()[d["lineup"][self.index]]
                u.board(
                    s,
                    "BENCH",
                    "Replace " + current["name"] + " in slot " + str(self.index + 1),
                    choices,
                    self.bench_index,
                )
                u.foot(
                    s, [("W / S", "Browse reserves"), ("ENTER", "Substitute"), ("ESC", "Cancel")]
                )
            else:
                u.foot(
                    s,
                    [("W / S", "Player"), ("ENTER", "Pick / swap"), ("A / D", "Starter")]
                    + ([("B", "Bench")] if self.mode == "MANAGER" else [])
                    + [("ESC", "Save lineup")],
                )
            return
        if self.page == 2:
            u.text(s, "RECENT GAMES", 597, 163, 26, u.AQUA)
            for i, row in enumerate(d["history"][-12:][::-1]):
                u.text(s, row, 610, 212 + i * 34, 21)
        elif play:
            u.text(
                s, "PLAYOFF FIELD   /   " + sched.LEAGUES[self.page].upper(), 596, 163, 25, u.AQUA
            )
            for i, k in enumerate(d["pools"][self.page]):
                u.text(
                    s,
                    getteam(k)["fullname"],
                    603,
                    223 + i * 57,
                    24,
                    u.GOLD if k == club else u.WHITE,
                )
            u.text(
                s,
                "Single elimination    •    Top two seeds get a bye",
                600,
                591,
                18,
                u.MUTED,
                "body",
            )
        else:
            league = sched.LEAGUES[self.page]
            u.text(s, league.upper(), 598, 153, 24, u.AQUA)
            u.right(s, "W           L          +/-", 1192, 154, 19, u.MUTED)
            for i, k in enumerate(sched.rank(d, league)):
                y = 191 + 29 * i
                col = u.GOLD if k == club else u.WHITE
                if i % 2:
                    u.panel(s, (581, y - 13, 638, 28), u.PANEL)
                u.text(s, str(i + 1).zfill(2), 598, y, 18, u.MUTED)
                u.text(s, getteam(k)["fullname"], 644, y, 19, col, "body", width=318)
                for j, num in enumerate((d["wins"][k], d["day"] - d["wins"][k], d["diff"][k])):
                    u.right(s, num, 1040 + j * 78, y, 20, col)
        keys = [("TAB", "Views"), ("N", "New"), ("ESC", "Back")]
        if not d["finished"]:
            keys = (
                [
                    ("ENTER", "Manage" if self.mode == "MANAGER" else "Play"),
                    ("L", "Lineup"),
                    ("M", "Sim"),
                ]
                + ([] if play else [("W", "Week"), ("F", "To playoffs")])
                + keys
            )
        u.foot(s, keys)
        if self.confirm:
            u.board(
                s,
                "NEW RUN?",
                "Choosing a new club will replace this mode’s saved run.",
                ["N   KEEP RUN", "Y   CHOOSE CLUB"],
                0,
            )
