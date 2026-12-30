"""Diamond Dynasty Legends - Career Mode major presentation update.

Original Pygame career experience with:
- Three career slots
- Editable player identity, role and archetype
- High-school coach conversation and schedule
- Player-Lock batting, pitching, fielding and baserunning
- Ball-in-play camera so hits remain visible
- CPU fielders that run to the baseball
- Starting-pitcher rotation logic
- Modern original baseball broadcast presentation
- Original generated sound effects when installed by the updater
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import copy
import json
import math
import random

import pygame


# -----------------------------------------------------------------------------
# Palette
# -----------------------------------------------------------------------------
INK = (2, 8, 18)
NAVY = (4, 15, 34)
NAVY_2 = (8, 27, 52)
PANEL = (8, 30, 57)
PANEL_2 = (13, 44, 78)
SEA = (14, 112, 112)
SEA_DARK = (8, 72, 79)
BLUE = (28, 106, 196)
CYAN = (35, 203, 205)
GOLD = (246, 190, 43)
WHITE = (245, 247, 250)
GRAY = (174, 188, 205)
RED = (210, 63, 67)
GREEN = (37, 118, 61)
GREEN_2 = (45, 136, 70)
GREEN_3 = (30, 102, 55)
DIRT = (163, 108, 67)
DIRT_LIGHT = (192, 137, 91)
SKY_TOP = (19, 27, 55)
SKY_BOTTOM = (171, 92, 75)

SAVE_DIR = Path("saves")
LEGACY_SAVE = SAVE_DIR / "career.json"
SLOT_PATHS = [SAVE_DIR / f"career_slot_{i}.json" for i in range(1, 4)]
AUDIO_DIR = Path("assets") / "audio" / "generated"

REGULAR_GAME_NAMES = [
    "Season Opener",
    "Rivalry Night",
    "Scout Showcase",
    "State Championship",
]
QUALIFIER_GAME_NAMES = [
    "Diamond 1250 Qualifier - Game 1",
    "Diamond 1250 Qualifier - Game 2",
]
DIAMOND_1250_ROUNDS = [
    "Opening Round", "Round of 512", "Round of 256", "Round of 128",
    "Round of 64", "Round of 32", "Sweet 16", "Elite 8",
    "Final Four", "National Championship",
]

ROLE_OPTIONS = [
    ("POSITION PLAYER", "CF", "2B", "CONTACT MACHINE"),
    ("STARTING PITCHER", "SP", "CF", "ACE PITCHER"),
    ("TWO-WAY PLAYER", "CF", "SP", "TWO-WAY SUPERSTAR"),
]

ARCHETYPES = {
    "POWER SLUGGER": {"CON": 70, "POW": 88, "SPD": 58, "FLD": 67, "ARM": 78, "VEL": 55, "CTL": 55},
    "CONTACT MACHINE": {"CON": 88, "POW": 69, "SPD": 72, "FLD": 75, "ARM": 70, "VEL": 50, "CTL": 55},
    "SPEED DEMON": {"CON": 76, "POW": 58, "SPD": 92, "FLD": 80, "ARM": 68, "VEL": 50, "CTL": 50},
    "DEFENSIVE WIZARD": {"CON": 69, "POW": 62, "SPD": 80, "FLD": 94, "ARM": 87, "VEL": 55, "CTL": 55},
    "ACE PITCHER": {"CON": 48, "POW": 45, "SPD": 62, "FLD": 72, "ARM": 90, "VEL": 92, "CTL": 78},
    "CONTROL PITCHER": {"CON": 50, "POW": 45, "SPD": 60, "FLD": 73, "ARM": 82, "VEL": 80, "CTL": 94},
    "TWO-WAY SUPERSTAR": {"CON": 78, "POW": 80, "SPD": 78, "FLD": 80, "ARM": 88, "VEL": 88, "CTL": 78},
}

PRACTICE_OPTIONS = [
    ("BATTING CAGE", "Timing, Contact and Power", 15, 35),
    ("FIELDING DRILLS", "Reaction, Routes and Arm Accuracy", 15, 35),
    ("BASERUNNING", "Speed, Reads and Stealing", 12, 30),
    ("BULLPEN SESSION", "Velocity, Control and Stamina", 18, 40),
    ("WEIGHT ROOM", "Power, Arm Strength and Durability", 18, 40),
    ("FILM STUDY", "Vision, Awareness and Clutch", 8, 25),
    ("RECOVERY", "Restore 30 Energy", -30, 10),
    ("BACK", "Return to the Career Hub", 0, 0),
]

DEFENSIVE_SPOTS = {
    "P": (0.50, 0.61),
    "C": (0.50, 0.86),
    "1B": (0.66, 0.67),
    "2B": (0.60, 0.52),
    "SS": (0.40, 0.52),
    "3B": (0.34, 0.67),
    "LF": (0.27, 0.29),
    "CF": (0.50, 0.20),
    "RF": (0.73, 0.29),
}


class CareerAudio:
    """Small safe sound manager. Missing files never crash Career Mode."""

    def __init__(self) -> None:
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            for name in (
                "menu_move", "menu_select", "bat_crack", "glove_pop", "crowd", "cheer", "whoosh",
                "strike_call", "ball_call", "out_call", "safe_call",
                "strike_three_call", "walk_call", "home_run_call",
            ):
                path = AUDIO_DIR / f"{name}.wav"
                if path.exists():
                    self.sounds[name] = pygame.mixer.Sound(str(path))
            if "crowd" in self.sounds:
                self.sounds["crowd"].set_volume(0.18)
            for name in ("menu_move", "menu_select"):
                if name in self.sounds:
                    self.sounds[name].set_volume(0.35)
        except pygame.error:
            self.sounds = {}

    def play(self, name: str, volume: float | None = None, loops: int = 0) -> None:
        sound = self.sounds.get(name)
        if sound is None:
            return
        if volume is not None:
            sound.set_volume(max(0.0, min(1.0, volume)))
        try:
            sound.play(loops=loops)
        except pygame.error:
            pass

    def stop(self, name: str) -> None:
        sound = self.sounds.get(name)
        if sound is None:
            return
        try:
            sound.stop()
        except pygame.error:
            pass


class CareerModeScreen:
    def __init__(self, game: Any):
        self.game = game
        self.audio = CareerAudio()

        self.stage = "SLOT_SELECT"
        self.selected = 0
        self.slot_index: int | None = None
        self.career = self.default_career()
        self.current_message = ""
        self.last_result: dict[str, Any] = {}
        self.confirm_delete = False

        self.titlefont = pygame.font.SysFont("arialblack", 42, bold=True)
        self.bigfont = pygame.font.SysFont("arialblack", 31, bold=True)
        self.headerfont = pygame.font.SysFont("arialblack", 23, bold=True)
        self.normalfont = pygame.font.SysFont("arial", 18, bold=True)
        self.smallfont = pygame.font.SysFont("arial", 14, bold=True)
        self.tinyfont = pygame.font.SysFont("arial", 12, bold=True)

        self.slot_data: list[dict[str, Any] | None] = [None, None, None]

        self.create_fields = [
            "FIRST NAME",
            "LAST NAME",
            "JERSEY NUMBER",
            "ROLE",
            "ARCHETYPE",
            "START CAREER",
            "BACK",
        ]
        self.create_selected = 0
        self.name_editing = False
        self.name_buffer = ""
        self.role_index = 2
        self.archetype_names = list(ARCHETYPES)
        self.archetype_index = self.archetype_names.index("TWO-WAY SUPERSTAR")

        self.hub_options = [
            "PLAY NEXT GAME",
            "PRACTICE",
            "PHONE",
            "STATS",
            "SCHEDULE",
            "SAVE",
            "EXIT TO CAREER SLOTS",
        ]
        self.practice_selected = 0

        # Game state.
        self.game_moments: list[dict[str, Any]] = []
        self.moment_index = 0
        self.moment_state = "READY"
        self.pitch_progress = 0.0
        self.pitch_speed = 0.54
        self.swing_started = False
        self.swing_timer = 0.0
        self.pci = pygame.Vector2(0, 0)
        self.pitch_aim = pygame.Vector2(0, 0)
        self.pitch_count = 0
        self.current_pitch_location = pygame.Vector2(0, 0)
        self.bat_balls = 0
        self.bat_strikes = 0
        self.full_game_pitching = False
        self.full_inning = 1
        self.full_outs = 0
        self.full_balls = 0
        self.full_strikes = 0
        self.full_us = 0
        self.full_them = 0

        # Ball-in-play state.
        self.bip_time = 0.0
        self.bip_duration = 1.8
        self.bip_start = pygame.Vector2(0.50, 0.86)
        self.bip_target = pygame.Vector2(0.50, 0.25)
        self.bip_ball = self.bip_start.copy()
        self.bip_height = 0.0
        self.bip_result = ""
        self.bip_hit_type = "SINGLE"
        self.cpu_fielders: dict[str, pygame.Vector2] = {}
        self.cpu_targets: dict[str, pygame.Vector2] = {}
        self.runner_progress = 0.0
        self.runner_bases = 1

        # Fielding state.
        self.user_field_position = "CF"
        self.user_field = pygame.Vector2(*DEFENSIVE_SPOTS["CF"])
        self.field_ball = pygame.Vector2(0.50, 0.86)
        self.field_target = pygame.Vector2(0.50, 0.32)
        self.field_time = 0.0
        self.field_duration = 2.2
        self.field_height = 0.0
        self.fielders: dict[str, pygame.Vector2] = {}
        self.field_catch_attempted = False

        # Visual animation.
        self.anim_time = 0.0
        self.flash = 0.0

        self.import_legacy_save()
        self.refresh_slots()

    # ------------------------------------------------------------------
    # Saves
    # ------------------------------------------------------------------
    def default_career(self) -> dict[str, Any]:
        return {
            "save_version": 3,
            "first_name": "Shiven",
            "last_name": "Storm",
            "number": 18,
            "role": "TWO-WAY PLAYER",
            "position": "CF",
            "secondary": "SP",
            "archetype": "TWO-WAY SUPERSTAR",
            "school": "Redmond Ridge Ravens",
            "career_stage": "HIGH SCHOOL",
            "career_phase": "REGULAR",
            "season_game": 1,
            "diamond_round": 0,
            "qualified_for_diamond1250": False,
            "record_wins": 0,
            "record_losses": 0,
            "tokens": 0,
            "xp": 0,
            "coach_trust": 50,
            "fans": 100,
            "energy": 100,
            "draft_stock": 50,
            "college_interest": 10,
            "notifications": [
                "Coach Marcus Reed wants to meet before your first game.",
                "Your first high-school season starts this week.",
            ],
            "stats": {
                "games": 0,
                "ab": 0,
                "hits": 0,
                "hr": 0,
                "rbi": 0,
                "runs": 0,
                "doubles": 0,
                "triples": 0,
                "sb": 0,
                "bb": 0,
                "avg": 0.0,
                "pitching_appearances": 0,
                "strikeouts": 0,
                "innings_pitched": 0.0,
            },
            "intro_seen": False,
            "practice_used": False,
            "last_stage": "INTRO",
            "relationship_coach": 50,
            "relationship_teammates": 50,
        }

    def merge_defaults(self, data: dict[str, Any]) -> dict[str, Any]:
        merged = copy.deepcopy(self.default_career())
        for key, value in data.items():
            if key == "stats" and isinstance(value, dict):
                merged["stats"].update(value)
            else:
                merged[key] = value
        return merged

    def import_legacy_save(self) -> None:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        if not LEGACY_SAVE.exists() or SLOT_PATHS[0].exists():
            return
        try:
            old = json.loads(LEGACY_SAVE.read_text(encoding="utf-8"))
            SLOT_PATHS[0].write_text(json.dumps(self.merge_defaults(old), indent=2), encoding="utf-8")
        except Exception as error:
            print("Legacy career import skipped:", error)

    def refresh_slots(self) -> None:
        self.slot_data = []
        for path in SLOT_PATHS:
            if not path.exists():
                self.slot_data.append(None)
                continue
            try:
                self.slot_data.append(self.merge_defaults(json.loads(path.read_text(encoding="utf-8"))))
            except Exception:
                self.slot_data.append(None)

    def save(self) -> None:
        if self.slot_index is None:
            return
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        if self.stage not in {"SLOT_SELECT", "CREATE", "GAME"}:
            self.career["last_stage"] = self.stage
        SLOT_PATHS[self.slot_index].write_text(json.dumps(self.career, indent=2), encoding="utf-8")
        self.refresh_slots()

    def load_slot(self, index: int) -> None:
        data = self.slot_data[index]
        if data is None:
            return
        self.slot_index = index
        self.career = self.merge_defaults(data)
        self.stage = "INTRO" if not self.career.get("intro_seen") else "HUB"
        self.selected = 0
        self.current_message = ""

    def begin_new_career(self, index: int) -> None:
        self.slot_index = index
        self.career = self.default_career()
        self.create_selected = 0
        self.role_index = 2
        self.archetype_index = self.archetype_names.index("TWO-WAY SUPERSTAR")
        self.stage = "CREATE"
        self.current_message = ""

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    def handleevent(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        handlers = {
            "SLOT_SELECT": self.handle_slot_select,
            "CREATE": self.handle_create,
            "INTRO": self.handle_intro,
            "HUB": self.handle_hub,
            "PRACTICE": self.handle_practice,
            "PITCH_CHOICE": self.handle_pitch_choice,
            "GAME": self.handle_game_key,
            "POSTGAME": self.handle_postgame,
            "PHONE": self.handle_return_screen,
            "STATS": self.handle_return_screen,
            "SCHEDULE": self.handle_return_screen,
        }
        handler = handlers.get(self.stage)
        if handler:
            handler(event)

    def nav_sound(self) -> None:
        self.audio.play("menu_move")

    def select_sound(self) -> None:
        self.audio.play("menu_select")

    def handle_slot_select(self, event: pygame.event.Event) -> None:
        if self.confirm_delete:
            if event.key in (pygame.K_ESCAPE, pygame.K_n):
                self.confirm_delete = False
            elif event.key in (pygame.K_RETURN, pygame.K_y):
                path = SLOT_PATHS[self.selected]
                if path.exists():
                    path.unlink()
                self.confirm_delete = False
                self.refresh_slots()
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % 4
            self.nav_sound()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % 4
            self.nav_sound()
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.game.changescreen("mainmenu")
        elif event.key == pygame.K_d and self.selected < 3 and self.slot_data[self.selected] is not None:
            self.confirm_delete = True
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.select_sound()
            if self.selected == 3:
                self.game.changescreen("mainmenu")
            elif self.slot_data[self.selected] is None:
                self.begin_new_career(self.selected)
            else:
                self.load_slot(self.selected)

    def handle_create(self, event: pygame.event.Event) -> None:
        if self.name_editing:
            field = self.create_fields[self.create_selected]
            if event.key == pygame.K_ESCAPE:
                self.name_editing = False
            elif event.key == pygame.K_RETURN:
                cleaned = " ".join(self.name_buffer.strip().split())
                if cleaned:
                    key = "first_name" if field == "FIRST NAME" else "last_name"
                    self.career[key] = cleaned.title()
                self.name_editing = False
            elif event.key == pygame.K_BACKSPACE:
                self.name_buffer = self.name_buffer[:-1]
            elif event.unicode and event.unicode.isprintable() and len(self.name_buffer) < 18:
                if event.unicode.isalpha() or event.unicode in " -'":
                    self.name_buffer += event.unicode
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            self.create_selected = (self.create_selected - 1) % len(self.create_fields)
            self.nav_sound()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.create_selected = (self.create_selected + 1) % len(self.create_fields)
            self.nav_sound()
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self.adjust_create(-1)
        elif event.key in (pygame.K_RIGHT, pygame.K_d):
            self.adjust_create(1)
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.stage = "SLOT_SELECT"
            self.slot_index = None
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            field = self.create_fields[self.create_selected]
            if field in ("FIRST NAME", "LAST NAME"):
                self.name_editing = True
                self.name_buffer = self.career["first_name" if field == "FIRST NAME" else "last_name"]
            elif field == "START CAREER":
                self.apply_role()
                self.save()
                self.stage = "INTRO"
                self.selected = 0
            elif field == "BACK":
                self.stage = "SLOT_SELECT"
                self.slot_index = None
            else:
                self.adjust_create(1)
            self.select_sound()

    def adjust_create(self, direction: int) -> None:
        field = self.create_fields[self.create_selected]
        if field == "JERSEY NUMBER":
            self.career["number"] = ((int(self.career["number"]) - 1 + direction) % 99) + 1
        elif field == "ROLE":
            self.role_index = (self.role_index + direction) % len(ROLE_OPTIONS)
            role, _, _, default_arch = ROLE_OPTIONS[self.role_index]
            self.career["role"] = role
            self.archetype_index = self.archetype_names.index(default_arch)
            self.career["archetype"] = default_arch
        elif field == "ARCHETYPE":
            self.archetype_index = (self.archetype_index + direction) % len(self.archetype_names)
            self.career["archetype"] = self.archetype_names[self.archetype_index]
        self.nav_sound()

    def apply_role(self) -> None:
        role, position, secondary, default_arch = ROLE_OPTIONS[self.role_index]
        self.career["role"] = role
        self.career["position"] = position
        self.career["secondary"] = secondary
        chosen = self.archetype_names[self.archetype_index]
        if role == "STARTING PITCHER" and chosen not in {"ACE PITCHER", "CONTROL PITCHER"}:
            chosen = default_arch
        self.career["archetype"] = chosen

    def handle_intro(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % 3
            self.nav_sound()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % 3
            self.nav_sound()
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            responses = [
                ("Coach: Stay patient. Your opportunities will come.", 2),
                ("Coach: I like that confidence. Now earn it on the field.", 3),
                ("Coach: Team first. That attitude gets you in the lineup.", 4),
            ]
            message, trust = responses[self.selected]
            self.career["coach_trust"] += trust
            self.career["relationship_coach"] += trust
            self.career["notifications"].insert(0, message)
            self.career["intro_seen"] = True
            self.stage = "HUB"
            self.selected = 0
            self.save()
            self.select_sound()

    def handle_hub(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.hub_options)
            self.nav_sound()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.hub_options)
            self.nav_sound()
        elif event.key == pygame.K_ESCAPE:
            self.save()
            self.stage = "SLOT_SELECT"
            self.refresh_slots()
            self.selected = 0
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            option = self.hub_options[self.selected]
            self.select_sound()
            if option == "PLAY NEXT GAME":
                if self.can_offer_full_game_pitching():
                    self.stage = "PITCH_CHOICE"
                    self.selected = 0
                else:
                    self.start_game(full_pitch=False)
            elif option == "PRACTICE":
                self.stage = "PRACTICE"
                self.practice_selected = 0
                self.current_message = ""
            elif option in ("PHONE", "STATS", "SCHEDULE"):
                self.stage = option
            elif option == "SAVE":
                self.save()
                self.career["notifications"].insert(0, "Career saved successfully.")
            elif option == "EXIT TO CAREER SLOTS":
                self.save()
                self.stage = "SLOT_SELECT"
                self.refresh_slots()
                self.selected = 0

    def handle_pitch_choice(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.selected = 1 - self.selected
            self.nav_sound()
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.stage = "HUB"
            self.selected = 0
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.select_sound()
            self.start_game(full_pitch=self.selected == 1)

    def handle_practice(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_UP, pygame.K_w):
            self.practice_selected = (self.practice_selected - 1) % len(PRACTICE_OPTIONS)
            self.nav_sound()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.practice_selected = (self.practice_selected + 1) % len(PRACTICE_OPTIONS)
            self.nav_sound()
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.stage = "HUB"
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            name, _, cost, xp = PRACTICE_OPTIONS[self.practice_selected]
            if name == "BACK":
                self.stage = "HUB"
                return
            if self.career["practice_used"] and name != "RECOVERY":
                self.current_message = "You already completed a full practice before this game."
                return
            if cost > 0 and self.career["energy"] < cost:
                self.current_message = "Not enough energy. Choose Recovery."
                return
            self.career["energy"] = max(0, min(100, self.career["energy"] - cost))
            self.career["xp"] += xp
            bonus = ""
            if name != "RECOVERY" and random.random() < 0.35:
                self.career["tokens"] += 1
                bonus = "  +1 TOKEN"
            self.career["practice_used"] = name != "RECOVERY"
            self.current_message = f"{name} complete. +{xp} XP{bonus}"
            self.career["notifications"].insert(0, self.current_message)
            self.save()
            self.select_sound()

    def handle_return_screen(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.stage = "HUB"

    def handle_postgame(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
            self.stage = "HUB"
            self.selected = 0

    # ------------------------------------------------------------------
    # Career game flow
    # ------------------------------------------------------------------
    def phase_name(self) -> str:
        phase = self.career.get("career_phase", "REGULAR")
        return {
            "REGULAR": "HIGH SCHOOL - 4 GAME SEASON",
            "QUALIFIER": "DIAMOND 1250 - 2 GAME QUALIFIER",
            "DIAMOND1250": "DIAMOND 1250 TOURNAMENT",
        }.get(phase, phase)

    def current_event_name(self) -> str:
        phase = self.career.get("career_phase", "REGULAR")
        game_number = max(1, int(self.career.get("season_game", 1)))
        if phase == "REGULAR":
            return REGULAR_GAME_NAMES[min(game_number - 1, 3)]
        if phase == "QUALIFIER":
            return QUALIFIER_GAME_NAMES[min(game_number - 1, 1)]
        round_no = max(1, int(self.career.get("diamond_round", 1)))
        return "Diamond 1250 - " + DIAMOND_1250_ROUNDS[min(round_no - 1, len(DIAMOND_1250_ROUNDS) - 1)]

    def is_scheduled_start(self, game_number: int | None = None) -> bool:
        if self.career.get("role") not in {"STARTING PITCHER", "TWO-WAY PLAYER"}:
            return False
        phase = self.career.get("career_phase", "REGULAR")
        game_number = max(1, int(game_number or self.career.get("season_game", 1)))
        if phase == "REGULAR":
            return game_number in (1, 4)
        if phase == "QUALIFIER":
            return game_number == 2
        return phase == "DIAMOND1250"

    def can_offer_full_game_pitching(self) -> bool:
        return self.is_scheduled_start()

    def start_game(self, full_pitch: bool = False) -> None:
        role = self.career.get("role", "TWO-WAY PLAYER")
        phase = self.career.get("career_phase", "REGULAR")
        scheduled = self.is_scheduled_start()
        self.full_game_pitching = bool(full_pitch and scheduled)

        if role == "STARTING PITCHER" and not scheduled and phase != "DIAMOND1250":
            self.simulate_rest_day()
            return

        if self.full_game_pitching:
            kinds = ["PITCH_FULL"]
        elif role == "STARTING PITCHER":
            kinds = ["PITCH", "PITCH", "FIELD"]
        elif role == "TWO-WAY PLAYER" and scheduled:
            kinds = ["BAT", "FIELD", "PITCH", "BAT"]
        elif role == "TWO-WAY PLAYER":
            kinds = ["BAT", "FIELD", "BAT"]
        else:
            kinds = ["BAT", "FIELD", "BAT"]

        if phase == "DIAMOND1250" and not self.full_game_pitching:
            if role == "STARTING PITCHER":
                kinds = ["PITCH", "FIELD", "PITCH"]
            elif role == "TWO-WAY PLAYER":
                kinds = ["BAT", "FIELD", "PITCH", "BAT"]
            else:
                kinds = ["BAT", "FIELD", "BAT"]

        self.game_moments = [{"type": kind, "title": self.current_event_name()} for kind in kinds]
        self.moment_index = 0
        self.pitch_count = 0
        self.full_inning = 1
        self.full_outs = 0
        self.full_balls = 0
        self.full_strikes = 0
        self.full_us = 0
        self.full_them = 0
        self.stage = "GAME"
        self.audio.play("crowd", 0.16, loops=-1)
        self.prepare_current_moment()

    def simulate_rest_day(self) -> None:
        won = random.random() < 0.66
        if won:
            self.career["record_wins"] += 1
        else:
            self.career["record_losses"] += 1
        self.career["energy"] = min(100, self.career["energy"] + 22)
        self.career["xp"] += 15
        self.career["notifications"].insert(0, f"{self.current_event_name()}: rotation rest day.")
        self.last_result = {"won": won, "xp": 15, "trust": 0, "draft": 0, "token": False, "rest_day": True}
        self.advance_career_schedule()
        self.career["practice_used"] = False
        self.audio.stop("crowd")
        self.save()
        self.stage = "POSTGAME"

    def prepare_current_moment(self) -> None:
        if self.moment_index >= len(self.game_moments):
            self.finish_game()
            return
        kind = self.game_moments[self.moment_index]["type"]
        self.moment_state = "READY"
        self.current_message = ""
        self.pitch_progress = 0.0
        self.swing_started = False
        self.swing_timer = 0.0
        self.pci.update(0, 0)
        self.pitch_aim.update(0, 0)
        self.current_pitch_location.update(random.uniform(-78, 78), random.uniform(-58, 58))
        if kind == "BAT":
            self.bat_balls = 0
            self.bat_strikes = 0
        self.bip_time = 0.0
        self.runner_progress = 0.0

        if kind == "FIELD":
            self.prepare_fielding()

    def prepare_fielding(self) -> None:
        pos = self.career.get("position", "CF")
        if pos not in DEFENSIVE_SPOTS or pos in {"P", "C"}:
            pos = "CF"
        self.user_field_position = pos
        self.user_field = pygame.Vector2(*DEFENSIVE_SPOTS[pos])
        self.fielders = {spot: pygame.Vector2(*coords) for spot, coords in DEFENSIVE_SPOTS.items()}
        self.fielders[pos] = self.user_field

        base = self.user_field
        self.field_target = pygame.Vector2(
            max(0.12, min(0.88, base.x + random.uniform(-0.13, 0.13))),
            max(0.17, min(0.77, base.y + random.uniform(-0.12, 0.11))),
        )
        self.field_ball = pygame.Vector2(0.50, 0.84)
        self.field_time = 0.0
        self.field_duration = random.uniform(1.8, 2.5)
        self.field_height = 0.0
        self.field_catch_attempted = False

    def handle_game_key(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_ESCAPE:
            self.audio.stop("crowd")
            self.stage = "HUB"
            return
        if self.moment_state in {"RESULT", "BIP_RESULT"}:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.moment_index += 1
                self.prepare_current_moment()
            return

        kind = self.game_moments[self.moment_index]["type"]
        if kind == "BAT":
            if event.key == pygame.K_SPACE and not self.swing_started:
                self.swing_started = True
                self.swing_timer = 0.0
        elif kind == "FIELD":
            if event.key == pygame.K_SPACE:
                self.try_field_catch()
        elif kind == "RUN":
            if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                quality = "GREAT" if event.key == pygame.K_1 else "GOOD" if event.key == pygame.K_2 else "SAFE"
                self.show_result(self.resolve_running(quality))
        elif kind == "PITCH":
            if event.key == pygame.K_SPACE:
                self.resolve_pitch()
        elif kind == "PITCH_FULL":
            if event.key == pygame.K_SPACE:
                self.resolve_full_pitch()

    def update(self, dt: float) -> None:
        self.anim_time += dt
        self.flash = max(0.0, self.flash - dt)
        if self.stage != "GAME" or self.moment_index >= len(self.game_moments):
            return

        kind = self.game_moments[self.moment_index]["type"]
        keys = pygame.key.get_pressed()

        if self.moment_state == "BALL_IN_PLAY":
            self.update_ball_in_play(dt)
            return

        if kind == "BAT" and self.moment_state == "READY":
            move = 185 * dt
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.pci.x -= move
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.pci.x += move
            if keys[pygame.K_UP] or keys[pygame.K_w]: self.pci.y -= move
            if keys[pygame.K_DOWN] or keys[pygame.K_s]: self.pci.y += move
            self.pci.x = max(-72, min(72, self.pci.x))
            self.pci.y = max(-56, min(56, self.pci.y))
            self.pitch_progress += dt * self.pitch_speed
            if self.swing_started:
                self.swing_timer += dt
                if self.swing_timer >= 0.14:
                    self.resolve_batting()
            elif self.pitch_progress >= 1.10:
                self.resolve_taken_pitch()

        elif kind == "FIELD" and self.moment_state == "READY":
            speed = 0.28 * dt
            if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                speed *= 1.55
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.user_field.x -= speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.user_field.x += speed
            if keys[pygame.K_UP] or keys[pygame.K_w]: self.user_field.y -= speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]: self.user_field.y += speed
            self.user_field.x = max(0.08, min(0.92, self.user_field.x))
            self.user_field.y = max(0.13, min(0.90, self.user_field.y))
            self.fielders[self.user_field_position] = self.user_field

            self.field_time += dt
            t = min(1.0, self.field_time / self.field_duration)
            start = pygame.Vector2(0.50, 0.84)
            self.field_ball = start.lerp(self.field_target, t)
            self.field_height = math.sin(t * math.pi) * (0.24 if self.field_target.y < 0.48 else 0.13)
            self.move_cpu_fielders_toward(self.field_target, dt, exclude=self.user_field_position)
            if t >= 1.0 and self.moment_state == "READY":
                if self.user_field.distance_to(self.field_target) < 0.065:
                    self.audio.play("glove_pop")
                    self.show_result("CAUGHT! You tracked it down cleanly.")
                else:
                    closest = min(
                        ((spot, pos.distance_to(self.field_target)) for spot, pos in self.fielders.items() if spot != self.user_field_position),
                        key=lambda item: item[1],
                    )
                    if closest[1] < 0.10:
                        self.show_result(f"{closest[0]} backs you up and keeps the runner to one base.")
                    else:
                        self.show_result("The ball drops into the grass. Your route was late.")

        elif kind in {"PITCH", "PITCH_FULL"} and self.moment_state == "READY":
            speed = 125 * dt
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.pitch_aim.x -= speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.pitch_aim.x += speed
            if keys[pygame.K_UP] or keys[pygame.K_w]: self.pitch_aim.y -= speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]: self.pitch_aim.y += speed
            self.pitch_aim.x = max(-82, min(82, self.pitch_aim.x))
            self.pitch_aim.y = max(-62, min(62, self.pitch_aim.y))

    def reset_pitch_for_at_bat(self) -> None:
        self.pitch_progress = 0.0
        self.swing_started = False
        self.swing_timer = 0.0
        self.current_pitch_location.update(random.uniform(-78, 78), random.uniform(-58, 58))

    def resolve_taken_pitch(self) -> None:
        in_zone = abs(self.current_pitch_location.x) <= 54 and abs(self.current_pitch_location.y) <= 43
        if in_zone:
            self.bat_strikes += 1
            if self.bat_strikes >= 3:
                self.career["stats"]["ab"] += 1
                self.audio.play("strike_three_call", 0.95)
                self.show_result("STRIKE THREE — called strikeout.")
            else:
                self.audio.play("strike_call", 0.90)
                self.current_message = f"STRIKE  •  COUNT {self.bat_balls}-{self.bat_strikes}"
                self.reset_pitch_for_at_bat()
        else:
            self.bat_balls += 1
            if self.bat_balls >= 4:
                self.career["stats"]["bb"] = int(self.career["stats"].get("bb", 0)) + 1
                self.audio.play("walk_call", 0.90)
                self.show_result("BALL FOUR — take your base.")
            else:
                self.audio.play("ball_call", 0.90)
                self.current_message = f"BALL  •  COUNT {self.bat_balls}-{self.bat_strikes}"
                self.reset_pitch_for_at_bat()

    def resolve_batting(self) -> None:
        timing = abs(self.pitch_progress - 0.84)
        pci_error = self.pci.distance_to(self.current_pitch_location)
        ratings = ARCHETYPES.get(self.career.get("archetype", "CONTACT MACHINE"), ARCHETYPES["CONTACT MACHINE"])
        contact = ratings["CON"]
        power = ratings["POW"]
        quality = 1.10 - min(0.88, timing * 2.15) - min(0.48, pci_error / 230.0)
        quality += (contact - 70) / 220.0

        if quality < 0.18:
            self.bat_strikes += 1
            if self.bat_strikes >= 3:
                self.career["stats"]["ab"] += 1
                self.audio.play("strike_three_call", 0.95)
                self.show_result("SWING AND MISS — STRIKE THREE.")
            else:
                self.audio.play("strike_call", 0.88)
                self.current_message = f"SWING AND MISS  •  COUNT {self.bat_balls}-{self.bat_strikes}"
                self.reset_pitch_for_at_bat()
            return

        if quality < 0.34 and random.random() < 0.50:
            if self.bat_strikes < 2:
                self.bat_strikes += 1
            self.audio.play("bat_crack", 0.55)
            self.current_message = f"FOUL BALL  •  COUNT {self.bat_balls}-{self.bat_strikes}"
            self.reset_pitch_for_at_bat()
            return

        self.career["stats"]["ab"] += 1
        self.audio.play("bat_crack", 0.88)
        roll = random.random()
        hr_chance = max(0.05, min(0.38, 0.075 + (power - 60) * 0.004 + max(0, quality - 0.55) * 0.38))

        if quality > 0.64 and roll < hr_chance:
            self.start_ball_in_play("HOME RUN", quality)
        elif quality > 0.55 and roll < 0.24:
            self.start_ball_in_play("TRIPLE", quality)
        elif quality > 0.44 and roll < 0.52:
            self.start_ball_in_play("DOUBLE", quality)
        elif quality > 0.30 and roll < 0.88:
            self.start_ball_in_play("SINGLE", quality)
        else:
            self.start_ball_in_play("SINGLE" if random.random() < 0.28 else "OUT", quality)

    def start_ball_in_play(self, hit_type: str, quality: float) -> None:
        self.moment_state = "BALL_IN_PLAY"
        self.bip_time = 0.0
        self.bip_hit_type = hit_type
        self.bip_start = pygame.Vector2(0.50, 0.86)

        if hit_type == "HOME RUN":
            x = random.uniform(0.25, 0.75)
            self.bip_target = pygame.Vector2(x, -0.02)
            self.runner_bases = 4
            self.bip_duration = 2.35
        elif hit_type == "TRIPLE":
            x = random.choice([random.uniform(0.14, 0.25), random.uniform(0.75, 0.86)])
            self.bip_target = pygame.Vector2(x, random.uniform(0.13, 0.20))
            self.runner_bases = 3
            self.bip_duration = 2.15
        elif hit_type == "DOUBLE":
            x = random.choice([random.uniform(0.18, 0.35), random.uniform(0.65, 0.82)])
            self.bip_target = pygame.Vector2(x, random.uniform(0.20, 0.30))
            self.runner_bases = 2
            self.bip_duration = 1.90
        elif hit_type == "SINGLE":
            self.bip_target = pygame.Vector2(random.uniform(0.32, 0.68), random.uniform(0.38, 0.52))
            self.runner_bases = 1
            self.bip_duration = 1.55
        else:
            self.bip_target = pygame.Vector2(random.uniform(0.28, 0.72), random.uniform(0.42, 0.62))
            self.runner_bases = 0
            self.bip_duration = 1.45

        self.bip_ball = self.bip_start.copy()
        self.cpu_fielders = {spot: pygame.Vector2(*coords) for spot, coords in DEFENSIVE_SPOTS.items()}
        self.cpu_targets = {spot: pos.copy() for spot, pos in self.cpu_fielders.items()}
        closest = min(self.cpu_fielders, key=lambda spot: self.cpu_fielders[spot].distance_to(self.bip_target))
        self.cpu_targets[closest] = self.bip_target.copy()
        # A second fielder backs up the play.
        backups = sorted(self.cpu_fielders, key=lambda spot: self.cpu_fielders[spot].distance_to(self.bip_target))
        if len(backups) > 1:
            back = backups[1]
            self.cpu_targets[back] = self.bip_target.lerp(pygame.Vector2(0.5, 0.58), 0.20)
        self.runner_progress = 0.0
        self.current_message = f"BALL IN PLAY — {hit_type}"

    def update_ball_in_play(self, dt: float) -> None:
        self.bip_time += dt
        t = min(1.0, self.bip_time / self.bip_duration)
        self.bip_ball = self.bip_start.lerp(self.bip_target, t)
        arc_strength = 0.28 if self.bip_hit_type in {"HOME RUN", "TRIPLE"} else 0.19 if self.bip_hit_type == "DOUBLE" else 0.10
        self.bip_height = math.sin(t * math.pi) * arc_strength
        self.runner_progress = min(1.0, self.runner_progress + dt / max(1.4, self.bip_duration))
        self.move_cpu_fielders_to_targets(dt)

        if t >= 1.0:
            self.finish_ball_in_play()

    def move_cpu_fielders_to_targets(self, dt: float) -> None:
        for spot, pos in self.cpu_fielders.items():
            target = self.cpu_targets.get(spot, pos)
            delta = target - pos
            if delta.length_squared() > 0.00001:
                step = min(delta.length(), 0.24 * dt)
                pos += delta.normalize() * step

    def move_cpu_fielders_toward(self, target: pygame.Vector2, dt: float, exclude: str = "") -> None:
        distances = sorted(
            ((spot, pos.distance_to(target)) for spot, pos in self.fielders.items() if spot != exclude),
            key=lambda item: item[1],
        )
        movers = {spot for spot, _ in distances[:2]}
        for spot in movers:
            pos = self.fielders[spot]
            delta = target - pos
            if delta.length_squared() > 0.00001:
                pos += delta.normalize() * min(delta.length(), 0.20 * dt)

    def finish_ball_in_play(self) -> None:
        stats = self.career["stats"]
        result = self.bip_hit_type
        if result == "HOME RUN":
            stats["hits"] += 1
            stats["hr"] += 1
            stats["runs"] += 1
            stats["rbi"] += random.randint(1, 3)
            self.audio.play("cheer", 0.80)
            self.audio.play("home_run_call", 0.95)
            self.flash = 0.7
            message = "HOME RUN! You crushed it beyond the wall."
        elif result == "TRIPLE":
            stats["hits"] += 1
            stats["triples"] += 1
            stats["rbi"] += random.randint(0, 2)
            message = "TRIPLE! The ball reaches the deepest part of the park."
        elif result == "DOUBLE":
            stats["hits"] += 1
            stats["doubles"] += 1
            stats["rbi"] += random.randint(0, 2)
            message = "DOUBLE! You split the outfielders."
        elif result == "SINGLE":
            stats["hits"] += 1
            stats["rbi"] += random.randint(0, 1)
            message = "SINGLE! Clean base hit into the outfield."
        else:
            self.audio.play("glove_pop")
            self.audio.play("out_call", 0.90)
            message = "CAUGHT! The defense tracks it down."
        self.current_message = message
        self.moment_state = "BIP_RESULT"

    def try_field_catch(self) -> None:
        visible_ball = pygame.Vector2(self.field_ball.x, self.field_ball.y - self.field_height)
        distance = self.user_field.distance_to(visible_ball)
        if distance < 0.075 and self.field_time / self.field_duration > 0.52:
            self.audio.play("glove_pop")
            if distance < 0.042:
                self.show_result("CLEAN CATCH! Perfect route and timing.")
            else:
                self.show_result("DIVING CATCH! You saved extra bases.")
        else:
            self.current_message = "Keep moving toward the gold landing circle — press SPACE near the ball."

    def resolve_pitch(self) -> None:
        self.pitch_count += 1
        ratings = ARCHETYPES.get(self.career.get("archetype", "ACE PITCHER"), ARCHETYPES["ACE PITCHER"])
        control = ratings["CTL"]
        distance = max(0.0, self.pitch_aim.length() - (control - 70) * 0.34)
        roll = random.random()
        if distance < 22 and roll < 0.46:
            self.career["stats"]["strikeouts"] += 1
            self.audio.play("strike_three_call", 0.95)
            self.show_result("STRIKE THREE! Perfect pitch on the edge.")
        elif distance < 48 and roll < 0.74:
            self.audio.play("out_call", 0.84)
            self.show_result("Weak contact — your defense records the out.")
        elif distance >= 48 and roll < 0.58:
            self.audio.play("ball_call", 0.88)
            self.show_result("BALL — missed the zone.")
        else:
            self.start_ball_in_play("OUT" if random.random() < 0.72 else "SINGLE", 0.40)
            self.current_message = "CONTACT — your defense is moving."

    def reset_full_batter(self) -> None:
        self.full_balls = 0
        self.full_strikes = 0
        self.pitch_aim.update(0, 0)

    def resolve_full_pitch(self) -> None:
        self.pitch_count += 1
        ratings = ARCHETYPES.get(self.career.get("archetype", "ACE PITCHER"), ARCHETYPES["ACE PITCHER"])
        control = ratings["CTL"]
        distance = max(0.0, self.pitch_aim.length() - (control - 70) * 0.34)
        if distance < 24:
            outcome = random.choices(["STRIKE", "FOUL", "OUT", "HIT"], [42, 18, 34, 6])[0]
        elif distance < 50:
            outcome = random.choices(["BALL", "STRIKE", "FOUL", "OUT", "HIT"], [18, 26, 14, 29, 13])[0]
        else:
            outcome = random.choices(["BALL", "STRIKE", "OUT", "HIT"], [52, 9, 20, 19])[0]

        if outcome == "BALL":
            self.full_balls += 1
            self.audio.play("ball_call", 0.86)
            self.current_message = f"BALL  •  COUNT {self.full_balls}-{self.full_strikes}"
            if self.full_balls >= 4:
                self.audio.play("walk_call", 0.92)
                self.current_message = "BALL FOUR — walk issued."
                if random.random() < 0.15:
                    self.full_them += 1
                self.reset_full_batter()
        elif outcome == "STRIKE":
            self.full_strikes += 1
            if self.full_strikes >= 3:
                self.career["stats"]["strikeouts"] += 1
                self.full_outs += 1
                self.audio.play("strike_three_call", 0.96)
                self.current_message = "STRIKE THREE!"
                self.reset_full_batter()
            else:
                self.audio.play("strike_call", 0.88)
                self.current_message = f"STRIKE  •  COUNT {self.full_balls}-{self.full_strikes}"
        elif outcome == "FOUL":
            if self.full_strikes < 2:
                self.full_strikes += 1
            self.audio.play("bat_crack", 0.45)
            self.current_message = f"FOUL  •  COUNT {self.full_balls}-{self.full_strikes}"
        elif outcome == "OUT":
            self.full_outs += 1
            self.audio.play("out_call", 0.86)
            self.current_message = "BALL IN PLAY — OUT."
            self.reset_full_batter()
        else:
            self.audio.play("bat_crack", 0.72)
            self.audio.play("safe_call", 0.78)
            if random.random() < 0.20:
                self.full_them += 1
                self.current_message = "BASE HIT — a run scores."
            else:
                self.current_message = "BASE HIT."
            self.reset_full_batter()

        if self.full_outs >= 3:
            self.full_outs = 0
            self.full_inning += 1
            if random.random() < 0.52:
                self.full_us += random.choice([1, 1, 1, 2])
            self.full_balls = 0
            self.full_strikes = 0

        if self.full_inning > 7 and self.full_us != self.full_them:
            self.finish_full_pitch_game()
        elif self.full_inning > 8:
            if self.full_us == self.full_them:
                self.full_us += 1
            self.finish_full_pitch_game()

    def finish_full_pitch_game(self) -> None:
        won = self.full_us > self.full_them
        self.career["stats"]["pitching_appearances"] += 1
        self.career["stats"]["innings_pitched"] = round(float(self.career["stats"].get("innings_pitched", 0.0)) + 7.0, 1)
        self.last_result = {
            "won": won, "xp": 170 if won else 135, "trust": 4 if won else 2,
            "draft": 4 if won else 2, "token": won or random.random() < 0.45,
            "rest_day": False, "full_pitch": True,
        }
        self.apply_postgame_result(self.last_result)
        self.stage = "POSTGAME"

    def resolve_running(self, quality: str) -> str:
        stats = self.career["stats"]
        if quality == "GREAT":
            stats["sb"] += 1
            return "STOLEN BASE! Great jump off the pitcher."
        if quality == "GOOD":
            return "You read the play and advance safely."
        return "You hold the base and avoid the out."

    def show_result(self, message: str) -> None:
        self.current_message = message
        self.moment_state = "RESULT"

    def advance_career_schedule(self) -> None:
        phase = self.career.get("career_phase", "REGULAR")
        game_number = max(1, int(self.career.get("season_game", 1)))
        if phase == "REGULAR":
            if game_number >= 4:
                self.career["career_phase"] = "QUALIFIER"
                self.career["season_game"] = 1
                self.career["notifications"].insert(0, "Four-game season complete. Two Diamond 1250 qualifiers are next.")
            else:
                self.career["season_game"] = game_number + 1
        elif phase == "QUALIFIER":
            if game_number >= 2:
                self.career["career_phase"] = "DIAMOND1250"
                self.career["season_game"] = 1
                self.career["diamond_round"] = 1
                self.career["qualified_for_diamond1250"] = True
                self.career["notifications"].insert(0, "QUALIFIED! You start every Diamond 1250 tournament game.")
            else:
                self.career["season_game"] = game_number + 1
        else:
            round_no = max(1, int(self.career.get("diamond_round", 1)))
            if round_no < len(DIAMOND_1250_ROUNDS):
                self.career["diamond_round"] = round_no + 1
            else:
                self.career["notifications"].insert(0, "Diamond 1250 tournament completed.")

    def apply_postgame_result(self, result: dict[str, Any]) -> None:
        stats = self.career["stats"]
        stats["games"] += 1
        stats["avg"] = round(stats["hits"] / max(1, stats["ab"]), 3)
        if result["won"]:
            self.career["record_wins"] += 1
        else:
            self.career["record_losses"] += 1
        self.career["xp"] += int(result["xp"])
        self.career["coach_trust"] = min(100, self.career["coach_trust"] + int(result["trust"]))
        self.career["draft_stock"] = min(100, self.career["draft_stock"] + int(result["draft"]))
        self.career["college_interest"] = min(100, self.career["college_interest"] + random.randint(2, 7))
        self.career["fans"] += random.randint(25, 80)
        self.career["energy"] = max(0, self.career["energy"] - (22 if result.get("full_pitch") else 15))
        if result.get("token"):
            self.career["tokens"] += 1
        self.career["notifications"].insert(0, f"{self.current_event_name()} complete — {'WIN' if result['won'] else 'LOSS'}.")
        self.advance_career_schedule()
        self.career["practice_used"] = False
        self.audio.stop("crowd")
        self.save()

    def finish_game(self) -> None:
        if any(moment["type"] == "PITCH" for moment in self.game_moments):
            self.career["stats"]["pitching_appearances"] += 1
            self.career["stats"]["innings_pitched"] = round(float(self.career["stats"].get("innings_pitched", 0.0)) + 2.0, 1)
        phase = self.career.get("career_phase", "REGULAR")
        chance = {"REGULAR": 0.72, "QUALIFIER": 0.67, "DIAMOND1250": 0.60}.get(phase, 0.64)
        result = {
            "won": random.random() < chance,
            "xp": random.randint(95, 165),
            "trust": random.randint(1, 4),
            "draft": random.randint(1, 4),
            "token": random.random() < 0.52,
            "rest_day": False,
        }
        self.last_result = result
        self.apply_postgame_result(result)
        self.stage = "POSTGAME"

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, screen: pygame.Surface) -> None:
        if self.stage == "SLOT_SELECT": self.draw_slot_select(screen)
        elif self.stage == "CREATE": self.draw_create(screen)
        elif self.stage == "INTRO": self.draw_intro(screen)
        elif self.stage == "HUB": self.draw_hub(screen)
        elif self.stage == "PRACTICE": self.draw_practice(screen)
        elif self.stage == "PITCH_CHOICE": self.draw_pitch_choice(screen)
        elif self.stage == "GAME": self.draw_game(screen)
        elif self.stage == "POSTGAME": self.draw_postgame(screen)
        elif self.stage == "PHONE": self.draw_phone(screen)
        elif self.stage == "STATS": self.draw_stats(screen)
        elif self.stage == "SCHEDULE": self.draw_schedule(screen)

    def background(self, screen: pygame.Surface) -> None:
        screen.fill(NAVY)
        w, h = screen.get_size()
        pygame.draw.circle(screen, (10, 48, 82), (int(w * 0.86), int(h * 0.46)), int(h * 0.55))
        for i in range(12):
            x = int((i + 1) * w / 13)
            y = 108 + (i % 2) * 12
            pygame.draw.circle(screen, CYAN if i % 3 == 0 else WHITE, (x, y), 2)

    def draw_slot_select(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, "CAREER MODE", self.titlefont, WHITE, 58)
        self.center_text(screen, "Choose a career slot • D = Delete", self.normalfont, GRAY, 100)
        card_w = int(w * 0.72)
        card_h = 118
        x = (w - card_w) // 2
        y0 = 150
        for i in range(3):
            rect = pygame.Rect(x, y0 + i * 138, card_w, card_h)
            data = self.slot_data[i]
            selected = self.selected == i
            self.panel(screen, rect, selected)
            if data is None:
                title = f"CAREER SLOT {i + 1} — EMPTY"
                sub = "Press ENTER to create a new player"
            else:
                title = f"{data['first_name']} {data['last_name']}  #{data['number']}  •  {data['position']}"
                phase = data.get("career_phase", "REGULAR")
                if phase == "REGULAR":
                    progress = f"Regular Game {min(data['season_game'], 4)}/4"
                elif phase == "QUALIFIER":
                    progress = f"Qualifier {min(data['season_game'], 2)}/2"
                else:
                    progress = f"Diamond 1250 Round {max(1, data.get('diamond_round', 1))}"
                sub = f"{data['career_stage']}  •  {data['school']}  •  {progress}  •  {data['archetype']}"
            screen.blit(self.headerfont.render(title, True, GOLD if selected else WHITE), (rect.x + 28, rect.y + 24))
            screen.blit(self.normalfont.render(sub, True, GRAY), (rect.x + 28, rect.y + 68))
        back = pygame.Rect(x, y0 + 3 * 138, card_w, 58)
        self.button(screen, back, "BACK TO MAIN MENU", self.selected == 3)
        if self.confirm_delete:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            self.center_text(screen, "DELETE THIS CAREER?", self.bigfont, RED, h * 0.43)
            self.center_text(screen, "Y / ENTER = DELETE     N / ESC = CANCEL", self.normalfont, WHITE, h * 0.51)

    def draw_create(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, "CREATE YOUR PLAYER", self.titlefont, WHITE, 48)
        margin = int(w * 0.05)
        gap = int(w * 0.025)
        left = pygame.Rect(margin, 92, int(w * 0.43), h - 145)
        right = pygame.Rect(left.right + gap, 92, w - margin - (left.right + gap), h - 145)
        self.panel(screen, left, False)
        self.panel(screen, right, True)
        values = [
            self.career["first_name"],
            self.career["last_name"],
            str(self.career["number"]),
            ROLE_OPTIONS[self.role_index][0],
            self.archetype_names[self.archetype_index],
            "BEGIN HIGH SCHOOL",
            "RETURN TO SLOTS",
        ]
        for i, field in enumerate(self.create_fields):
            rect = pygame.Rect(left.x + 20, left.y + 40 + i * 66, left.width - 40, 50)
            text = f"{field}:  {self.name_buffer if self.name_editing and i == self.create_selected else values[i]}"
            self.button(screen, rect, text, i == self.create_selected)
        arch = self.archetype_names[self.archetype_index]
        ratings = ARCHETYPES[arch]
        screen.blit(self.bigfont.render(arch, True, GOLD), (right.x + 30, right.y + 35))
        screen.blit(self.normalfont.render("STARTING RATINGS", True, CYAN), (right.x + 30, right.y + 92))
        y = right.y + 135
        for key in ("CON", "POW", "SPD", "FLD", "ARM", "VEL", "CTL"):
            self.draw_rating_bar(screen, right.x + 30, y, right.width - 60, key, ratings[key])
            y += 42
        self.draw_player_closeup(screen, right.centerx, right.bottom - 35, scale=0.72, batting=True)
        self.center_text(screen, "↑↓ choose • ←→ change • ENTER edit/select", self.smallfont, GRAY, h - 24)

    def draw_intro(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, "FIRST DAY — REDMOND RIDGE RAVENS", self.titlefont, WHITE, 56)
        panel = pygame.Rect(int(w * 0.17), int(h * 0.16), int(w * 0.66), int(h * 0.70))
        self.panel(screen, panel, True)
        self.draw_coach_portrait(screen, panel.x + 110, panel.y + 150)
        text_x = panel.x + 220
        lines = [
            "COACH MARCUS REED",
            f"Welcome, {self.career['first_name']}. You earned a spot here — now show us what you can do.",
            "You will only control YOUR player. The rest of the game moves around you.",
            "Four regular games lead to two qualifiers, then the Diamond 1250.",
        ]
        y = panel.y + 45
        for i, line in enumerate(lines):
            font = self.headerfont if i == 0 else self.normalfont
            color = GOLD if i == 0 else WHITE
            for wrapped in self.wrap(line, panel.width - 270, font):
                screen.blit(font.render(wrapped, True, color), (text_x, y))
                y += 30
            y += 8
        responses = [
            "I am ready. Put me in the lineup.",
            "I want to prove I can be one of the best players here.",
            "Whatever the team needs, Coach.",
        ]
        y = panel.y + 285
        for i, response in enumerate(responses):
            rect = pygame.Rect(panel.x + 80, y + i * 68, panel.width - 160, 50)
            self.button(screen, rect, response, i == self.selected)

    def draw_hub(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        screen.blit(self.titlefont.render("HIGH SCHOOL CAREER", True, WHITE), (38, 24))
        subtitle = f"{self.career['first_name']} {self.career['last_name']}  •  #{self.career['number']}  •  {self.career['position']}  •  {self.career['archetype']}"
        screen.blit(self.normalfont.render(subtitle, True, CYAN), (42, 78))
        margin = int(w * 0.035)
        gap = int(w * 0.018)
        usable = w - margin * 2 - gap * 2
        col = usable // 3
        left = pygame.Rect(margin, 125, col, h - 165)
        center = pygame.Rect(margin + col + gap, 125, col, h - 165)
        right = pygame.Rect(margin + (col + gap) * 2, 125, col, h - 165)
        for rect in (left, center, right): self.panel(screen, rect, False)
        self.section(screen, left, "ACTIONS")
        self.section(screen, center, "PLAYER STATUS")
        self.section(screen, right, "NEXT UP")
        for i, option in enumerate(self.hub_options):
            rect = pygame.Rect(left.x + 18, left.y + 60 + i * 58, left.width - 36, 44)
            self.button(screen, rect, option, i == self.selected)
        status = [
            ("SCHOOL", self.career["school"]),
            ("RECORD", f"{self.career['record_wins']}-{self.career['record_losses']}"),
            ("PHASE", self.phase_name()),
            ("COACH TRUST", str(self.career["coach_trust"])),
            ("DRAFT STOCK", str(self.career["draft_stock"])),
            ("COLLEGE INTEREST", str(self.career["college_interest"])),
            ("ENERGY", str(self.career["energy"])),
            ("XP", str(self.career["xp"])),
            ("TOKENS", str(self.career["tokens"])),
        ]
        y = center.y + 62
        for label, value in status:
            screen.blit(self.tinyfont.render(label, True, GRAY), (center.x + 22, y))
            screen.blit(self.normalfont.render(value, True, WHITE), (center.x + 22, y + 17))
            y += 51
        event_name = self.current_event_name()
        y_event = right.y + 62
        for line in self.wrap(event_name, right.width - 44, self.bigfont):
            screen.blit(self.bigfont.render(line, True, GOLD), (right.x + 22, y_event))
            y_event += 34
        objective = "Make an impact in your Player-Lock opportunities."
        for i, line in enumerate(self.wrap(objective, right.width - 44, self.normalfont)):
            screen.blit(self.normalfont.render(line, True, WHITE), (right.x + 22, right.y + 112 + i * 26))
        screen.blit(self.headerfont.render("PHONE", True, CYAN), (right.x + 22, right.y + 195))
        y = right.y + 235
        for message in self.career["notifications"][:4]:
            for line in self.wrap(message, right.width - 44, self.smallfont):
                screen.blit(self.smallfont.render(line, True, GRAY), (right.x + 22, y))
                y += 19
            y += 9
        self.draw_player_closeup(screen, right.centerx, right.bottom - 18, scale=0.43, batting=False)

    def draw_practice(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, "CHOOSE PRACTICE", self.titlefont, WHITE, 52)
        margin = int(w * 0.07)
        gap = int(w * 0.035)
        panel_w = (w - margin * 2 - gap) // 2
        left = pygame.Rect(margin, 105, panel_w, h - 155)
        right = pygame.Rect(margin + panel_w + gap, 105, panel_w, h - 155)
        self.panel(screen, left, False)
        self.panel(screen, right, True)
        for i, (name, _, _, _) in enumerate(PRACTICE_OPTIONS):
            self.button(screen, pygame.Rect(left.x + 18, left.y + 20 + i * 54, left.width - 36, 43), name, i == self.practice_selected)
        name, desc, cost, xp = PRACTICE_OPTIONS[self.practice_selected]
        screen.blit(self.bigfont.render(name, True, GOLD), (right.x + 28, right.y + 32))
        info = [
            desc,
            "",
            "Restores 30 Energy" if cost < 0 else f"Energy Cost: {cost}",
            f"XP Reward: {xp}",
            f"Current Energy: {self.career['energy']}",
            "",
            "ENTER = Complete    ESC = Back",
        ]
        y = right.y + 88
        for line in info:
            for wrapped in self.wrap(line, right.width - 56, self.normalfont):
                screen.blit(self.normalfont.render(wrapped, True, WHITE), (right.x + 28, y))
                y += 27
            y += 7
        if self.current_message:
            for line in self.wrap(self.current_message, right.width - 56, self.smallfont):
                screen.blit(self.smallfont.render(line, True, CYAN), (right.x + 28, right.bottom - 58))

    def draw_pitch_choice(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, "YOU ARE TODAY'S STARTER", self.titlefont, WHITE, 62)
        panel = pygame.Rect(int(w * 0.22), int(h * 0.20), int(w * 0.56), int(h * 0.58))
        self.panel(screen, panel, True)
        self.center_text(screen, "Choose how much of this start you want to control.", self.normalfont, WHITE, panel.y + 70)
        options = ["PLAYER-LOCK PITCHING MOMENTS", "PITCH THE ENTIRE 7-INNING GAME"]
        for i, option in enumerate(options):
            rect = pygame.Rect(panel.x + 55, panel.y + 165 + i * 88, panel.width - 110, 62)
            self.button(screen, rect, option, i == self.selected)
        self.center_text(screen, "Diamond 1250: your created player starts every tournament game.", self.smallfont, GOLD, panel.bottom - 48)

    def draw_game(self, screen: pygame.Surface) -> None:
        if self.moment_index >= len(self.game_moments):
            return
        kind = self.game_moments[self.moment_index]["type"]
        if self.moment_state == "BALL_IN_PLAY" or self.moment_state == "BIP_RESULT":
            self.draw_ball_in_play(screen)
            return
        if kind == "BAT":
            self.draw_batting_camera(screen)
        elif kind == "FIELD":
            self.draw_fielding_camera(screen)
        elif kind in {"PITCH", "PITCH_FULL"}:
            self.draw_pitching_camera(screen)
        else:
            self.draw_running_camera(screen)
        self.draw_scorebug(screen)
        if self.current_message:
            self.draw_message_bar(screen, self.current_message)
        if self.moment_state == "RESULT":
            self.center_text(screen, "ENTER = NEXT PLAYER-LOCK MOMENT", self.smallfont, WHITE, screen.get_height() - 26)

    def draw_sky_stadium(self, screen: pygame.Surface, horizon: int) -> None:
        w, h = screen.get_size()
        # Gradient sky.
        for y in range(horizon):
            t = y / max(1, horizon)
            color = tuple(int(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * t) for i in range(3))
            pygame.draw.line(screen, color, (0, y), (w, y))
        # Stadium bowl and crowd.
        pygame.draw.rect(screen, (19, 24, 32), (0, int(horizon * 0.55), w, int(horizon * 0.48)))
        pygame.draw.rect(screen, (7, 53, 48), (0, int(horizon * 0.79), w, int(horizon * 0.22)))
        rng = random.Random(17)
        for _ in range(230):
            x = rng.randrange(0, w)
            y = rng.randrange(int(horizon * 0.58), max(int(horizon * 0.78), int(horizon * 0.59) + 1))
            c = rng.choice((WHITE, GOLD, CYAN, (214, 83, 83), (68, 112, 194)))
            pygame.draw.circle(screen, c, (x, y), 2)
        # Light towers.
        for x in (int(w * 0.12), int(w * 0.88)):
            pygame.draw.rect(screen, (45, 49, 56), (x - 4, 20, 8, int(horizon * 0.55)))
            pygame.draw.rect(screen, (235, 236, 220), (x - 34, 18, 68, 18), border_radius=3)

    def draw_batting_camera(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        horizon = int(h * 0.46)
        self.draw_sky_stadium(screen, horizon)
        # Perspective field.
        pygame.draw.polygon(screen, GREEN_3, [(0, h), (int(w * 0.31), horizon), (int(w * 0.69), horizon), (w, h)])
        for i in range(8):
            x0 = int(w * (0.02 + i * 0.125))
            x1 = int(w * (0.25 + i * 0.063))
            pygame.draw.polygon(screen, GREEN if i % 2 == 0 else GREEN_2, [(x0, h), (x0 + int(w * 0.125), h), (x1 + int(w * 0.063), horizon), (x1, horizon)])
        # Dirt lane and plate.
        pygame.draw.polygon(screen, DIRT, [(int(w * 0.27), h), (int(w * 0.43), horizon), (int(w * 0.57), horizon), (int(w * 0.73), h)])
        plate = [(w // 2, h - 22), (w // 2 - 38, h - 45), (w // 2 - 28, h - 68), (w // 2 + 28, h - 68), (w // 2 + 38, h - 45)]
        pygame.draw.polygon(screen, WHITE, plate)

        # Defensive players are visible beyond pitcher.
        fielders = {
            "3B": (0.32, 0.59), "SS": (0.41, 0.53), "2B": (0.59, 0.53), "1B": (0.68, 0.59),
            "LF": (0.25, 0.46), "CF": (0.50, 0.42), "RF": (0.75, 0.46),
        }
        for spot, (fx, fy) in fielders.items():
            depth = 0.24 if spot in {"LF", "CF", "RF"} else 0.31
            self.draw_player(screen, int(w * fx), int(h * fy), scale=depth, cpu=True, facing=-1)

        pitcher_x, pitcher_y = w // 2, int(h * 0.57)
        self.draw_player(screen, pitcher_x, pitcher_y, scale=0.42, cpu=True, facing=-1, pitching=True)

        # Large foreground hitter — the created player.
        batter_x = int(w * 0.23)
        batter_ground = h - 42
        swing_phase = min(1.0, self.swing_timer / 0.14) if self.swing_started else 0.0
        self.draw_player(screen, batter_x, batter_ground, scale=1.26, facing=1, batting=True, swing=swing_phase)
        catcher_x = int(w * 0.585)
        self.draw_player(screen, catcher_x, h - 52, scale=0.55, cpu=True, facing=-1)

        # Strike zone and PCI.
        zone = pygame.Rect(int(w * 0.46), int(h * 0.62), int(w * 0.105), int(h * 0.23))
        pygame.draw.rect(screen, (225, 230, 235), zone, width=2)
        pci_center = pygame.Vector2(zone.centerx + self.pci.x, zone.centery + self.pci.y)
        pygame.draw.arc(screen, CYAN, pygame.Rect(pci_center.x - 60, pci_center.y - 50, 120, 100), math.pi * 0.68, math.pi * 1.32, 4)
        pygame.draw.arc(screen, CYAN, pygame.Rect(pci_center.x - 60, pci_center.y - 50, 120, 100), math.pi * 1.68, math.pi * 2.32, 4)
        pygame.draw.circle(screen, WHITE, pci_center, 5, width=2)

        # Pitch from mound toward target.
        ball_start = pygame.Vector2(pitcher_x, pitcher_y - 20)
        target = pygame.Vector2(zone.centerx + self.current_pitch_location.x, zone.centery + self.current_pitch_location.y)
        t = min(1.0, self.pitch_progress)
        ball = ball_start.lerp(target, t)
        radius = max(5, int(5 + 6 * t))
        pygame.draw.circle(screen, WHITE, ball, radius)
        pygame.draw.arc(screen, RED, pygame.Rect(ball.x - radius, ball.y - radius, radius * 2, radius * 2), 0.2, 2.6, 2)
        pygame.draw.arc(screen, RED, pygame.Rect(ball.x - radius, ball.y - radius, radius * 2, radius * 2), 3.3, 5.7, 2)

        self.draw_player_card(screen)
        self.center_text(screen, "MOVE PCI: WASD / ARROWS     SWING: SPACE", self.smallfont, WHITE, h - 14)

    def draw_ball_in_play(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        self.draw_broadcast_field(screen)
        # CPU fielders run after the ball.
        for spot, pos in self.cpu_fielders.items():
            x, y, scale = self.field_to_screen(pos, screen)
            self.draw_player(screen, x, y, scale=scale, cpu=True, facing=1)
            if spot in {"LF", "CF", "RF"}:
                tag = self.tinyfont.render(spot, True, WHITE)
                screen.blit(tag, tag.get_rect(center=(x, y - int(120 * scale))))

        bx, by, _ = self.field_to_screen(self.bip_ball, screen)
        by -= int(self.bip_height * h * 0.85)
        pygame.draw.circle(screen, WHITE, (bx, by), 8)
        pygame.draw.arc(screen, RED, pygame.Rect(bx - 8, by - 8, 16, 16), 0.3, 2.4, 2)

        # Batter-runner moving around the bases so offense also stays visible.
        runner_pos = self.runner_path_position(self.runner_progress, self.runner_bases)
        rx, ry, rscale = self.field_to_screen(runner_pos, screen)
        self.draw_player(screen, rx, ry, scale=max(0.22, rscale * 0.82), cpu=False, facing=1, running=True)

        self.draw_scorebug(screen)
        banner = "BALL IN PLAY" if self.moment_state == "BALL_IN_PLAY" else self.current_message
        self.draw_message_bar(screen, banner)
        if self.moment_state == "BIP_RESULT":
            self.center_text(screen, "ENTER = NEXT PLAYER-LOCK MOMENT", self.smallfont, WHITE, h - 24)

    def draw_broadcast_field(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        screen.fill((7, 17, 29))
        # Full centered park.
        center = pygame.Vector2(w * 0.50, h * 0.91)
        fence_y = h * 0.12
        pygame.draw.polygon(screen, GREEN_3, [(int(w * 0.07), int(h * 0.80)), (int(w * 0.17), int(fence_y)), (int(w * 0.83), int(fence_y)), (int(w * 0.93), int(h * 0.80)), (int(center.x), int(h * 0.98))])
        # Grass mowing stripes.
        for i in range(10):
            x1 = w * (0.10 + i * 0.08)
            x2 = w * (0.17 + i * 0.066)
            pygame.draw.polygon(screen, GREEN if i % 2 == 0 else GREEN_2, [(int(x1), int(h * 0.80)), (int(x1 + w * 0.08), int(h * 0.80)), (int(x2 + w * 0.066), int(fence_y)), (int(x2), int(fence_y))])
        # Warning track and wall.
        pygame.draw.line(screen, DIRT_LIGHT, (int(w * 0.17), int(fence_y)), (int(w * 0.83), int(fence_y)), 15)
        pygame.draw.line(screen, SEA_DARK, (int(w * 0.17), int(fence_y - 8)), (int(w * 0.83), int(fence_y - 8)), 18)
        # Diamond dirt.
        home = pygame.Vector2(w * 0.50, h * 0.88)
        first = pygame.Vector2(w * 0.67, h * 0.68)
        second = pygame.Vector2(w * 0.50, h * 0.52)
        third = pygame.Vector2(w * 0.33, h * 0.68)
        pygame.draw.polygon(screen, DIRT, [home, first, second, third])
        pygame.draw.polygon(screen, GREEN_3, [home.lerp(second, 0.18), first.lerp(third, 0.22), second.lerp(home, 0.18), third.lerp(first, 0.22)])
        for base in (home, first, second, third):
            pygame.draw.rect(screen, WHITE, pygame.Rect(int(base.x - 6), int(base.y - 6), 12, 12))
        # Crowd dots / scoreboard.
        pygame.draw.rect(screen, (12, 18, 26), (0, 0, w, int(h * 0.115)))
        rng = random.Random(42)
        for _ in range(170):
            pygame.draw.circle(screen, rng.choice((WHITE, GOLD, CYAN, RED, (92, 130, 195))), (rng.randrange(0, w), rng.randrange(10, max(11, int(h * 0.105)))), 2)

    def field_to_screen(self, pos: pygame.Vector2, screen: pygame.Surface) -> tuple[int, int, float]:
        w, h = screen.get_size()
        # pos y: 0 outfield, 1 home. Perspective scaling increases toward home.
        y = h * (0.16 + pos.y * 0.72)
        perspective = 0.48 + pos.y * 0.75
        x = w * 0.50 + (pos.x - 0.50) * w * (0.72 * perspective)
        scale = 0.24 + pos.y * 0.34
        return int(x), int(y), scale

    def runner_path_position(self, progress: float, bases: int) -> pygame.Vector2:
        points = [
            pygame.Vector2(0.50, 0.86),
            pygame.Vector2(0.66, 0.67),
            pygame.Vector2(0.50, 0.51),
            pygame.Vector2(0.34, 0.67),
            pygame.Vector2(0.50, 0.86),
        ]
        total_segments = max(1, bases)
        p = min(total_segments - 0.001, progress * total_segments)
        seg = int(p)
        local = p - seg
        return points[seg].lerp(points[seg + 1], local)

    def draw_fielding_camera(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        self.draw_broadcast_field(screen)
        # Landing circle.
        tx, ty, _ = self.field_to_screen(self.field_target, screen)
        pulse = 28 + int(math.sin(self.anim_time * 6) * 5)
        pygame.draw.circle(screen, GOLD, (tx, ty), pulse, width=3)
        pygame.draw.circle(screen, GOLD, (tx, ty), 5)

        # Everyone is visible; only created player is user-controlled.
        for spot, pos in self.fielders.items():
            x, y, scale = self.field_to_screen(pos, screen)
            is_user = spot == self.user_field_position
            self.draw_player(screen, x, y, scale=scale * (1.08 if is_user else 1.0), cpu=not is_user, facing=1, running=True)
            if is_user:
                pygame.draw.circle(screen, CYAN, (x, y - int(105 * scale)), 15, width=3)
                label = self.tinyfont.render("YOU", True, CYAN)
                screen.blit(label, label.get_rect(center=(x, y - int(135 * scale))))

        bx, by, _ = self.field_to_screen(self.field_ball, screen)
        by -= int(self.field_height * h * 0.80)
        pygame.draw.circle(screen, WHITE, (bx, by), 8)
        pygame.draw.arc(screen, RED, pygame.Rect(bx - 8, by - 8, 16, 16), 0.2, 2.5, 2)

        self.draw_scorebug(screen)
        self.draw_message_bar(screen, self.current_message or "READ THE BALL — RUN TO THE GOLD CIRCLE")
        self.center_text(screen, "MOVE: WASD / ARROWS   SPRINT: SHIFT   CATCH / DIVE: SPACE", self.smallfont, WHITE, h - 24)

    def draw_pitching_camera(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        horizon = int(h * 0.44)
        self.draw_sky_stadium(screen, horizon)
        pygame.draw.polygon(screen, GREEN_3, [(0, h), (int(w * 0.28), horizon), (int(w * 0.72), horizon), (w, h)])
        # Defense visible behind pitcher.
        defense = {"3B": (0.25, 0.58), "SS": (0.38, 0.52), "2B": (0.62, 0.52), "1B": (0.75, 0.58), "LF": (0.20, 0.46), "CF": (0.50, 0.41), "RF": (0.80, 0.46)}
        for _, (fx, fy) in defense.items():
            self.draw_player(screen, int(w * fx), int(h * fy), scale=0.25, cpu=True, facing=1)
        # User pitcher foreground, hitter at plate.
        self.draw_player(screen, int(w * 0.35), h - 42, scale=0.76, cpu=False, facing=1, pitching=True)
        zone = pygame.Rect(int(w * 0.61), int(h * 0.48), int(w * 0.11), int(h * 0.26))
        pygame.draw.rect(screen, WHITE, zone, width=3)
        self.draw_player(screen, zone.right + 95, zone.bottom + 75, scale=0.52, cpu=True, facing=-1, batting=True)
        aim = pygame.Vector2(zone.centerx + self.pitch_aim.x, zone.centery + self.pitch_aim.y)
        pygame.draw.circle(screen, CYAN, aim, 20, width=3)
        pygame.draw.circle(screen, WHITE, aim, 4)
        self.draw_player_card(screen, pitcher=True)
        self.draw_scorebug(screen)
        if self.game_moments[self.moment_index]["type"] == "PITCH_FULL":
            self.center_text(
                screen,
                f"INNING {self.full_inning}  •  OUTS {self.full_outs}  •  COUNT {self.full_balls}-{self.full_strikes}  •  SCORE {self.full_us}-{self.full_them}",
                self.normalfont,
                GOLD,
                h - 54,
            )
        self.center_text(screen, "AIM: WASD / ARROWS     PITCH: SPACE", self.smallfont, WHITE, h - 24)

    def draw_running_camera(self, screen: pygame.Surface) -> None:
        self.draw_broadcast_field(screen)
        w, h = screen.get_size()
        runner = pygame.Vector2(0.58, 0.74)
        x, y, scale = self.field_to_screen(runner, screen)
        self.draw_player(screen, x, y, scale=scale * 1.2, cpu=False, facing=1, running=True)
        self.draw_scorebug(screen)
        self.center_text(screen, "1 = STEAL     2 = ADVANCE     3 = HOLD", self.headerfont, WHITE, int(h * 0.89))

    def draw_scorebug(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        rect = pygame.Rect(int(w * 0.68), 22, int(w * 0.29), 126)
        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        surf.fill((4, 14, 29, 232))
        screen.blit(surf, rect)
        pygame.draw.rect(screen, (70, 93, 119), rect, width=2, border_radius=8)
        screen.blit(
            self.smallfont.render(
                f"RAVENS  {self.career['record_wins']}     OPP  {self.career['record_losses']}",
                True,
                WHITE,
            ),
            (rect.x + 16, rect.y + 13),
        )
        event = self.current_event_name()
        screen.blit(self.headerfont.render(event[:31], True, GOLD), (rect.x + 16, rect.y + 42))
        if self.game_moments and self.game_moments[self.moment_index]["type"] == "PITCH_FULL":
            detail = f"INN {self.full_inning}  OUT {self.full_outs}  COUNT {self.full_balls}-{self.full_strikes}  {self.full_us}-{self.full_them}"
        else:
            detail = f"PLAYER LOCK  •  ENERGY {self.career['energy']}  •  PITCHES {self.pitch_count}"
        screen.blit(self.tinyfont.render(detail, True, CYAN), (rect.x + 16, rect.y + 88))

    def draw_player_card(self, screen: pygame.Surface, pitcher: bool = False) -> None:
        w, h = screen.get_size()
        rect = pygame.Rect(24, 22, int(w * 0.29), 122)
        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        surf.fill((4, 14, 29, 225))
        screen.blit(surf, rect)
        pygame.draw.rect(screen, SEA, rect, width=2, border_radius=8)
        name = f"{self.career['first_name'].upper()} {self.career['last_name'].upper()}"
        screen.blit(self.headerfont.render(f"#{self.career['number']}  {name}", True, WHITE), (rect.x + 16, rect.y + 13))
        stats = self.career["stats"]
        if pitcher:
            line = f"SP  •  K {stats.get('strikeouts', 0)}  •  IP {stats.get('innings_pitched', 0.0)}"
        else:
            line = f"{self.career['position']}  •  AVG {stats['avg']:.3f}  •  HR {stats['hr']}  •  RBI {stats['rbi']}"
        screen.blit(self.normalfont.render(line, True, CYAN), (rect.x + 16, rect.y + 55))
        screen.blit(self.smallfont.render(self.career["archetype"], True, GOLD), (rect.x + 16, rect.y + 88))

    def draw_message_bar(self, screen: pygame.Surface, message: str) -> None:
        w, h = screen.get_size()
        rect = pygame.Rect(int(w * 0.18), h - 72, int(w * 0.64), 46)
        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        surf.fill((3, 13, 27, 224))
        screen.blit(surf, rect)
        pygame.draw.rect(screen, (65, 91, 119), rect, width=2, border_radius=8)
        text = self.normalfont.render(message, True, GOLD)
        if text.get_width() > rect.width - 26:
            text = self.smallfont.render(message, True, GOLD)
        screen.blit(text, text.get_rect(center=rect.center))

    def draw_postgame(self, screen: pygame.Surface) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, "POSTGAME RESULTS", self.titlefont, WHITE, 55)
        panel = pygame.Rect(int(w * 0.20), int(h * 0.16), int(w * 0.60), int(h * 0.68))
        self.panel(screen, panel, True)
        stats = self.career["stats"]
        rows = [
            ("DAY", "ROTATION REST" if self.last_result.get("rest_day") else "PLAYER-LOCK GAME"),
            ("TEAM RESULT", "WIN" if self.last_result.get("won") else "LOSS"),
            ("AVG", f"{stats['avg']:.3f}"),
            ("H / HR / RBI", f"{stats['hits']} / {stats['hr']} / {stats['rbi']}"),
            ("PITCHING K", str(stats.get("strikeouts", 0))),
            ("XP", f"+{self.last_result.get('xp', 0)}"),
            ("COACH TRUST", f"+{self.last_result.get('trust', 0)}"),
            ("DRAFT STOCK", f"+{self.last_result.get('draft', 0)}"),
            ("TOKEN", "+1" if self.last_result.get("token") else "0"),
        ]
        y = panel.y + 35
        for label, value in rows:
            screen.blit(self.normalfont.render(label, True, GRAY), (panel.x + 50, y))
            txt = self.headerfont.render(value, True, GOLD)
            screen.blit(txt, (panel.right - txt.get_width() - 50, y - 3))
            y += 46
        self.center_text(screen, "ENTER = RETURN TO CAREER HUB", self.normalfont, WHITE, panel.bottom - 30)

    def draw_phone(self, screen: pygame.Surface) -> None:
        lines = ["MESSAGES"] + self.career["notifications"][:10]
        self.draw_list(screen, "PHONE", lines)

    def draw_stats(self, screen: pygame.Surface) -> None:
        s = self.career["stats"]
        lines = [
            f"Games: {s['games']}", f"At Bats: {s['ab']}", f"Hits: {s['hits']}", f"Average: {s['avg']:.3f}",
            f"Home Runs: {s['hr']}", f"Doubles: {s['doubles']}", f"Triples: {s['triples']}", f"RBI: {s['rbi']}",
            f"Walks: {s.get('bb', 0)}", f"Stolen Bases: {s['sb']}", f"Pitching Appearances: {s['pitching_appearances']}",
            f"Strikeouts: {s['strikeouts']}", f"Innings Pitched: {s['innings_pitched']}",
        ]
        self.draw_list(screen, "CAREER STATS", lines)

    def draw_schedule(self, screen: pygame.Surface) -> None:
        role = self.career.get("role", "TWO-WAY PLAYER")
        lines = [
            "REGULAR HIGH-SCHOOL SEASON — 4 GAMES",
            "1. Season Opener",
            "2. Rivalry Night",
            "3. Scout Showcase",
            "4. State Championship",
            "",
            "DIAMOND 1250 QUALIFIER — 2 GAMES",
            "Qualifier Game 1",
            "Qualifier Game 2",
            "",
            "DIAMOND 1250 TOURNAMENT",
            "Your created player starts every tournament game.",
        ]
        if role in {"STARTING PITCHER", "TWO-WAY PLAYER"}:
            lines.extend([
                "Regular pitching starts: Games 1 & 4. Qualifier: Game 2.",
                "Diamond 1250: choose moments or the entire 7-inning start.",
            ])
        self.draw_list(screen, "CAREER SCHEDULE", lines)

    def draw_list(self, screen: pygame.Surface, title: str, lines: list[str]) -> None:
        self.background(screen)
        w, h = screen.get_size()
        self.center_text(screen, title, self.titlefont, WHITE, 58)
        panel = pygame.Rect(int(w * 0.18), int(h * 0.15), int(w * 0.64), int(h * 0.72))
        self.panel(screen, panel, False)
        y = panel.y + 38
        for item in lines[:14]:
            for line in self.wrap(str(item), panel.width - 70, self.normalfont):
                screen.blit(self.normalfont.render(line, True, WHITE), (panel.x + 35, y))
                y += 28
            y += 9
        self.center_text(screen, "ENTER / ESC = BACK", self.smallfont, GOLD, panel.bottom - 28)

    # ------------------------------------------------------------------
    # Player and UI drawing
    # ------------------------------------------------------------------
    def draw_player(
        self,
        screen: pygame.Surface,
        x: int,
        ground_y: int,
        *,
        scale: float = 1.0,
        cpu: bool = False,
        facing: int = 1,
        batting: bool = False,
        pitching: bool = False,
        running: bool = False,
        swing: float = 0.0,
    ) -> None:
        """Original layered human-shaped baseball player."""
        skin = (201, 151, 111) if not cpu else (188, 137, 99)
        jersey = (17, 126, 118) if not cpu else (225, 229, 235)
        jersey_shadow = (7, 83, 82) if not cpu else (155, 163, 175)
        trim = GOLD if not cpu else (54, 88, 171)
        pants = (239, 240, 239) if not cpu else (225, 228, 233)
        socks = (16, 41, 72) if not cpu else (52, 73, 119)
        helmet = (7, 32, 60) if not cpu else (39, 63, 123)
        outline = (1, 6, 12)

        def s(v: float) -> int:
            return max(1, int(v * scale))

        # Animation offsets.
        bob = int(math.sin(self.anim_time * 3.0) * 2 * scale)
        run = math.sin(self.anim_time * 10.0) if running else 0.0
        leg_swing = int(18 * run * scale)
        arm_swing = int(13 * run * scale)
        gy = ground_y + bob

        # Shadow.
        pygame.draw.ellipse(screen, (0, 0, 0), pygame.Rect(x - s(46), gy - s(10), s(92), s(18)))

        hip_y = gy - s(94)
        shoulder_y = gy - s(171)
        neck_y = shoulder_y - s(18)
        head_y = gy - s(226)

        # Legs with separate upper/lower forms.
        left_knee = (x - s(20) + leg_swing, gy - s(52))
        right_knee = (x + s(20) - leg_swing, gy - s(52))
        left_foot = (x - s(28) - leg_swing, gy - s(7))
        right_foot = (x + s(28) + leg_swing, gy - s(7))
        pygame.draw.line(screen, socks, (x - s(17), hip_y), left_knee, s(24))
        pygame.draw.line(screen, socks, left_knee, left_foot, s(20))
        pygame.draw.line(screen, socks, (x + s(17), hip_y), right_knee, s(24))
        pygame.draw.line(screen, socks, right_knee, right_foot, s(20))
        pygame.draw.line(screen, pants, (x - s(17), hip_y), left_knee, s(18))
        pygame.draw.line(screen, pants, (x + s(17), hip_y), right_knee, s(18))
        pygame.draw.line(screen, outline, (left_foot[0] - s(13), left_foot[1]), (left_foot[0] + s(13), left_foot[1]), s(9))
        pygame.draw.line(screen, outline, (right_foot[0] - s(13), right_foot[1]), (right_foot[0] + s(13), right_foot[1]), s(9))

        # Belt and torso shape.
        body = [
            (x - s(42), shoulder_y + s(8)),
            (x + s(42), shoulder_y + s(8)),
            (x + s(36), hip_y + s(5)),
            (x - s(36), hip_y + s(5)),
        ]
        pygame.draw.polygon(screen, outline, [(px + (s(3) if px > x else -s(3)), py) for px, py in body])
        pygame.draw.polygon(screen, jersey_shadow, body)
        inner = [(x - s(36), shoulder_y + s(12)), (x + s(36), shoulder_y + s(12)), (x + s(31), hip_y), (x - s(31), hip_y)]
        pygame.draw.polygon(screen, jersey, inner)
        pygame.draw.rect(screen, outline, pygame.Rect(x - s(36), hip_y - s(4), s(72), s(10)))
        pygame.draw.rect(screen, trim, pygame.Rect(x - s(33), hip_y - s(2), s(66), s(5)))

        # Arms. Batter gets a more realistic connected swing pose.
        if batting:
            swing_angle = -1.05 + swing * 1.75
            hand_x = x + int(math.cos(swing_angle) * s(52)) * facing
            hand_y = shoulder_y + s(47) + int(math.sin(swing_angle) * s(32))
            back_hand_x = hand_x - s(10) * facing
            back_hand_y = hand_y + s(4)
            pygame.draw.line(screen, jersey_shadow, (x - s(33) * facing, shoulder_y + s(25)), (back_hand_x, back_hand_y), s(18))
            pygame.draw.line(screen, skin, (back_hand_x, back_hand_y), (hand_x, hand_y), s(12))
            pygame.draw.line(screen, jersey, (x + s(33) * facing, shoulder_y + s(25)), (hand_x, hand_y), s(18))
            bat_len = s(118)
            bat_angle = -1.15 + swing * 2.05
            bat_end = (hand_x + int(math.cos(bat_angle) * bat_len) * facing, hand_y + int(math.sin(bat_angle) * bat_len))
            pygame.draw.line(screen, outline, (hand_x, hand_y), bat_end, s(13))
            pygame.draw.line(screen, (184, 128, 70), (hand_x, hand_y), bat_end, s(8))
        elif pitching:
            phase = (math.sin(self.anim_time * 3.2) + 1) / 2
            glove = (x - s(58) * facing, shoulder_y + s(42))
            hand = (x + s(52) * facing, shoulder_y + s(20) - int(phase * s(30)))
            pygame.draw.line(screen, jersey_shadow, (x - s(34) * facing, shoulder_y + s(22)), glove, s(18))
            pygame.draw.line(screen, jersey, (x + s(34) * facing, shoulder_y + s(22)), hand, s(18))
            pygame.draw.circle(screen, (92, 54, 29), glove, s(12))
            pygame.draw.circle(screen, skin, hand, s(7))
        else:
            left_hand = (x - s(60) + arm_swing, shoulder_y + s(65))
            right_hand = (x + s(60) - arm_swing, shoulder_y + s(65))
            pygame.draw.line(screen, jersey_shadow, (x - s(34), shoulder_y + s(23)), left_hand, s(18))
            pygame.draw.line(screen, jersey, (x + s(34), shoulder_y + s(23)), right_hand, s(18))
            pygame.draw.circle(screen, (95, 57, 31), left_hand, s(12))
            pygame.draw.circle(screen, skin, right_hand, s(7))

        # Neck/head/ears.
        pygame.draw.rect(screen, skin, pygame.Rect(x - s(10), neck_y, s(20), s(26)), border_radius=s(5))
        pygame.draw.ellipse(screen, outline, pygame.Rect(x - s(35), head_y - s(34), s(70), s(74)))
        pygame.draw.ellipse(screen, skin, pygame.Rect(x - s(31), head_y - s(30), s(62), s(66)))
        pygame.draw.circle(screen, skin, (x - s(31), head_y + s(1)), s(6))
        pygame.draw.circle(screen, skin, (x + s(31), head_y + s(1)), s(6))
        # Hair / helmet.
        pygame.draw.arc(screen, helmet, pygame.Rect(x - s(34), head_y - s(37), s(68), s(50)), math.pi, math.pi * 2, s(15))
        if batting:
            pygame.draw.arc(screen, helmet, pygame.Rect(x - s(38), head_y - s(40), s(76), s(64)), math.pi * 0.95, math.pi * 2.05, s(13))
            pygame.draw.line(screen, helmet, (x + s(12) * facing, head_y - s(23)), (x + s(38) * facing, head_y - s(18)), s(8))
        else:
            pygame.draw.line(screen, helmet, (x, head_y - s(26)), (x + s(31) * facing, head_y - s(21)), s(7))
        # Face.
        pygame.draw.line(screen, outline, (x - s(13), head_y - s(2)), (x - s(5), head_y - s(3)), s(2))
        pygame.draw.line(screen, outline, (x + s(5), head_y - s(3)), (x + s(13), head_y - s(2)), s(2))
        pygame.draw.circle(screen, outline, (x - s(9), head_y + s(1)), s(2))
        pygame.draw.circle(screen, outline, (x + s(9), head_y + s(1)), s(2))
        pygame.draw.line(screen, (132, 87, 61), (x, head_y + s(3)), (x - s(2), head_y + s(11)), s(2))
        pygame.draw.arc(screen, outline, pygame.Rect(x - s(11), head_y + s(9), s(22), s(13)), 0, math.pi, s(2))

        pygame.draw.arc(screen, trim, pygame.Rect(x - s(17), shoulder_y + s(6), s(34), s(20)), 0.15, math.pi - 0.15, s(2))
        pygame.draw.line(screen, trim, (x, shoulder_y + s(18)), (x, hip_y - s(8)), s(2))
        for button_y in (shoulder_y + s(34), shoulder_y + s(50), shoulder_y + s(66)):
            pygame.draw.circle(screen, WHITE if not cpu else trim, (x, button_y), s(2))

        # Jersey number.
        font = pygame.font.SysFont("arialblack", max(9, s(24)), bold=True)
        number = font.render(str(self.career.get("number", 18)) if not cpu else "7", True, trim)
        screen.blit(number, number.get_rect(center=(x, shoulder_y + s(51))))

    def draw_player_closeup(self, screen: pygame.Surface, x: int, ground_y: int, *, scale: float, batting: bool) -> None:
        self.draw_player(screen, x, ground_y, scale=scale, cpu=False, facing=1, batting=batting)

    def draw_coach_portrait(self, screen: pygame.Surface, x: int, y: int) -> None:
        pygame.draw.circle(screen, (205, 157, 114), (x, y), 55)
        pygame.draw.arc(screen, (22, 29, 37), pygame.Rect(x - 58, y - 64, 116, 75), math.pi, math.pi * 2, 20)
        pygame.draw.circle(screen, INK, (x - 18, y - 4), 4)
        pygame.draw.circle(screen, INK, (x + 18, y - 4), 4)
        pygame.draw.arc(screen, INK, pygame.Rect(x - 18, y + 12, 36, 22), math.pi, math.pi * 2, 4)
        pygame.draw.rect(screen, SEA_DARK, pygame.Rect(x - 65, y + 58, 130, 95), border_radius=25)

    def draw_rating_bar(self, screen: pygame.Surface, x: int, y: int, width: int, label: str, value: int) -> None:
        screen.blit(self.smallfont.render(label, True, GRAY), (x, y))
        bar_x = x + 55
        bar_w = width - 95
        pygame.draw.rect(screen, (36, 56, 76), pygame.Rect(bar_x, y + 2, bar_w, 14), border_radius=7)
        pygame.draw.rect(screen, CYAN if value >= 80 else GOLD, pygame.Rect(bar_x, y + 2, int(bar_w * value / 100), 14), border_radius=7)
        screen.blit(self.smallfont.render(str(value), True, WHITE), (x + width - 32, y))

    def panel(self, screen: pygame.Surface, rect: pygame.Rect, selected: bool) -> None:
        pygame.draw.rect(screen, PANEL, rect, border_radius=16)
        pygame.draw.rect(screen, GOLD if selected else (65, 89, 116), rect, width=3 if selected else 2, border_radius=16)

    def button(self, screen: pygame.Surface, rect: pygame.Rect, text: str, selected: bool) -> None:
        pygame.draw.rect(screen, BLUE if selected else PANEL_2, rect, border_radius=9)
        pygame.draw.rect(screen, GOLD if selected else (67, 93, 122), rect, width=3 if selected else 1, border_radius=9)
        font = self.normalfont if self.normalfont.size(text)[0] <= rect.width - 20 else self.smallfont
        label = font.render(text, True, WHITE)
        screen.blit(label, label.get_rect(center=rect.center))

    def section(self, screen: pygame.Surface, rect: pygame.Rect, title: str) -> None:
        screen.blit(self.headerfont.render(title, True, GOLD), (rect.x + 18, rect.y + 18))

    def center_text(self, screen: pygame.Surface, text: str, font: pygame.font.Font, color: tuple[int, int, int], y: float) -> None:
        rendered = font.render(text, True, color)
        screen.blit(rendered, rendered.get_rect(center=(screen.get_width() // 2, int(y))))

    def wrap(self, text: str, max_width: int, font: pygame.font.Font) -> list[str]:
        words = str(text).split()
        lines: list[str] = []
        current = ""
        for word in words:
            test = (current + " " + word).strip()
            if font.size(test)[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines
