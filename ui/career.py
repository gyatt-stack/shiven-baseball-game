"""Presentation for the player career. Live action uses ui.ballpark."""

import pygame as p

from career import progression as prog
from ui import style as u
from ui.ballpark import pitcher, uniform_batter


def draw_career(c, s, roles, archetypes, practice):
    d = c.career
    phase = d["career_phase"]
    label, total = prog.STOPS[phase]
    name = d["first_name"] + " " + d["last_name"]
    stage = c.stage
    title = {
        "SLOT_SELECT": "ROAD TO THE MAJORS",
        "CREATE": "CREATE YOUR PLAYER",
        "HUB": name.upper(),
        "INTRO": "FIRST TEAM MEETING",
        "OFFER": label,
        "PITCH_CHOICE": "STARTING ON THE MOUND",
        "POSTGAME": "GAME REPORT",
        "PHONE": "INBOX",
        "STATS": "CAREER NUMBERS",
        "SCHEDULE": "CAREER PATH",
        "PRACTICE": "TRAINING",
        "UPGRADES": "PLAYER DEVELOPMENT",
    }[stage]
    u.head(
        s,
        title,
        "CAREER   /   SELECT A SLOT" if stage == "SLOT_SELECT" else "CAREER    /    " + label,
        "storm",
    )
    keys = [("W / S", "Navigate"), ("ENTER", "Select"), ("ESC", "Back")]
    if stage == "SLOT_SELECT":
        for i, data in enumerate(c.slot_data):
            y = 142 + 128 * i
            bg = u.FIRE if c.selected == i else u.PANEL
            col = u.INK if c.selected == i else u.WHITE
            u.slant(s, (89, y, 1103, 111), bg, 20)
            u.text(s, "0" + str(i + 1), 127, y + 53, 56, col, "display")
            if data:
                heading = f"{data['first_name']} {data['last_name']}    /    {data['position']}"
                sub = f"{prog.STOPS[data['career_phase']][0]}    •    {data['archetype']}    •    {data['xp']} XP"
            else:
                heading = "SLOT UNAVAILABLE" if i in c.bad_slots else "NEW PLAYER"
                sub = (
                    "Damaged save. Press D then Y to clear this slot."
                    if i in c.bad_slots
                    else "Choose your position and start high school."
                )
            u.text(s, heading.upper(), 222, y + 33, 34, col, "display", width=842)
            u.text(s, sub, 223, y + 76, 18, col, "body", width=845)
            u.icon(s, "star" if data else "ball-baseball", 1121, y + 53, col, 42)
        u.button(s, (90, 538, 458, 63), "BACK TO MAIN MENU", c.selected == 3)
        keys.insert(2, ("D", "Delete with confirmation"))
        if c.confirm_delete:
            u.board(
                s,
                "DELETE THIS CAREER?",
                "This removes the selected slot.",
                ["N   CANCEL", "Y   DELETE"],
                0,
            )
    elif stage == "CREATE":
        role = roles[c.role_index][0]
        arch = c.archetype_names[c.archetype_index]
        vals = [
            d["first_name"],
            d["last_name"],
            d["number"],
            role,
            "SP" if c.role_index == 1 else c.positions[c.position_index],
            arch,
            "",
            "",
        ]
        for i, (title, value) in enumerate(zip(c.create_fields, vals)):
            if i == c.create_selected and c.name_editing:
                value = c.name_buffer + "_"
            u.button(
                s,
                (48, 135 + i * 63, 599, 55),
                title,
                i == c.create_selected,
                end=str(value),
                size=23,
            )
        u.panel(s, (670, 135, 555, 495), u.NAVY)
        u.text(s, arch, 703, 177, 35, u.WHITE, "display")
        tint = (167, 113, 247)
        sprite = (
            pitcher(0, tint)
            if c.role_index == 1
            else uniform_batter(0, False, d["number"], u.INK, tint)
        )
        sprite = p.transform.smoothscale_by(sprite, 349 / sprite.get_height())
        s.blit(sprite, sprite.get_rect(midbottom=(1120, 586)))
        for i, (key, n) in enumerate(archetypes[arch].items()):
            y = 247 + i * 49
            u.text(s, key, 705, y, 21)
            u.meter(s, 766, y - 4, 177, n, color=u.GOLD if n >= 85 else u.AQUA)
            u.right(s, n, 991, y, 24)
        keys = [
            ("W / S", "Select field"),
            ("A / D", "Change"),
            ("ENTER", "Edit / accept"),
            ("ESC", "Back"),
        ]
    elif stage == "INTRO":
        u.text(s, "COACH MARCUS REED", 102, 192, 29, u.AQUA)
        u.text(s, "What do you want to prove this year?", 100, 264, 52, u.WHITE, "display")
        for i, line in enumerate(
            ["I WANT TO EARN MY SPOT.", "I’M HERE TO BE A STAR.", "I WANT TO WIN WITH THIS TEAM."]
        ):
            u.button(s, (98, 348 + 83 * i, 765, 68), line, i == c.selected)
        keys = keys[:2]
    elif stage == "HUB":
        for i, opt in enumerate(c.hub_options):
            u.button(
                s,
                (47, 139 + i * 62, 355, 53),
                c.start_label if not i else opt,
                i == c.selected,
                size=23,
            )
        u.panel(s, (425, 139, 793, 184), u.NAVY)
        u.text(
            s,
            f"#{d['number']}    /    {d['position']}    /    {d['archetype']}",
            451,
            170,
            20,
            u.AQUA,
        )
        u.right(s, f"{d['record_wins']} W    {d['record_losses']} L", 1190, 170, 22, u.GOLD)
        u.text(s, c.event_name, 451, 219, 40, u.WHITE, "display", width=712)
        team = d["team"] if d.get("club") else d["school"]
        u.text(s, team, 452, 264, 20, u.MUTED, "body", width=454)
        u.right(s, f"{d['xp']} XP    /    {d['tokens']} TOKENS", 1190, 265, 22, u.WHITE)
        u.meter(s, 451, 295, 731, d["xp"] % 100, color=u.FIRE)
        u.panel(s, (425, 338, 388, 216), u.NAVY)
        for j, (key, tag) in enumerate(
            [
                ("energy", "ENERGY"),
                ("coach_trust", "TRUST"),
                ("draft_stock", "DRAFT"),
                ("college_interest", "COLLEGE"),
            ]
        ):
            y = 372 + j * 47
            u.text(s, tag, 448, y, 20)
            u.meter(s, 540, y - 4, 193, d[key], color=u.AQUA if d[key] >= 40 else u.FIRE)
            u.right(s, d[key], 790, y, 22)
        s.blit(u.shade(391, 216, 212), (827, 338))
        u.text(s, "NEXT MILESTONE", 851, 372, 20, u.AQUA)
        goal, desc = {
            "REGULAR": ("GET SCOUTED", "Finish the four-game season."),
            "QUALIFIER": ("WIN ONE GAME", "One win in two earns a tournament spot."),
            "DIAMOND1250": ("STAY ALIVE", "Win or go home. Signing day follows."),
            "DECISION": ("MAKE YOUR CHOICE", "Go pro or earn more XP at college."),
            "COLLEGE": ("BUILD DRAFT STOCK", "Five games until draft day."),
            "DRAFT": ("MEET YOUR CLUB", "Better stock means an earlier pick."),
            "MAJORS": ("CHASE THE TITLE", "Win 7 of 12 to reach the title series."),
            "POSTSEASON": ("BEST OF THREE", "Two wins earn a championship."),
            "OFFSEASON": ("FREE AGENCY", "Return to your team or sign elsewhere."),
        }.get(
            phase,
            (
                "EARN A CALL-UP",
                f"Impact points   {d['phase_points']} / {total * 2}   •   finish this stint",
            ),
        )
        u.text(s, goal, 851, 424, 33, u.WHITE, "display", width=337)
        u.text(s, desc, 851, 468, 17, u.MUTED, "body", width=339)
        if total:
            u.meter(s, 851, 511, 340, d["season_game"] - 1, total, color=u.GOLD)
        u.panel(s, (425, 570, 793, 54), u.PANEL)
        u.text(
            s, c.current_message or d["notifications"][0], 450, 596, 19, u.WHITE, "body", width=746
        )
    elif stage in ("PRACTICE", "UPGRADES"):
        train = stage == "PRACTICE"
        for i, row in enumerate(practice if train else prog.SKILLS):
            if train:
                title, _, cost, xp = row
                detail = f"{-cost:+d} ENERGY     +{xp} XP" if cost else ""
            else:
                title, detail = prog.SKILL_NAMES[i].upper(), str(c.ratings[row]) + "  /  99"
            u.button(
                s,
                (60, 132 + 60 * i, 608, 52),
                title,
                i == (c.practice_selected if train else c.upgrade_index),
                end=detail,
                size=23,
            )
        u.panel(s, (702, 132, 519, 408), u.NAVY)
        u.icon(s, "bolt" if train else "award", 960, 224, u.FIRE, 92)
        u.mid(
            s,
            f"{d['energy']} ENERGY" if train else f"{d['tokens']} TOKENS",
            961,
            326,
            48,
            u.WHITE,
            "display",
        )
        hint = practice[c.practice_selected][1]
        u.mid(
            s,
            hint if train else "Spend one token for up to +2 points.",
            960,
            401,
            20,
            u.AQUA,
            "body",
        )
        u.mid(
            s,
            "One workout or recovery per game" if train else "Earn one training token per 100 XP.",
            960,
            458,
            19,
            u.MUTED,
            "body",
        )
        u.mid(s, c.current_message, 960, 593, 19, u.GOLD, "body", 480)
    elif stage in ("OFFER", "PITCH_CHOICE"):
        pitch = stage == "PITCH_CHOICE"
        options = ["PLAYER LOCK    /    KEY AT-BATS", "PITCH THE FULL START"] if pitch else c.offers
        prompt = (
            "Control every pitch until relieved or play selected matchups."
            if pitch
            else d["notifications"][0]
        )
        u.mid(s, prompt, 640, 228, 25, u.WHITE, "body", 997)
        for i, option in enumerate(options):
            u.button(s, (260, 275 + i * 88, 760, 74), option, c.selected == i)
        if phase == "DECISION":
            u.mid(
                s,
                "College adds five games and training tokens before the draft.",
                640,
                545,
                21,
                u.AQUA,
                "body",
            )
    elif stage == "POSTGAME":
        r = c.last_result
        u.mid(
            s,
            ("WIN" if r["won"] else "LOSS") + f"     {r['score'][0]} – {r['score'][1]}",
            640,
            219,
            98,
            u.GOLD if r["won"] else u.WHITE,
            "display",
        )
        h, b = r["hit"], r["pit"]
        u.mid(
            s,
            "Rotation rest day"
            if r["rest_day"]
            else f"{h['h']} for {h['ab']}      /      {h['rbi']} RBI      /      {b['k']} K      /      {b['pitches']} pitches",
            640,
            330,
            26,
            u.WHITE,
        )
        u.mid(
            s,
            f"+{r['xp']} XP       +{r['tokens']} TOKENS       {r['impact']} IMPACT",
            640,
            402,
            33,
            u.AQUA,
        )
        u.mid(s, d["notifications"][0], 640, 486, 21, u.WHITE, "body", 1020)
        u.mid(s, "GAME SAVED", 640, 585, 26, u.MUTED, "display")
        keys = [("ENTER", "Career hub")]
    else:
        if stage == "PHONE":
            lines = d["notifications"][:8]
        elif stage == "STATS":
            a = d["stats"]
            lines = [
                f"{name}     /     {a['games']} games     /     {d['fans']:,} fans",
                f"AVG   {a['avg']:.3f}         AB   {a['ab']}         H   {a['hits']}         BB   {a['bb']}         K   {a['bat_k']}",
                f"2B    {a['doubles']}          3B    {a['triples']}          HR    {a['hr']}          RBI    {a['rbi']}",
                f"Runs    {a['runs']}          Steals    {a['sb']}          Catches    {a['catches']}",
                f"Pitching appearances   {a['pitching_appearances']}        IP   {a['innings_pitched']:.1f}        Strikeouts   {a['strikeouts']}        Hits allowed   {a['hits_allowed']}",
                f"Championships    {d['titles']}            Draft pick    {d.get('draft_pick') or 'Undrafted'}",
            ]
        else:
            lines = [
                f"Next    /    {c.event_name}",
                "High school    /    4 games, then win at least one of two qualifiers.",
                "Diamond 1250    /    10 single-elimination rounds. A loss advances you to signing day.",
                "Signing day    /    Take a five-game college season or go directly into the draft.",
                "A, AA, AAA    /    Average 2 impact points per game for a promotion.",
                "Impact    /    Hits, RBIs, walks, catches, steals, pitching outs, strikeouts and wins.",
                "Big leagues    /    Win 7 of 12 to reach the best-of-three title series.",
                "Offseason    /    Stay with your club or sign a new contract.",
            ]
        for i, line in enumerate(lines):
            u.panel(s, (80, 140 + i * 61, 1115, 53), u.NAVY)
            u.text(
                s, line, 109, 165 + i * 61, 21, u.AQUA if i == 0 else u.WHITE, "body", width=1050
            )
        keys = [("ESC", "Career hub")]
    u.foot(s, keys)
