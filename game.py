"""Run every scene on one fixed broadcast canvas with aspect-safe scaling."""

import signal

import pygame as p

from data.storage import SAVE, profile, try_save, valid_profile
from engine.audio import Audio
from screens.boxscore import BoxScoreScreen
from screens.careermode import CareerModeScreen
from screens.clubhouse import Clubhouse
from screens.difficulty import DifficultyScreen
from screens.league import LeagueScreen
from screens.mainmenu import MainMenuScreen
from screens.quickplay import QuickPlayScreen
from screens.teamselect import TeamSelectScreen
from settings import FPS, HEIGHT, TITLE, WIDTH
from ui.style import ART


class Game:
    def __init__(self):
        p.mixer.pre_init(44100, -16, 2, 512)
        p.init()
        self.running = True
        self.notice = ""
        self.notice_until = 0
        self.profile = profile(self.notify)
        self.audio = Audio(self.profile)
        self.fullscreen = self.profile["fullscreen"]
        self.createdisplay()
        self.screen = p.Surface((WIDTH, HEIGHT)).convert()
        p.display.set_caption(TITLE)
        p.display.set_icon(p.image.load_sized_svg(ART / "icons/ball-baseball.svg", (48, 48)))
        from ui.ballpark import warm_up

        warm_up()
        self.clock = p.time.Clock()
        self.gamedata = {}
        self.screens = {
            name: cls(self)
            for name, cls in (
                ("mainmenu", MainMenuScreen),
                ("teamselect", TeamSelectScreen),
                ("difficulty", DifficultyScreen),
                ("quickplay", QuickPlayScreen),
                ("boxscore", BoxScoreScreen),
                ("careermode", CareerModeScreen),
                ("clubhouse", Clubhouse),
                ("league", LeagueScreen),
            )
        }
        self.changescreen("mainmenu")

    def createdisplay(self):
        if self.fullscreen:
            self.window = p.display.set_mode((0, 0), p.FULLSCREEN)
        else:
            w, h = p.display.get_desktop_sizes()[0]
            scale = min(1, w / WIDTH, (h - 75) / HEIGHT)
            self.window = p.display.set_mode((int(WIDTH * scale), int(HEIGHT * scale)), p.RESIZABLE)

    def viewport(self):
        return p.Rect(0, 0, WIDTH, HEIGHT).fit(self.window.get_rect())

    def togglefullscreen(self):
        self.fullscreen = not self.fullscreen
        self.createdisplay()
        self.profile["fullscreen"] = self.fullscreen
        self.save()

    def notify(self, message):
        self.notice = message
        self.notice_until = p.time.get_ticks() + 5000

    def save(self):
        return try_save(SAVE / "profile.json", self.profile, valid_profile, self.notify)

    def sound(self, name, loop=False):
        self.audio.play(name, loops=-1 if loop else 0)

    def stopcrowd(self):
        self.audio.scene(False)

    def changescreen(self, name):
        self.currentscreenname = name
        self.currentscreen = self.screens[name]
        if name != "quickplay":
            self.audio.scene(False)

    def start(self):
        self.screens["quickplay"].resetgame()
        self.changescreen("quickplay")

    def handleevents(self):
        for e in p.event.get():
            if e.type == p.QUIT:
                if self.currentscreenname == "quickplay":
                    self.currentscreen.finish_league()
                self.running = False
                break
            if e.type == p.KEYDOWN and e.key == p.K_F11:
                self.togglefullscreen()
                continue
            if e.type == p.WINDOWFOCUSLOST and self.currentscreenname == "quickplay":
                self.currentscreen.gameplay.paused = True
            if (
                e.type == p.WINDOWFOCUSLOST
                and self.currentscreenname == "careermode"
                and self.currentscreen.stage == "GAME"
            ):
                self.currentscreen.session.paused = True
            if e.type in (p.MOUSEMOTION, p.MOUSEBUTTONDOWN):
                view = self.viewport()
                if not view.collidepoint(e.pos):
                    continue
                e.pos = (
                    (e.pos[0] - view.x) * WIDTH // view.width,
                    (e.pos[1] - view.y) * HEIGHT // view.height,
                )
            self.currentscreen.handleevent(e)

    def update(self, dt):
        self.currentscreen.update(min(0.075, dt))

    def draw(self):
        self.currentscreen.draw(self.screen)
        if self.notice and p.time.get_ticks() < self.notice_until:
            from ui import style as u

            u.panel(self.screen, (320, 611, 640, 48), u.INK, u.GOLD)
            u.mid(self.screen, self.notice, 640, 635, 21, u.GOLD, width=610)
        view = self.viewport()
        if view.size != self.screen.get_size():
            self.window.fill((3, 9, 17))
            if min(view.size) > 0:
                self.window.blit(p.transform.smoothscale(self.screen, view.size), view)
        else:
            self.window.blit(self.screen, view)
        p.display.flip()

    def run(self):
        # The handler only marks a request. Do not enter SDL or save files
        # while a signal might have interrupted an existing write.
        stop_requested = False

        def stop(*_):
            nonlocal stop_requested
            stop_requested = True

        previous = {}
        for name in ("SIGINT", "SIGTERM", "SIGHUP"):
            sig = getattr(signal, name, None)
            if sig is not None:
                previous[sig] = signal.signal(sig, stop)
        try:
            while self.running:
                dt = self.clock.tick(FPS) / 1000
                if stop_requested:
                    p.event.post(p.event.Event(p.QUIT))
                self.handleevents()
                if not self.running:
                    break
                self.update(dt)
                self.draw()
        finally:
            for sig, handler in previous.items():
                signal.signal(sig, handler)
            p.quit()
