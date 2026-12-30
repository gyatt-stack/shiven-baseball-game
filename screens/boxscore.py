import pygame as p

from ui import style as u


class BoxScoreScreen:
    def __init__(self, game):
        self.game = game

    def reset(self, a):
        self.a = a
        self.tab = 0
        self.league = self.game.gamedata.get("return_to") == "league"

    def handleevent(self, e):
        if e.type != p.KEYDOWN:
            return
        if e.key in u.LEFT + u.RIGHT + (p.K_TAB,):
            self.tab = (self.tab + 1) % 2
        elif e.key == p.K_r and not self.league:
            self.game.start()
        elif e.key in u.OK + u.BACK:
            self.game.changescreen("league" if self.league else "mainmenu")

    def update(self, dt):
        pass

    def draw(self, s):
        a = self.a
        if a.solo:
            u.head(
                s,
                "DERBY RESULTS" if a.mode == "DERBY" else "FRIEND CHALLENGE",
                "+1 PACK CREDIT",
                "storm",
            )
            d = self.game.gamedata
            title = (
                "CHALLENGE WON"
                if a.mode == "CHALLENGE" and a.points > d["target"] > 0
                else "TOTAL DISTANCE"
            )
            u.mid(s, title, 640, 197, 33, u.AQUA)
            u.mid(s, f"{a.points:,} FT", 640, 307, 151, u.WHITE, "display")
            u.mid(
                s,
                f"{a.hr} HOME RUNS    /    LONGEST {a.longest} FT    /    BEST {self.game.profile['highscore']:,} FT",
                640,
                422,
                29,
                u.GOLD,
            )
            if a.mode == "CHALLENGE":
                u.mid(
                    s, f"YOUR CODE     {a.seed:04d}-{a.points:04d}", 640, 514, 45, u.FIRE, "display"
                )
                u.mid(
                    s,
                    f"Share this code so a friend can face the same pitches. Target was {d['target']} ft.",
                    640,
                    570,
                    20,
                    u.WHITE,
                    "body",
                )
        else:
            m = a.m
            win = int(m.runs[1] > m.runs[0])
            u.head(
                s,
                m.teams[win]["name"].upper() + " WIN",
                f"FINAL     /     +{a.reward} PACK CREDIT" + ("S" if a.reward == 2 else "")
                if a.reward
                else "FINAL    /    SIMULATED",
                "diamond",
            )
            u.panel(s, (53, 128, 1174, 148), u.NAVY)
            start = max(0, m.inning - 9)
            for j in range(start, m.inning):
                u.mid(s, j + 1, 425 + 63 * (j - start), 150, 18, u.MUTED)
            u.mid(s, "R", 1052, 150, 20, u.AQUA)
            u.mid(s, "H", 1162, 150, 20, u.AQUA)
            for i, t in enumerate(m.teams):
                y = 192 + 50 * i
                u.text(
                    s,
                    t["fullname"].upper(),
                    78,
                    y,
                    28,
                    u.GOLD if i == win else u.WHITE,
                    "display",
                    width=300,
                )
                for j in range(start, m.inning):
                    u.mid(
                        s,
                        m.lines[i][j] if j < len(m.lines[i]) else "X",
                        425 + 63 * (j - start),
                        y,
                        26,
                    )
                u.mid(s, m.runs[i], 1052, y, 32, u.AQUA)
                u.mid(s, m.hits[i], 1162, y, 26)
            u.panel(s, (53, 289, 1174, 349), u.NAVY)
            u.text(s, m.teams[self.tab]["abbr"] + "    /    BATTING", 80, 315, 22, u.AQUA)
            for j, key in enumerate(("AB", "R", "H", "2B", "3B", "HR", "RBI", "BB", "SO")):
                u.mid(s, key, 475 + j * 87, 315, 20, u.MUTED)
            for i, rec in enumerate(m.stats[self.tab]):
                y = 353 + 32 * i
                if i % 2:
                    u.panel(s, (70, y - 14, 1132, 31), u.PANEL)
                u.text(s, rec["position"], 85, y, 18, u.MUTED)
                u.text(s, rec["name"], 148, y, 19, u.WHITE, "body", width=246)
                for j, key in enumerate(
                    ("ab", "r", "h", "double", "triple", "hr", "rbi", "bb", "so")
                ):
                    u.mid(
                        s,
                        rec[key],
                        475 + j * 87,
                        y,
                        21,
                        u.GOLD if rec[key] and key in ("hr", "rbi") else u.WHITE,
                    )
        u.foot(
            s,
            [("ENTER", "Return to season" if self.league else "Main menu")]
            + ([] if a.solo else [("TAB", "Other lineup")])
            + ([] if self.league else [("R", "Play again")]),
        )
