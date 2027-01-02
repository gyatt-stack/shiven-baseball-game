"""Live play with explicit pause, sim and exit actions."""

import pygame as p

from engine.gameplay import Gameplay
from engine.manager import Manager
from ui import style as ui


class QuickPlayScreen:
    def __init__(self, game):
        self.game = game
        self.gameplay = None

    def resetgame(self):
        self.gameplay = (
            Manager(self.game) if self.game.gamedata["mode"] == "MANAGER" else Gameplay(self.game)
        )
        self.game.audio.scene(True)

    def finish_league(self):
        a = self.gameplay
        if not a or self.game.gamedata.get("return_to") != "league" or a.recorded:
            return
        if not a.m.done:
            a.m.sim()
        self.game.screens["league"].complete(a.m.runs)
        a.recorded = True

    def leave(self):
        self.game.stopcrowd()
        self.game.changescreen(self.game.gamedata.get("return_to", "teamselect"))

    def actions(self):
        a = self.gameplay
        if a.m.done or (a.mode in ("CHALLENGE", "DERBY") and a.count >= 10):
            return ["RESUME", "VIEW RESULTS"]
        if a.solo:
            return ["RESUME", "RESTART DRILL", "EXIT"]
        options = ["RESUME", "SIM HALF INNING", "SIM TO FINAL"]
        if a.m.side == 1 and not a.two and a.mode != "MANAGER" and a.state == "READY":
            options += ["CALL BULLPEN"]
        return options + (
            ["SIM & EXIT • RESULT COUNTS"]
            if self.game.gamedata.get("return_to") == "league"
            else ["EXIT GAME"]
        )

    def handleevent(self, e):
        a = self.gameplay
        if not a or a.done:
            return
        if e.type in (p.MOUSEMOTION, p.MOUSEBUTTONDOWN):
            if a.paused:
                if not a.menu_click(e, len(self.actions())):
                    return
                e = p.event.Event(p.KEYDOWN, key=p.K_RETURN)
            else:
                if a.mode != "MANAGER":
                    a.pointer(e)
                return
        if e.type != p.KEYDOWN:
            return
        k = e.key
        if k in (p.K_ESCAPE, p.K_p):
            a.paused = not a.paused
            a.choice = 0
            return
        if a.paused:
            opts = self.actions()
            a.choice = ui.nav(k, a.choice, len(opts))
            if k in ui.OK:
                a.paused = False
                choice = opts[a.choice]
                if choice.startswith("SIM & EXIT"):
                    self.finish_league()
                    self.leave()
                elif choice.startswith("EXIT"):
                    self.leave()
                elif choice == "VIEW RESULTS":
                    a.done = True
                elif choice == "RESTART DRILL":
                    self.game.stopcrowd()
                    self.resetgame()
                elif choice.startswith("SIM"):
                    a.simmed = True
                    a.m.sim(half=choice == "SIM HALF INNING")
                    a.done = a.m.done
                    if not a.done:
                        a.reset()
                        if a.mode == "MANAGER":
                            a.plan = 0
                            a.hint = "Half inning simulated."
                elif choice == "CALL BULLPEN" and a.m.relieve(0):
                    a.reset()
            return
        if k == p.K_m and not a.solo and not a.m.done:
            a.paused = True
            a.choice = 2
        elif a.mode == "MANAGER":
            if k in ui.OK:
                a.act()
            elif not a.m.done:
                a.plan = ui.nav(k, a.plan, len(a.options()))
        elif k == p.K_1 and a.state == "DEFENSE":
            a.fly.throw_first()
        elif k == p.K_b and a.can_steal:
            a.steal()
        elif k == p.K_r and a.state == "RESULT" and a.replay and a.exit_velocity:
            a.state = "REPLAY"
            a.clock = 0
        elif k == p.K_TAB and a.mode == "PRACTICE":
            a.practice_pitch = not a.practice_pitch
            a.reset()
        elif p.K_1 <= k <= p.K_4 and a.state == "READY" and (a.pitching or a.mode == "PRACTICE"):
            a.kind = k - p.K_1
        elif k in ui.OK or k in (p.K_x, p.K_c):
            if a.two and a.state in ("READY", "WINDUP") and k != p.K_RETURN:
                return
            if a.two and a.state == "PITCH" and k == p.K_RETURN:
                return
            if k in ui.OK or a.state == "PITCH":
                a.act(power=k == p.K_x, protect=k == p.K_c)

    def update(self, dt):
        a = self.gameplay
        if not a:
            return
        a.update(dt)
        if self.game.gamedata.get("return_to") == "league" and not a.done and not a.recorded:
            league = self.game.screens["league"]
            if a.m.done:
                self.finish_league()
            elif a.pitch or a.m.history or sum(a.m.total_pitches):
                league.checkpoint(a.m)
        if a.done:
            self.game.stopcrowd()
            profile = self.game.profile
            if a.solo:
                profile["best"] = max(profile["best"], a.hr)
                profile["highscore"] = max(profile["highscore"], a.points)
                profile["credits"] += 1
            else:
                won = a.m.runs[0] > a.m.runs[1]
                played = not a.simmed and (a.count > 0 or a.managed)
                if not a.two and played:
                    profile["record"][int(not won)] += 1
                a.reward = 1 + int(won) if played else 0
                profile["credits"] += a.reward
                self.finish_league()
            self.game.save()
            self.game.screens["boxscore"].reset(a)
            self.game.changescreen("boxscore")

    def draw(self, s):
        a = self.gameplay
        a.draw(s)
        if a.paused:
            ui.board(
                s, "TIME OUT", "Choose an action    /    Esc to resume", self.actions(), a.choice
            )
