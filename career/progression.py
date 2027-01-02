"""Advance exactly once per final score. A completed tournament never loops."""

from data.teams import getrankedteams

STOPS = {
    "REGULAR": ("HIGH SCHOOL", 4),
    "QUALIFIER": ("QUALIFIERS", 2),
    "DIAMOND1250": ("DIAMOND 1250", 10),
    "DECISION": ("SIGNING DAY", 0),
    "COLLEGE": ("COLLEGE", 5),
    "DRAFT": ("DRAFT DAY", 0),
    "A": ("SINGLE-A", 4),
    "AA": ("DOUBLE-A", 5),
    "AAA": ("TRIPLE-A", 6),
    "MAJORS": ("BIG LEAGUES", 12),
    "POSTSEASON": ("TITLE SERIES", 3),
    "OFFSEASON": ("OFFSEASON", 0),
}
LEVELS = ("A", "AA", "AAA", "MAJORS")
SKILLS = ("CON", "POW", "SPD", "FLD", "ARM", "VEL", "CTL")
SKILL_NAMES = ("Contact", "Power", "Speed", "Fielding", "Arm", "Velocity", "Control")


def notice(d, message):
    d["notifications"] = [message] + d["notifications"][:39]


def enter(d, phase):
    d.update(career_phase=phase, season_game=1, phase_wins=0, phase_points=0)
    if phase == "DIAMOND1250":
        d.update(diamond_round=1, qualified_for_diamond1250=True)
    if phase in LEVELS or phase == "COLLEGE":
        d["career_stage"] = STOPS[phase][0]
    d["energy"] = max(76, d["energy"])
    notice(d, "Next stop • " + STOPS[phase][0])


def draft(d):
    quality = min(100, d["draft_stock"] + int(d.get("college_grad", False)) * 7)
    pick = max(1, min(150, 151 - round(quality * 1.5)))
    team = getrankedteams()[29 - ((pick - 1) % 30)]
    d.update(
        draft_pick=pick, draft_round=1 + (pick - 1) // 30, club=team["abbr"], team=team["fullname"]
    )
    enter(d, "A")
    notice(d, f"{team['fullname']} selected you at pick {pick} in round {d['draft_round']}.")


def offers(d):
    available = [club for club in getrankedteams() if club["abbr"] != d["club"]]
    # Persist the choices across reloads by basing them on the completed year.
    offset = (d["year"] + d.get("titles", 0) * 3 + d.get("fans", 0) // 100) % 9
    return [available[offset + step] for step in (0, 10, 20)]


RECRUIT_THRESHOLD = 30
COLLEGES = [
    dict(
        abbr="UNI",
        city="Cascadia University",
        name="Herons",
        primary=(35, 36, 96),
        secondary=(255, 185, 50),
    ),
    dict(
        abbr="SUM", city="Summit State", name="Foxes", primary=(62, 21, 45), secondary=(222, 55, 73)
    ),
]


def college(d):
    return next((team for team in COLLEGES if team["abbr"] == d.get("campus")), COLLEGES[0])


def signing_options(d):
    tokens = 2 + int(d["college_interest"] >= 60)
    options = ["ENTER THE DRAFT", f"CASCADIA   /   +{tokens} TRAINING TOKENS"]
    if d["college_interest"] >= RECRUIT_THRESHOLD:
        options.append("SUMMIT STATE   /   +6 DRAFT STOCK")
    return options


def decide(d, choice):
    phase = d["career_phase"]
    if phase == "DECISION" and choice:
        if choice not in range(1, len(signing_options(d))):
            raise ValueError("Scholarship not offered")
        team = COLLEGES[choice - 1]
        d["campus"] = team["abbr"]
        d["school"] = team["city"] + " " + team["name"]
        enter(d, "COLLEGE")
        if choice == 1:
            d["tokens"] += 2 + int(d["college_interest"] >= 60)
            notice(d, "Cascadia awarded training tokens. Spend them before opening day.")
        else:
            d["draft_stock"] = min(100, d["draft_stock"] + 6)
            notice(d, "Summit State put you on the scouts’ watchlist. Draft stock increased.")
    elif phase in ("DECISION", "DRAFT"):
        draft(d)
    elif phase == "OFFSEASON":
        if choice:
            new = offers(d)[choice - 1]
            d.update(club=new["abbr"], team=new["fullname"])
        d["year"] += 1
        enter(d, "MAJORS")
    else:
        raise ValueError(phase)


def advance(d, won, points):
    phase = d["career_phase"]
    d["phase_wins"] += int(won)
    d["phase_points"] += points
    num = d["season_game"]
    if phase == "DIAMOND1250":
        if not won or num >= 10:
            enter(d, "DECISION")
            if won:
                d["tokens"] += 4
                d["draft_stock"] = min(100, d["draft_stock"] + 10)
                notice(d, "National champions! You earned four extra training tokens.")
            else:
                notice(d, "Tournament over. Consider a scholarship or enter the draft.")
        else:
            d["season_game"] += 1
            d["diamond_round"] = d["season_game"]
        return
    if phase == "POSTSEASON" and (d["phase_wins"] == 2 or num - d["phase_wins"] == 2):
        champ = d["phase_wins"] == 2
        d["titles"] += int(champ)
        enter(d, "OFFSEASON")
        notice(d, "World champions!" if champ else "Series lost. Decide where to play next year.")
        return
    if num < STOPS[phase][1]:
        d["season_game"] += 1
    elif phase == "REGULAR":
        enter(d, "QUALIFIER")
    elif phase == "QUALIFIER":
        qualified = d["phase_wins"] >= 1
        enter(d, "DIAMOND1250" if qualified else "DECISION")
        notice(
            d,
            "Qualified! Win to keep advancing."
            if qualified
            else "You missed the tournament. Scouts still have your tape.",
        )
    elif phase == "COLLEGE":
        d["college_grad"] = True
        enter(d, "DRAFT")
    elif phase in LEVELS[:3]:
        if d["phase_points"] >= num * 2:
            enter(d, LEVELS[LEVELS.index(phase) + 1])
            notice(d, "Called up to " + d["career_stage"] + " • " + d["team"])
        else:
            enter(d, phase)
            notice(d, "Another development stint. Average two impact points a game to advance.")
    elif phase == "MAJORS":
        enter(d, "POSTSEASON" if d["phase_wins"] >= 7 else "OFFSEASON")


def record(d, session):
    """Only commit personal stats on game completion, never on pause or abandon."""
    stats = d["stats"]
    m = session.m
    won = m.runs[0] > m.runs[1]
    hit = (
        m.stats[0][0]
        if session.bats
        else dict.fromkeys(("h", "ab", "r", "so", "rbi", "hr", "double", "triple", "bb"), 0)
    )
    pit = (
        m.starter_stats[0]
        if session.starts
        else dict.fromkeys(("outs", "hits", "k", "walks", "pitches"), 0)
    )
    for src, dst in [
        ("h", "hits"),
        ("ab", "ab"),
        ("hr", "hr"),
        ("double", "doubles"),
        ("triple", "triples"),
        ("r", "runs"),
        ("bb", "bb"),
        ("rbi", "rbi"),
        ("so", "bat_k"),
    ]:
        stats[dst] += hit[src]
    stats["games"] += int(session.bats or session.starts)
    stats["avg"] = round(stats["hits"] / max(stats["ab"], 1), 3)
    stats["pitching_appearances"] += int(pit["pitches"] > 0)
    stats["pitch_outs"] += pit["outs"]
    stats["innings_pitched"] = stats["pitch_outs"] // 3 + stats["pitch_outs"] % 3 / 10
    stats["strikeouts"] += pit["k"]
    stats["hits_allowed"] += pit["hits"]
    stats["catches"] += session.catches
    stats["sb"] += session.steals
    rest = not session.bats and not session.starts
    impact = (
        hit["h"]
        + hit["hr"]
        + hit["rbi"]
        + hit["bb"]
        + session.catches
        + session.steals
        + pit["k"]
        + pit["outs"] // 5
    )
    effect = min(6, impact) + int(won)
    xp = 15 if rest else 45 + 15 * effect
    if getattr(session, "simmed", False):
        xp = 0
    tokens = (d["xp"] + xp) // 100 - d["xp"] // 100
    d["record_wins" if won else "record_losses"] += 1
    d["xp"] += xp
    d["tokens"] += tokens
    d["energy"] = max(0, min(100, d["energy"] + (28 if rest else -13 if session.full else -6)))
    if not rest:
        for stat in ["draft_stock", "college_interest", "coach_trust"]:
            d[stat] = max(0, min(100, d[stat] + effect - 1))
        d["fans"] += 10 + effect * 13
    d["practice_used"] = False
    notice(
        d, f"{'Win' if won else 'Loss'} {m.runs[0]}–{m.runs[1]}   •   {xp} XP   •   {effect} impact"
    )
    advance(d, won, effect)
    return dict(
        won=won, xp=xp, tokens=tokens, score=m.runs, impact=effect, hit=hit, pit=pit, rest_day=rest
    )
