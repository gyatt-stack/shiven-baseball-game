"""
Safe commentary manager for Diamond Dynasty Legends.
"""

from pathlib import Path
import random
import sys

import pygame


class CommentaryManager:
    def __init__(
        self,
        root="assets/audio/commentary",
        enabled=True,
        volume=0.85,
    ):
        self.root = Path(root)
        self.enabled = enabled
        self.volume = max(0.0, min(1.0, volume))
        self.lines = {}
        self.last_line = {}
        self.channel = None
        self.audio_ready = False
        self.audio_error = None

        self.reload()
        self._setup_audio()

    def _setup_audio(self):
        if not pygame.get_init():
            try:
                pygame.init()
            except pygame.error as exc:
                self.audio_error = str(exc)
                return

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            self.channel = pygame.mixer.Channel(3)
            self.channel.set_volume(self.volume)
            self.audio_ready = True
        except pygame.error as exc:
            self.audio_error = str(exc)
            self.channel = None
            self.audio_ready = False

    def reload(self):
        self.lines = {}

        if not self.root.exists():
            return

        for textfile in self.root.rglob("lines.txt"):
            category = textfile.parent.name.lower()

            try:
                values = [
                    line.strip()
                    for line in textfile.read_text(
                        encoding="utf-8"
                    ).splitlines()
                    if line.strip()
                ]
            except OSError:
                values = []

            if values:
                self.lines[category] = values

    def get_line(self, category):
        category = category.lower()
        choices = self.lines.get(category, [])

        if not choices:
            return ""

        previous = self.last_line.get(category)

        available = [
            line
            for line in choices
            if line != previous
        ]

        if not available:
            available = choices

        line = random.choice(available)
        self.last_line[category] = line
        return line

    def audio_files(self, category):
        folder = self.root / category.lower()

        if not folder.exists():
            return []

        return (
            list(folder.glob("*.wav"))
            + list(folder.glob("*.ogg"))
        )

    def play(self, category):
        subtitle = self.get_line(category)

        if not self.enabled:
            return subtitle

        files = self.audio_files(category)

        if not files:
            if self.audio_error is None:
                print(f"[commentary] No audio files found for category '{category}'")
            return subtitle

        if not self.audio_ready or self.channel is None:
            if self.audio_error is not None:
                print(f"[commentary] Audio unavailable for '{category}': {self.audio_error}")
            return subtitle

        try:
            sound = pygame.mixer.Sound(str(random.choice(files)))
            sound.set_volume(self.volume)
            self.channel.play(sound)
        except pygame.error as exc:
            print(f"[commentary] Failed to play '{category}': {exc}")

        return subtitle

    def stop(self):
        if self.channel is not None:
            self.channel.stop()

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, volume))

        if self.channel is not None:
            self.channel.set_volume(self.volume)

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
