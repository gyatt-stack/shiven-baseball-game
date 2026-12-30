import pygame as p

from ui import style as u

LEVELS = ["ROOKIE", "VETERAN", "ALL-STAR", "LEGEND"]
LENGTHS = [1, 3, 5, 7, 9]


class DifficultyScreen:
    def __init__(self, game):
        self.game = game

    def handleevent(self, e):
        if e.type != p.KEYDOWN:
            return
        k = e.key
        d = self.game.gamedata
        d["difficulty"] = u.nav(k, d["difficulty"], 4)
        if k in u.LEFT + u.RIGHT:
            d["innings"] = LENGTHS[(LENGTHS.index(d["innings"]) + (1 if k in u.RIGHT else -1)) % 5]
        elif k in u.OK:
            if d["mode"] == "QUICK":
                self.game.profile.update(difficulty=d["difficulty"], innings=d["innings"])
                self.game.save()
            self.game.start()
        elif k in u.BACK:
            self.game.changescreen("teamselect")

    def update(self, dt):
        pass

    def draw(self, s):
        d = self.game.gamedata
        u.head(
            s, "GAME SETUP", d["userteam"]["abbr"] + "    @    " + d["cputeam"]["abbr"], "diamond"
        )
        for i, (level, label) in enumerate(
            zip(LEVELS, ["Long timing window", "Balanced", "Faster pitches", "Tight timing window"])
        ):
            u.button(
                s, (154, 156 + 81 * i, 596, 67), level, d["difficulty"] == i, end=label, size=30
            )
        u.panel(s, (774, 156, 375, 310), u.NAVY)
        u.mid(s, "INNINGS", 961, 214, 27, u.AQUA)
        u.mid(s, f"<    {d['innings']}    >", 961, 305, 89, u.WHITE, "display")
        u.mid(s, "Extra innings start with a runner on 2B.", 961, 413, 16, u.MUTED, "body")
        u.mid(
            s,
            "P1 bats first. P2 throws with the arrow keys and Enter."
            if d["mode"] == "VERSUS"
            else "You bat first. Switch to pitching after three outs.",
            640,
            538,
            22,
            u.WHITE,
            "body",
        )
        u.mid(s, "PLAY BALL", 640, 603, 49, u.FIRE, "display")
        u.foot(
            s, [("W / S", "Difficulty"), ("A / D", "Innings"), ("ENTER", "Start"), ("ESC", "Back")]
        )
