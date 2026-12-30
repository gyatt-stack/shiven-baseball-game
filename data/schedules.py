"""Balanced rounds for thirty teams and one-game postseason brackets."""

import random

from data.teams import TEAMS, getteam

CLUBS = {t["abbr"]: t for t in TEAMS}
LEAGUES = tuple(dict.fromkeys(t["league"] for t in TEAMS))
ROUNDS = ("WILD CARD", "DIVISION ROUND", "LEAGUE FINAL", "WORLD FINAL")


def schedule(day):
    ring = list(CLUBS)
    cut = day % (len(ring) - 1)
    ring = [ring[0]] + ring[1 + cut :] + ring[1 : 1 + cut]
    return list(zip(ring[:15], reversed(ring[15:])))


def rank(state, league):
    return sorted(
        [k for k, t in CLUBS.items() if t["league"] == league],
        key=lambda k: (-state["wins"][k], -state["diff"][k], CLUBS[k]["ranking"]),
    )


def qualify(state, league):
    """Division winners get seeds 1–3, next three best records get wild cards."""
    leaders = {}
    order = rank(state, league)
    for k in order:
        leaders.setdefault(CLUBS[k]["division"], k)
    top = list(leaders.values())
    return top + [k for k in order if k not in top][:3]


def series(state):
    if state["day"] < 162:
        return schedule(state["day"])
    pairs = []
    if state["round"] == 3:
        return [(state["pools"][0][0], state["pools"][1][0])]
    for group in state["pools"]:
        if len(group) == 6:
            pairs.extend([(group[2], group[5]), (group[3], group[4])])
        else:
            pairs.extend(zip(group[: len(group) // 2], reversed(group[len(group) // 2 :])))
    return pairs


def opponent(state):
    club = state["club"]
    return next((b if a == club else a for a, b in series(state) if club in (a, b)), None)


def result(a, b, rng):
    def runs(x, y):
        t, u = CLUBS[x], CLUBS[y]
        return max(0, int(rng.gauss(4.7 + 0.085 * (t["offense"] - u["pitching"]), 2.52)))

    x, y = runs(a, b), runs(b, a)
    if x == y:
        if rng.random() < 0.5:
            x += 1
        else:
            y += 1
    return x, y


def play_day(state, scores=None, rng=random):
    if state["finished"]:
        return
    regular = state["day"] < 162
    club = state["club"]
    losers = set()
    for a, b in series(state):
        if club in (a, b) and scores is not None:
            x, y = scores if club == a else scores[::-1]
        else:
            x, y = result(a, b, rng)
        winner, loser = (a, b) if x > y else (b, a)
        losers.add(loser)
        if regular:
            state["wins"][winner] += 1
            state["diff"][a] += x - y
            state["diff"][b] += y - x
        if club in (a, b):
            other = b if a == club else a
            f, g = (x, y) if a == club else (y, x)
            stage = str(state["day"] + 1) if regular else ROUNDS[state["round"]]
            state["last"] = f"{stage}    /    {club}  {f}  -  {g}  {other}"
            state["history"].append(state["last"])
            state["starter"] = (state["starter"] + 1) % 5
    if regular:
        state["day"] += 1
        if state["day"] == 162:
            state["pools"] = [qualify(state, league) for league in LEAGUES]
            if not any(club in pool for pool in state["pools"]):
                state["finished"] = "MISSED PLAYOFFS"
    else:
        state["pools"] = [[k for k in pool if k not in losers] for pool in state["pools"]]
        if club in losers:
            state["finished"] = "ELIMINATED  /  " + ROUNDS[state["round"]]
        elif state["round"] == 3:
            state["finished"] = "WORLD CHAMPIONS"
        else:
            state["round"] += 1
    if not state["finished"] and state["day"] >= 162 and opponent(state) is None:
        play_day(state, rng=rng)


def create(club, cup=False):
    state = dict(
        club=club,
        day=0,
        wins=dict.fromkeys(CLUBS, 0),
        diff=dict.fromkeys(CLUBS, 0),
        history=[],
        starter=0,
        lineup=list(range(9)),
        last="Opening day",
        finished="",
        pools=[],
        round=0,
        cup=cup,
    )
    if cup:
        state.update(day=162, last="Single elimination")
        for league in LEAGUES:
            group = [k for k in rank(state, league) if k != club][:6]
            if getteam(club)["league"] == league:
                group[2] = club
            state["pools"].append(group)
    return state
