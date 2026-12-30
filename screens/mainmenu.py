import pygame as p

from ui import style as ui

MODES = [
    ("QUICK PLAY", "ball-baseball", "QUICK"),
    ("CAREER", "star", "CAREER"),
    ("SEASONS", "calendar-event", "SEASON"),
    ("CHAMPIONSHIP", "trophy", "CUP"),
    ("HOME RUN DERBY", "bolt", "DERBY"),
    ("PRACTICE", "target-arrow", "PRACTICE"),
    ("MANAGER", "chart-bar", "MANAGER"),
    ("PLAYER PACKS", "cards", "PACKS"),
    ("LOCAL VS", "device-gamepad-2", "VERSUS"),
    ("FRIEND CHALLENGE", "users-group", "CHALLENGE"),
    ("SETTINGS", "settings", "SETTINGS"),
    ("EXIT", "logout", "EXIT"),
]


class MainMenuScreen:
    def __init__(self, game):
        self.game = game
        self.selected = 0
        self.time = 0
        self.rects = [
            p.Rect(48 + 275 * (i % 2) - 6 * (i // 2), 284 + 55 * (i // 2), 269, 48)
            for i in range(len(MODES))
        ]

    def update(self, dt):
        self.time += dt

    def activate(self):
        mode = MODES[self.selected][2]
        self.game.sound("menu_select")
        if mode == "EXIT":
            self.game.running = False
        elif mode == "CAREER":
            self.game.screens["careermode"].refresh_slots()
            self.game.changescreen("careermode")
        elif mode in ("PACKS", "SETTINGS", "CHALLENGE"):
            self.game.screens["clubhouse"].open(mode)
        elif mode in ("MANAGER", "SEASON", "CUP"):
            self.game.screens["league"].open(mode)
        else:
            self.game.screens["teamselect"].open(mode)

    def handleevent(self, e):
        old = self.selected
        if e.type == p.KEYDOWN:
            if e.key in ui.DOWN:
                self.selected = (self.selected + 2) % len(MODES)
            elif e.key in ui.UP:
                self.selected = (self.selected - 2) % len(MODES)
            elif e.key in ui.LEFT + ui.RIGHT + (p.K_TAB,):
                self.selected ^= 1
            elif e.key in ui.OK:
                self.activate()
            elif e.key == p.K_ESCAPE:
                self.selected = len(MODES) - 1
        if e.type in (p.MOUSEMOTION, p.MOUSEBUTTONDOWN):
            for i, r in enumerate(self.rects):
                if r.collidepoint(e.pos):
                    self.selected = i
                    if e.type == p.MOUSEBUTTONDOWN and e.button == 1:
                        self.activate()
        if old != self.selected:
            self.game.sound("menu_move")

    def draw(self, s):
        s.blit(ui.art("storm"), (0, 0))
        ui.icon(s, "ball-baseball", 75, 49, ui.AQUA, 33)
        ui.text(s, "SEATTLE    /    DRAGON HARBOR PARK", 104, 48, 20, ui.AQUA)
        ui.text(s, "DIAMOND DYNASTY", 52, 111, 83, ui.WHITE, "display", width=560)
        ui.text(s, "LEGENDS", 40, 195, 135, ui.FIRE, "display", width=537)
        for i, (name, icon, _) in enumerate(MODES):
            r = self.rects[i].copy()
            if i == self.selected:
                r.x += 5
                ui.slant(s, r.move(-5, 4), ui.INK)
            ui.button(s, r, name, i == self.selected, icon, size=23)
        ui.slant(s, (896, 539, 384, 76), ui.INK)
        ui.slant(s, (893, 539, 18, 76), ui.AQUA)
        ui.text(s, "SHIVEN STORM", 923, 566, 39, ui.WHITE, "display")
        ui.text(s, "18    /    CF     •     SEATTLE SEA DRAGONS", 922, 598, 18, ui.AQUA)
        ui.right(s, "99", 1253, 574, 59, ui.GOLD, "display")
        ui.foot(s, [("WASD", "Navigate"), ("ENTER", "Select"), ("F11", "Fullscreen")])
        wins, losses = self.game.profile["record"]
        ui.right(
            s,
            f"{wins} W   {losses} L         /         {self.game.profile['credits']} PACK CREDITS",
            1236,
            690,
            21,
            ui.GOLD,
        )
