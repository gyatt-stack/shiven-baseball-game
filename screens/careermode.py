"""Career flow, including compatibility with the three original local slots."""

from __future__ import annotations

import copy
import json
from typing import Any

import pygame

from career import progression as prog
from career.cage import Cage
from career.playerlock import PlayerLock
from data.storage import SAVE, read, save, try_save
from data.teams import getteam
from ui import style as u
from ui.career import draw_career

SAVE_DIR = SAVE
LEGACY_SAVE = SAVE_DIR / "career.json"
SLOT_PATHS = [SAVE_DIR / f"career_slot_{i}.json" for i in range(1, 4)]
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
    "Opening Round",
    "Round of 512",
    "Round of 256",
    "Round of 128",
    "Round of 64",
    "Round of 32",
    "Sweet 16",
    "Elite 8",
    "Final Four",
    "National Championship",
]

ROLE_OPTIONS = [
    ("POSITION PLAYER", "CF", "2B", "CONTACT MACHINE"),
    ("STARTING PITCHER", "SP", "CF", "ACE PITCHER"),
    ("TWO-WAY PLAYER", "CF", "SP", "TWO-WAY SUPERSTAR"),
]

ARCHETYPES = {
    "POWER SLUGGER": {"CON": 70, "POW": 88, "SPD": 58, "FLD": 67, "ARM": 78, "VEL": 55, "CTL": 55},
    "CONTACT MACHINE": {
        "CON": 88,
        "POW": 69,
        "SPD": 72,
        "FLD": 75,
        "ARM": 70,
        "VEL": 50,
        "CTL": 55,
    },
    "SPEED DEMON": {"CON": 76, "POW": 58, "SPD": 92, "FLD": 80, "ARM": 68, "VEL": 50, "CTL": 50},
    "DEFENSIVE WIZARD": {
        "CON": 69,
        "POW": 62,
        "SPD": 80,
        "FLD": 94,
        "ARM": 87,
        "VEL": 55,
        "CTL": 55,
    },
    "ACE PITCHER": {"CON": 48, "POW": 45, "SPD": 62, "FLD": 72, "ARM": 90, "VEL": 92, "CTL": 78},
    "CONTROL PITCHER": {
        "CON": 50,
        "POW": 45,
        "SPD": 60,
        "FLD": 73,
        "ARM": 82,
        "VEL": 80,
        "CTL": 94,
    },
    "TWO-WAY SUPERSTAR": {
        "CON": 78,
        "POW": 80,
        "SPD": 78,
        "FLD": 80,
        "ARM": 88,
        "VEL": 88,
        "CTL": 78,
    },
}

PRACTICE_OPTIONS = [
    ("BATTING CAGE", "+1 contact", 15, 35),
    ("FIELDING DRILLS", "+1 fielding", 15, 35),
    ("BASERUNNING", "+1 speed", 12, 30),
    ("BULLPEN SESSION", "+1 control", 18, 40),
    ("WEIGHT ROOM", "+1 power", 18, 40),
    ("FILM STUDY", "Study opponents for XP only", 8, 25),
    ("RECOVERY", "Recover up to 30 energy", -30, 10),
    ("BACK", "Return to the Career Hub", 0, 0),
]


class CareerModeScreen:
    def __init__(self, game: Any):
        self.game = game
        self.audio = game.audio

        self.stage = "SLOT_SELECT"
        self.selected = 0
        self.slot_index: int | None = None
        self.career = self.default_career()
        self.current_message = ""
        self.last_result: dict[str, Any] = {}
        self.confirm_delete = False

        self.slot_data: list[dict[str, Any] | None] = [None, None, None]

        self.create_fields = [
            "FIRST NAME",
            "LAST NAME",
            "JERSEY NUMBER",
            "ROLE",
            "POSITION",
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
            "UPGRADES",
            "SAVE",
            "EXIT TO CAREER SLOTS",
        ]
        self.practice_selected = 0

        self.position_index = 0
        self.positions = ["CF", "2B", "SS", "RF", "LF", "1B", "3B"]
        self.upgrade_index = 0
        try:
            self.import_legacy_save()
        except OSError:
            self.game.notify("Career saves unavailable. Check folder permissions.")
        self.refresh_slots()

    def default_career(self) -> dict[str, Any]:
        return {
            "save_version": 4,
            "phase_wins": 0,
            "phase_points": 0,
            "year": 1,
            "titles": 0,
            "training": dict.fromkeys(prog.SKILLS, 0),
            "college_grad": False,
            "first_name": "Shiven",
            "last_name": "Storm",
            "number": 18,
            "bats": "R",
            "campus": "UNI",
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
                "bat_k": 0,
                "catches": 0,
                "hits_allowed": 0,
                "pitch_outs": 0,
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
        if not isinstance(data, dict) or not data:
            raise ValueError("Empty career")
        merged = copy.deepcopy(self.default_career())
        for key, default in merged.items():
            if key in data and type(data[key]) is not type(default):
                raise ValueError(key)
        for key, default in merged["stats"].items():
            value = data.get("stats", {}).get(key, default)
            if type(value) is not type(default) and not (
                isinstance(default, float) and type(value) is int
            ):
                raise ValueError(key)
        if not all(isinstance(v, str) for v in data.get("notifications", [])):
            raise ValueError("messages")
        if not 0 <= data.get("energy", 100) <= 100:
            raise ValueError("energy")
        if data.get("career_phase") in (*prog.LEVELS, "OFFSEASON", "POSTSEASON"):
            if not getteam(data.get("club")) or not isinstance(data.get("team"), str):
                raise ValueError("club")
        for key, value in data.items():
            if key == "stats" and isinstance(value, dict):
                merged["stats"].update(value)
            else:
                merged[key] = value
        if "stats" in data and not isinstance(data["stats"], dict):
            raise ValueError("Invalid statistics")
        if "pitch_outs" not in data.get("stats", {}):
            ip = float(merged["stats"]["innings_pitched"])
            merged["stats"]["pitch_outs"] = int(ip) * 3 + min(2, round(ip % 1 * 10))
        if merged["career_phase"] == "COLLEGE":
            campus = prog.college(merged)
            merged["school"] = campus["city"] + " " + campus["name"]
        if merged["bats"] not in ("R", "L"):
            merged["bats"] = "R"
        if merged["archetype"] not in ARCHETYPES:
            merged["archetype"] = "TWO-WAY SUPERSTAR"
        if "role" not in data and data.get("position") == "SP":
            merged["role"] = "STARTING PITCHER"
        if merged["career_phase"] not in prog.STOPS:
            merged["career_phase"] = "REGULAR"
        if merged["career_phase"] == "DIAMOND1250":
            merged["season_game"] = max(1, min(10, int(merged["diamond_round"])))
        elif merged["career_phase"] == "REGULAR" and merged["season_game"] > 4:
            merged.update(career_phase="DECISION", season_game=1)
        if not isinstance(merged["training"], dict):
            raise ValueError("Invalid training values")
        merged["training"] = {k: max(0, int(merged["training"].get(k, 0))) for k in prog.SKILLS}
        if not merged.get("notifications"):
            merged["notifications"] = ["Ready for your next game."]
        if not isinstance(merged["notifications"], list):
            raise ValueError("Invalid messages")
        merged["save_version"] = 4
        return merged

    def import_legacy_save(self) -> None:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        marker = SAVE_DIR / ".legacy-imported"
        if marker.exists():
            return
        if SLOT_PATHS[0].exists() or SLOT_PATHS[0].with_suffix(".bak").exists():
            marker.touch()
            return
        if not LEGACY_SAVE.exists():
            return
        try:
            old = json.loads(LEGACY_SAVE.read_text(encoding="utf-8"))
            save(SLOT_PATHS[0], self.merge_defaults(old))
            (SAVE_DIR / ".legacy-imported").touch()
        except Exception as error:
            print("Legacy career import skipped:", error)

    def refresh_slots(self) -> None:
        self.slot_data = []
        self.bad_slots = set()
        for path in SLOT_PATHS:
            data = read(path, {}, self.merge_defaults, self.game.notify)
            if not data and (path.exists() or path.with_suffix(".bak").exists()):
                self.bad_slots.add(len(self.slot_data))
            self.slot_data.append(self.merge_defaults(data) if data else None)

    def save(self) -> bool:
        if self.slot_index is None:
            return False
        if self.stage not in {"SLOT_SELECT", "CREATE", "GAME"}:
            self.career["last_stage"] = self.stage
        if not try_save(
            SLOT_PATHS[self.slot_index], self.career, self.merge_defaults, self.game.notify
        ):
            return False
        self.refresh_slots()
        return True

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
        self.position_index = 0
        self.stage = "CREATE"
        self.current_message = ""

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    def handleevent(self, event):
        if self.stage == "CAGE":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.audio.scene(False)
                self.stage = "PRACTICE"
                self.current_message = "Drill cancelled. No workout used."
            else:
                self.session.handle(event)
            return
        if self.stage == "GAME":
            if self.session.handle(event) == "ABANDON":
                self.audio.scene(False)
                self.stage = "HUB"
                self.selected = 0
                self.current_message = "Game discarded. Career stats unchanged."
            return
        if event.type != pygame.KEYDOWN:
            return
        if self.stage in ("STATS", "PHONE", "SCHEDULE"):
            if event.key in u.BACK + u.OK:
                self.stage = "HUB"
            return
        getattr(self, "handle_" + self.stage.lower())(event)

    def nav_sound(self) -> None:
        self.audio.play("menu_move")

    def select_sound(self) -> None:
        self.audio.play("menu_select")

    def handle_slot_select(self, event: pygame.event.Event) -> None:
        if self.confirm_delete:
            if event.key in (pygame.K_ESCAPE, pygame.K_n):
                self.confirm_delete = False
            elif event.key == pygame.K_y:
                path = SLOT_PATHS[self.selected]
                try:
                    if self.selected == 0:
                        (SAVE_DIR / ".legacy-imported").touch()
                    path.with_suffix(".bak").unlink(missing_ok=True)
                    path.unlink(missing_ok=True)
                except OSError:
                    self.game.notify("Unable to delete slot. Check file permissions.")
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
        elif (
            event.key == pygame.K_d
            and self.selected < 3
            and (self.slot_data[self.selected] is not None or self.selected in self.bad_slots)
        ):
            self.confirm_delete = True
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.select_sound()
            if self.selected == 3:
                self.game.changescreen("mainmenu")
            elif self.selected in self.bad_slots:
                return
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
            elif (
                getattr(event, "unicode", "")
                and event.unicode.isprintable()
                and len(self.name_buffer) < 18
            ):
                if event.unicode.isalpha() or event.unicode in " -'":
                    self.name_buffer += event.unicode
            return

        if event.key == pygame.K_TAB:
            self.career["bats"] = "L" if self.career["bats"] == "R" else "R"
            self.nav_sound()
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
                self.name_buffer = self.career[
                    "first_name" if field == "FIRST NAME" else "last_name"
                ]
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
        elif field == "POSITION" and self.role_index != 1:
            self.position_index = (self.position_index + direction) % len(self.positions)
        elif field == "ARCHETYPE":
            allowed = [range(4), range(4, 6), range(7)][self.role_index]
            self.archetype_index = allowed[
                (allowed.index(self.archetype_index) + direction) % len(allowed)
            ]
            self.career["archetype"] = self.archetype_names[self.archetype_index]
        self.nav_sound()

    def apply_role(self) -> None:
        role, position, secondary, default_arch = ROLE_OPTIONS[self.role_index]
        self.career["role"] = role
        self.career["position"] = (
            position if self.role_index == 1 else self.positions[self.position_index]
        )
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

    @property
    def ratings(self):
        base = ARCHETYPES[self.career["archetype"]]
        return {key: min(99, v + self.career["training"].get(key, 0)) for key, v in base.items()}

    @property
    def start_label(self):
        phase = self.career["career_phase"]
        if phase in ("DECISION", "DRAFT", "OFFSEASON"):
            return prog.STOPS[phase][0]
        if self.career["role"] == "STARTING PITCHER" and not self.scheduled():
            return "SIM REST DAY"
        return "PLAY NEXT GAME"

    @property
    def offers(self):
        phase = self.career["career_phase"]
        if phase == "DECISION":
            return prog.signing_options(self.career)
        if phase == "DRAFT":
            return ["ENTER THE DRAFT"]
        return ["RE-SIGN WITH " + self.career["club"]] + [
            "SIGN WITH " + t["fullname"].upper() for t in prog.offers(self.career)
        ]

    @property
    def event_name(self):
        phase = self.career["career_phase"]
        i = self.career["season_game"]
        stages = {
            "REGULAR": REGULAR_GAME_NAMES,
            "QUALIFIER": QUALIFIER_GAME_NAMES,
            "DIAMOND1250": DIAMOND_1250_ROUNDS,
        }
        if phase in stages:
            return stages[phase][min(len(stages[phase]), max(1, i)) - 1].upper()
        label, total = prog.STOPS[phase]
        return f"{label}   /   {i} OF {total}" if total else label

    def scheduled(self):
        d = self.career
        if d["role"] == "POSITION PLAYER":
            return False
        if d["career_phase"] in ("DIAMOND1250", "POSTSEASON"):
            return True
        if d["career_phase"] == "QUALIFIER":
            return d["season_game"] == 2
        return (d["season_game"] - 1) % 3 == 0

    def handle_hub(self, e):
        self.selected = u.nav(e.key, self.selected, len(self.hub_options))
        if e.key in u.BACK or (e.key in u.OK and self.selected == len(self.hub_options) - 1):
            if not self.save():
                return
            self.stage = "SLOT_SELECT"
            self.selected = 0
            return
        if e.key not in u.OK:
            return
        self.select_sound()
        self.current_message = ""
        option = self.hub_options[self.selected]
        if option == "PLAY NEXT GAME":
            if self.career["career_phase"] in ("DECISION", "DRAFT", "OFFSEASON"):
                self.stage = "OFFER"
            elif self.scheduled():
                self.stage = "PITCH_CHOICE"
            else:
                self.start_game(False)
        elif option == "SAVE":
            self.current_message = "Career saved" if self.save() else "Save failed. Try again."
        else:
            self.stage = option

    def handle_offer(self, e):
        self.selected = u.nav(e.key, self.selected, len(self.offers))
        if e.key in u.OK:
            prog.decide(self.career, self.selected)
            self.audio.play("roar" if self.career["career_phase"] == "A" else "cheer")
            self.selected = 0
            self.stage = "HUB"
            self.current_message = self.career["notifications"][0]
            self.save()
        elif e.key in u.BACK:
            self.stage = "HUB"
            self.selected = 0

    def handle_practice(self, e):
        self.practice_selected = u.nav(e.key, self.practice_selected, len(PRACTICE_OPTIONS))
        if e.key in u.BACK or (e.key in u.OK and self.practice_selected == 7):
            self.stage = "HUB"
            self.current_message = ""
            return
        play_cage = e.key == pygame.K_c and self.practice_selected == 0
        if e.key not in u.OK and not play_cage:
            return
        d = self.career
        name, _, cost, xp = PRACTICE_OPTIONS[self.practice_selected]
        if d["practice_used"]:
            self.current_message = (
                "One workout or recovery per game. Play to unlock the next session."
            )
            return
        if d["energy"] < cost:
            self.current_message = "Low energy. Pick recovery instead."
            return
        if cost < 0 and d["energy"] == 100:
            self.current_message = "Already at full energy."
            return
        if play_cage:
            self.session = Cage(self.game, d, self.ratings)
            self.audio.scene(True, self.session.venue)
            self.stage = "CAGE"
            return
        self.finish_workout(name, cost, xp)

    def finish_workout(self, name, cost, xp):
        d = self.career
        d["practice_used"] = True
        d["energy"] = min(100, d["energy"] - cost)
        d["tokens"] += (d["xp"] + xp) // 100 - d["xp"] // 100
        d["xp"] += xp
        boost = ["CON", "FLD", "SPD", "CTL", "POW", None, None][self.practice_selected]
        if boost and self.ratings[boost] < 99:
            d["training"][boost] += 1
        else:
            boost = None
        self.current_message = f"{name}   +{xp} XP" + ("    +1 " + boost if boost else "")
        prog.notice(d, self.current_message)
        self.save()

    def handle_upgrades(self, e):
        self.upgrade_index = u.nav(e.key, self.upgrade_index, len(prog.SKILLS))
        if e.key in u.BACK:
            self.stage = "HUB"
            self.current_message = ""
        elif e.key in u.OK:
            d = self.career
            skill = prog.SKILLS[self.upgrade_index]
            if d["tokens"] == 0:
                self.current_message = "Earn a training token every 100 XP."
            elif self.ratings[skill] >= 99:
                self.current_message = "This skill is already maxed."
            else:
                d["tokens"] -= 1
                d["training"][skill] += min(2, 99 - self.ratings[skill])
                self.current_message = f"{skill} improved to {self.ratings[skill]}"
                self.save()

    def handle_pitch_choice(self, e):
        self.selected = u.nav(e.key, self.selected, 2)
        if e.key in u.BACK:
            self.stage = "HUB"
            self.selected = 0
        elif e.key in u.OK:
            self.start_game(self.selected == 1)

    def start_game(self, full_pitch=False):
        self.session = PlayerLock(
            self.game, self.career, self.ratings, self.scheduled(), full_pitch
        )
        self.audio.scene(True, self.session.venue)
        self.stage = "GAME"

    def update(self, dt):
        if self.stage == "CAGE":
            drill = self.session
            drill.update(dt)
            if drill.done:
                self.audio.scene(False)
                self.stage = "PRACTICE"
                _, _, cost, xp = PRACTICE_OPTIONS[0]
                bonus = 15 if drill.contacts >= drill.goal else 0
                self.finish_workout(f"{drill.contacts}/{drill.total} FAIR", cost, xp + bonus)
            return
        if self.stage != "GAME":
            return
        self.session.update(dt)
        if self.session.done:
            self.audio.scene(False)
            before = self.career["career_phase"]
            titles = self.career["titles"]
            self.last_result = prog.record(self.career, self.session)
            if self.career["titles"] > titles:
                self.audio.play("roar", 1)
            elif (
                before != self.career["career_phase"] and self.career["career_phase"] in prog.LEVELS
            ):
                self.audio.play("cheer")
            self.stage = "POSTGAME"
            self.selected = 0
            self.saved_result = self.save()
            if (
                not self.session.simmed
                and not self.last_result["rest_day"]
                and (self.session.count or self.session.fielded)
            ):
                self.game.profile["credits"] += 1
                self.game.save()

    def handle_postgame(self, e):
        if e.key in u.OK + u.BACK:
            self.stage = "HUB"
            self.selected = 0
            self.current_message = self.career["notifications"][0]

    def draw(self, screen):
        if self.stage in ("GAME", "CAGE"):
            self.session.draw(screen)
        else:
            draw_career(self, screen, ROLE_OPTIONS, ARCHETYPES, PRACTICE_OPTIONS)
