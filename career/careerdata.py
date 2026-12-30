"""
Career data, saving, and progression helpers.
"""

import json
from pathlib import Path


SAVE_PATH = Path("saves") / "career.json"


ARCHETYPES = {
    "POWER SLUGGER": {
        "contact": 74,
        "power": 90,
        "speed": 55,
        "fielding": 62,
        "vision": 72,
        "reaction": 66,
        "arm_strength": 70,
        "arm_accuracy": 68,
        "velocity": 52,
        "control": 48,
        "break": 50,
        "stamina": 56,
    },
    "CONTACT MACHINE": {
        "contact": 90,
        "power": 70,
        "speed": 68,
        "fielding": 72,
        "vision": 82,
        "reaction": 70,
        "arm_strength": 64,
        "arm_accuracy": 70,
        "velocity": 50,
        "control": 52,
        "break": 50,
        "stamina": 56,
    },
    "SPEED DEMON": {
        "contact": 72,
        "power": 64,
        "speed": 92,
        "fielding": 82,
        "vision": 70,
        "reaction": 78,
        "arm_strength": 70,
        "arm_accuracy": 68,
        "velocity": 50,
        "control": 48,
        "break": 48,
        "stamina": 60,
    },
    "DEFENSIVE WIZARD": {
        "contact": 68,
        "power": 62,
        "speed": 76,
        "fielding": 92,
        "vision": 80,
        "reaction": 88,
        "arm_strength": 82,
        "arm_accuracy": 80,
        "velocity": 50,
        "control": 52,
        "break": 50,
        "stamina": 58,
    },
    "FIVE-TOOL SUPERSTAR": {
        "contact": 82,
        "power": 82,
        "speed": 82,
        "fielding": 82,
        "vision": 80,
        "reaction": 82,
        "arm_strength": 82,
        "arm_accuracy": 80,
        "velocity": 76,
        "control": 76,
        "break": 76,
        "stamina": 80,
    },
    "ACE PITCHER": {
        "contact": 40,
        "power": 46,
        "speed": 50,
        "fielding": 62,
        "vision": 65,
        "reaction": 70,
        "arm_strength": 82,
        "arm_accuracy": 78,
        "velocity": 90,
        "control": 86,
        "break": 84,
        "stamina": 88,
    },
    "CONTROL PITCHER": {
        "contact": 42,
        "power": 44,
        "speed": 48,
        "fielding": 60,
        "vision": 70,
        "reaction": 72,
        "arm_strength": 76,
        "arm_accuracy": 90,
        "velocity": 78,
        "control": 92,
        "break": 86,
        "stamina": 84,
    },
    "TWO-WAY SUPERSTAR": {
        "contact": 80,
        "power": 78,
        "speed": 78,
        "fielding": 78,
        "vision": 76,
        "reaction": 78,
        "arm_strength": 80,
        "arm_accuracy": 78,
        "velocity": 82,
        "control": 80,
        "break": 80,
        "stamina": 80,
    },
}

ARCHETYPE_DETAILS = {
    "POWER SLUGGER": {
        "description": "Elite power threat built to hit the ball into the seats.",
        "best_positions": ["1B", "LF", "RF", "DH"],
        "strengths": ["Power", "Vision", "Slugging"],
        "weaknesses": ["Range", "Speed", "Pitching"],
        "potential": 86,
    },
    "CONTACT MACHINE": {
        "description": "A pure hitter who finds gaps and keeps the lineup moving.",
        "best_positions": ["2B", "SS", "CF", "LF"],
        "strengths": ["Contact", "Vision", "Consistency"],
        "weaknesses": ["Power", "Arm Strength", "Pitching"],
        "potential": 88,
    },
    "SPEED DEMON": {
        "description": "A lightning-fast threat on the bases and in the field.",
        "best_positions": ["CF", "SS", "LF", "RF"],
        "strengths": ["Speed", "Stealing", "Range"],
        "weaknesses": ["Power", "Stamina", "Pitching"],
        "potential": 84,
    },
    "DEFENSIVE WIZARD": {
        "description": "A glove-first superstar who saves runs with elite defense.",
        "best_positions": ["SS", "2B", "3B", "CF"],
        "strengths": ["Fielding", "Reaction", "Arm Accuracy"],
        "weaknesses": ["Power", "Velocity", "Pitching"],
        "potential": 86,
    },
    "FIVE-TOOL SUPERSTAR": {
        "description": "A polished athlete with all the tools to dominate every frame.",
        "best_positions": ["CF", "3B", "RF", "SP"],
        "strengths": ["All-Around Skills", "Athleticism", "Potential"],
        "weaknesses": ["Specialization", "Workload", "Pressure"],
        "potential": 92,
    },
    "ACE PITCHER": {
        "description": "A devastating strike-thrower who controls the game from the bump.",
        "best_positions": ["SP"],
        "strengths": ["Velocity", "Control", "Stamina"],
        "weaknesses": ["Batting", "Speed", "Fielding"],
        "potential": 88,
    },
    "CONTROL PITCHER": {
        "description": "A crafty north-south thrower with elite command and movement.",
        "best_positions": ["SP"],
        "strengths": ["Control", "Break", "Location"],
        "weaknesses": ["Velocity", "Power", "Running"],
        "potential": 87,
    },
    "TWO-WAY SUPERSTAR": {
        "description": "A rare dual threat who can impact the game with both bat and arm.",
        "best_positions": ["SP", "CF", "RF", "3B"],
        "strengths": ["Versatility", "Athleticism", "Impact"],
        "weaknesses": ["Consistency", "Workload", "Specialization"],
        "potential": 90,
    },
}

HS_SCHEDULE = [
    "Season Opener",
    "Regional Rivalry",
    "Scout Showcase",
    "Conference Game",
    "Senior Night",
    "State Championship",
]


AGENTS = {
    "LOYAL AGENT": {
        "description": "Builds trust and long-term team relationships.",
        "trust": 2,
        "fans": 0,
        "tokens": 0,
    },
    "AGGRESSIVE AGENT": {
        "description": "Pushes for promotions, trades, and bigger contracts.",
        "trust": -1,
        "fans": 1,
        "tokens": 1,
    },
    "MARKETING AGENT": {
        "description": "Builds fans, endorsements, and equipment opportunities.",
        "trust": 0,
        "fans": 3,
        "tokens": 0,
    },
    "DEVELOPMENT AGENT": {
        "description": "Prioritizes playing time and faster improvement.",
        "trust": 1,
        "fans": 0,
        "tokens": 2,
    },
}


def overall(attributes):
    return round(sum(attributes.values()) / len(attributes))


def draft_tokens(pick):
    if pick <= 5:
        return 20
    if pick <= 15:
        return 18
    if pick <= 30:
        return 15
    if pick <= 60:
        return 12
    if pick <= 150:
        return 10
    if pick <= 300:
        return 7
    return 5


def new_career():
    return {
        "first_name": "Shiven",
        "last_name": "Storm",
        "nickname": "Storm",
        "name": "Shiven Storm",
        "number": 18,
        "position": "CF",
        "secondary": "SP",
        "bats": "R",
        "throws": "R",
        "height": "6'2\"",
        "weight": "205 lb",
        "body_type": "Athletic",
        "skin_tone": "Brown",
        "hair": "Black",
        "facial_hair": "None",
        "eye_color": "Hazel",
        "favorite_team": "Seattle Sea Dragons",
        "team_preference": "Seattle Sea Dragons",
        "walk_up_music": "Storm Surge",
        "batting_stance": "Balanced",
        "pitching_motion": "High Leg Lift",
        "archetype": "POWER SLUGGER",
        "agent": "LOYAL AGENT",
        "path": "HIGH SCHOOL",
        "level": "HIGH SCHOOL",
        "school": "River City High",
        "team": "River City Ravens",
        "draft_pick": 0,
        "draft_round": 0,
        "tokens": 0,
        "xp": 0,
        "fans": 100,
        "coach_trust": 50,
        "college_interest": 25,
        "scout_interest": 20,
        "draft_stock": 20,
        "energy": 100,
        "practice_used": False,
        "game_number": 1,
        "season_length": 6,
        "schedule": list(HS_SCHEDULE),
        "record": {"wins": 0, "losses": 0, "ties": 0},
        "next_opponent": "Lincoln High",
        "career_stage": "CREATE",
        "attributes": dict(ARCHETYPES["POWER SLUGGER"]),
        "stats": {
            "games": 0,
            "ab": 0,
            "hits": 0,
            "hr": 0,
            "rbi": 0,
            "runs": 0,
            "sb": 0,
            "avg": 0.0,
        },
        "phone": [],
        "notifications": [],
        "relationships": {
            "coach": 50,
            "parents": 50,
            "agent": 50,
            "teammates": 50,
            "rivals": 50,
            "college_coaches": 50,
            "managers": 50,
            "gm": 50,
            "media": 50,
            "fans": 50,
        },
        "news": ["Shiven Storm begins his baseball journey."],
    }


def normalize_career(career):
    defaults = new_career()
    normalized = defaults.copy()
    normalized.update(career or {})

    archetype = normalized.get("archetype")
    if archetype not in ARCHETYPES:
        archetype = "POWER SLUGGER"
        normalized["archetype"] = archetype

    default_attrs = ARCHETYPES[archetype]
    attrs = normalized.get("attributes")
    if not isinstance(attrs, dict):
        attrs = {}

    for key, value in default_attrs.items():
        attrs.setdefault(key, value)

    normalized["attributes"] = attrs

    for key, value in defaults.items():
        normalized.setdefault(key, value)

    if not isinstance(normalized.get("phone"), list):
        normalized["phone"] = []
    if not isinstance(normalized.get("notifications"), list):
        normalized["notifications"] = []
    if not isinstance(normalized.get("news"), list):
        normalized["news"] = []
    if not isinstance(normalized.get("relationships"), dict):
        normalized["relationships"] = defaults["relationships"].copy()

    return normalized


def save_career(career):
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    SAVE_PATH.write_text(
        json.dumps(career, indent=2),
        encoding="utf-8",
    )


def load_career():
    if not SAVE_PATH.exists():
        return None

    try:
        career = json.loads(
            SAVE_PATH.read_text(encoding="utf-8")
        )
        return normalize_career(career)
    except Exception:
        return None
