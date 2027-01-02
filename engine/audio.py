"""One mixer for all modes. Scenes own loops and game events own one-shots."""

from io import BytesIO
from pathlib import Path

import pygame as p

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "audio" / "generated"
LEVELS = dict(master=80, music=40, effects=90, crowd=55, announcements=70)
CHANNELS = ("music", "crowd", "crowd", "announcements", "effects", "effects", "effects", "effects")
ROUTES = {
    "walkup": (0, 0.72),
    "crowd": (1, 0.35),
    "cheer": (2, 0.74),
    "roar": (2, 0.74),
    "menu_move": (4, 0.36),
    "menu_select": (4, 0.36),
    "whoosh": (5, 0.38),
    "glove_pop": (6, 0.70),
}


class Audio:
    def __init__(self, profile, directory=ASSETS):
        self.profile = profile
        self.sounds = {}
        self.channels = []
        self.gains = [1.0] * len(CHANNELS)
        self.bed = None
        try:
            if not p.mixer.get_init():
                return
            p.mixer.set_num_channels(len(CHANNELS))
            self.channels = [p.mixer.Channel(i) for i in range(len(CHANNELS))]
            for channel in self.channels:
                channel.stop()
            for path in directory.iterdir():
                if path.suffix in (".wav", ".ogg"):
                    try:
                        # A failed SDL decode can leave a file locked on Windows.
                        # Close the OS handle before passing encoded data to the mixer.
                        with BytesIO(path.read_bytes()) as stream:
                            self.sounds[path.stem] = p.mixer.Sound(file=stream)
                    except (p.error, OSError):
                        continue
        except (p.error, OSError):
            self.channels = []

    def volume(self, i):
        d = self.profile
        return min(1.0, self.gains[i] * d["master"] * d[CHANNELS[i]] / 10000) if d["sound"] else 0

    def refresh(self):
        try:
            for i, ch in enumerate(self.channels):
                ch.set_volume(self.volume(i))
        except p.error:
            self.channels = []

    def play(self, name, volume=None, loops=0):
        if not self.channels or name not in self.sounds:
            return False
        index, gain = (3, 0.65) if name.endswith("_call") else ROUTES.get(name, (7, 0.94))
        self.gains[index] = gain if volume is None else volume
        level = self.volume(index)
        if not level and not loops:
            return False
        try:
            channel = self.channels[index]
            # SDL_mixer can ignore fadeout on a channel still fading in at zero.
            # Keep loop entry immediate so a fast scene change cannot strand it.
            channel.set_volume(level)
            channel.play(self.sounds[name], loops=loops)
            return True
        except p.error:
            self.channels = []
            return False

    def scene(self, field, venue="lights"):
        if not self.channels:
            return
        new = "crowd" if field else "walkup"
        if self.bed == (new, venue):
            return
        if self.bed:
            old = self.sounds.get(self.bed[0])
            if old:
                try:
                    if self.profile["sound"]:
                        old.fadeout(180)
                    else:
                        old.stop()
                except p.error:
                    self.channels = []
                    return
        if field:
            self.play(
                new, {"school": 0.08, "college": 0.20, "minors": 0.26}.get(venue, 0.38), loops=-1
            )
        else:
            self.play(new, loops=-1)
        self.bed = (new, venue)

    def impact(self, quality):
        sound = "tap" if quality < 0.52 else "line_drive" if quality < 0.88 else "bat_crack"
        self.play(sound, 0.52 if sound == "tap" else 0.92)

    def react(self, result, dramatic=False, playoffs=False):
        intensity = {
            "SINGLE": 0.37,
            "DOUBLE": 0.64,
            "TRIPLE": 0.83,
            "HOME RUN": 1.0,
            "STRIKEOUT": 0.51,
        }.get(result, 0.15)
        if dramatic:
            intensity = 1.0
        self.play(
            "roar" if dramatic or result in ("TRIPLE", "HOME RUN") else "cheer",
            min(1.0, intensity * (1.32 if playoffs else 1)),
        )
