"""
Fictional players and roster generation.

Each team receives:
- Nine starting hitters
- Four bench hitters
- Five starting pitchers
- Eight bullpen pitchers

Seattle receives the strongest roster.
"""

import random

from data.teams import getteams


FIRSTNAMES = [
    "Ace",
    "Aiden",
    "Blake",
    "Brady",
    "Bryce",
    "Caleb",
    "Carter",
    "Chase",
    "Cole",
    "Damon",
    "Derek",
    "Eli",
    "Evan",
    "Finn",
    "Gavin",
    "Grant",
    "Hudson",
    "Isaac",
    "Jace",
    "Jackson",
    "Jake",
    "Jalen",
    "Jay",
    "Jordan",
    "Kai",
    "Landon",
    "Leo",
    "Logan",
    "Lucas",
    "Mason",
    "Max",
    "Miles",
    "Nate",
    "Noah",
    "Owen",
    "Parker",
    "Reid",
    "Roman",
    "Ryan",
    "Sam",
    "Sawyer",
    "Tate",
    "Theo",
    "Tyler",
    "Wes",
    "Wyatt",
    "Zane",
]

LASTNAMES = [
    "Archer",
    "Banks",
    "Bennett",
    "Black",
    "Blaze",
    "Brooks",
    "Cannon",
    "Carver",
    "Cross",
    "Dalton",
    "Drake",
    "Everett",
    "Falcon",
    "Fields",
    "Frost",
    "Grant",
    "Griffin",
    "Hart",
    "Hayes",
    "Hunter",
    "Knight",
    "Lane",
    "Marshall",
    "Maverick",
    "Mercer",
    "Monroe",
    "Nash",
    "Parker",
    "Pierce",
    "Reed",
    "Rivera",
    "Rowe",
    "Royal",
    "Rush",
    "Shaw",
    "Steele",
    "Stone",
    "Striker",
    "Summers",
    "Tanner",
    "Vega",
    "Walker",
    "West",
    "Wilder",
    "Wolf",
    "Young",
]

POSITIONS = [
    "C",
    "1B",
    "2B",
    "3B",
    "SS",
    "LF",
    "CF",
    "RF",
    "DH",
]


def clamp(value, minimum=35, maximum=99):
    return max(
        minimum,
        min(maximum, int(value)),
    )


def makeplayername(randomizer):
    return (
        randomizer.choice(FIRSTNAMES)
        + " "
        + randomizer.choice(LASTNAMES)
    )


def makehitter(
    randomizer,
    team,
    position,
    lineupspot,
):
    teamoverall = team["overall"]

    overall = clamp(
        randomizer.gauss(
            teamoverall - 5,
            5,
        )
    )

    contact = clamp(
        overall
        + randomizer.randint(-7, 7)
    )

    power = clamp(
        overall
        + randomizer.randint(-9, 9)
    )

    speed = clamp(
        team["speed"]
        + randomizer.randint(-12, 10)
    )

    fielding = clamp(
        team["defense"]
        + randomizer.randint(-10, 8)
    )

    arm = clamp(
        overall
        + randomizer.randint(-12, 10)
    )

    return {
        "name": makeplayername(randomizer),
        "team": team["abbr"],
        "position": position,
        "lineupspot": lineupspot,
        "overall": overall,
        "contact": contact,
        "power": power,
        "speed": speed,
        "fielding": fielding,
        "arm": arm,
        "bats": randomizer.choice(
            ["R", "R", "L", "S"]
        ),
        "throws": randomizer.choice(
            ["R", "R", "R", "L"]
        ),
        "age": randomizer.randint(20, 35),
        "role": "Starter",
    }


def makepitcher(
    randomizer,
    team,
    rotationnumber,
    bullpen=False,
):
    teamoverall = team["pitching"]

    if bullpen:
        overall = clamp(
            randomizer.gauss(
                teamoverall - 7,
                5,
            )
        )

        role = (
            "Closer"
            if rotationnumber == 1
            else "Reliever"
        )

    else:
        overall = clamp(
            randomizer.gauss(
                teamoverall - 3,
                4,
            )
        )

        role = "Starting Pitcher"

    velocity = clamp(
        overall
        + randomizer.randint(-8, 9)
    )

    control = clamp(
        overall
        + randomizer.randint(-8, 8)
    )

    breakrating = clamp(
        overall
        + randomizer.randint(-8, 9)
    )

    stamina = clamp(
        overall
        + (
            randomizer.randint(-4, 8)
            if not bullpen
            else randomizer.randint(-28, -12)
        )
    )

    return {
        "name": makeplayername(randomizer),
        "team": team["abbr"],
        "position": "P",
        "rotationnumber": rotationnumber,
        "overall": overall,
        "velocity": velocity,
        "control": control,
        "break": breakrating,
        "stamina": stamina,
        "pitching": overall,
        "throws": randomizer.choice(
            ["R", "R", "R", "L"]
        ),
        "age": randomizer.randint(21, 37),
        "role": role,
        "pitchcount": 0,
        "energy": 100,
    }


def makeseattleroster():
    """Create Seattle's special elite roster."""

    hitters = [
        {
            "name": "Shiven Storm",
            "team": "SEA",
            "position": "CF",
            "lineupspot": 1,
            "overall": 99,
            "contact": 99,
            "power": 99,
            "speed": 97,
            "fielding": 98,
            "arm": 99,
            "bats": "R",
            "throws": "R",
            "age": 18,
            "role": "Cover Athlete",
        },

        {
            "name": "Jaxon Dragon",
            "team": "SEA",
            "position": "C",
            "lineupspot": 2,
            "overall": 99,
            "contact": 96,
            "power": 99,
            "speed": 73,
            "fielding": 99,
            "arm": 99,
            "bats": "L",
            "throws": "R",
            "age": 27,
            "role": "Captain",
        },

        {
            "name": "Ryder Tsunami",
            "team": "SEA",
            "position": "RF",
            "lineupspot": 3,
            "overall": 99,
            "contact": 98,
            "power": 98,
            "speed": 95,
            "fielding": 97,
            "arm": 96,
            "bats": "L",
            "throws": "R",
            "age": 24,
            "role": "Superstar",
        },

        {
            "name": "Mason Trident",
            "team": "SEA",
            "position": "1B",
            "lineupspot": 4,
            "overall": 95,
            "contact": 92,
            "power": 99,
            "speed": 70,
            "fielding": 94,
            "arm": 88,
            "bats": "R",
            "throws": "R",
            "age": 29,
            "role": "Star",
        },

        {
            "name": "Kai Current",
            "team": "SEA",
            "position": "SS",
            "lineupspot": 5,
            "overall": 95,
            "contact": 97,
            "power": 87,
            "speed": 99,
            "fielding": 98,
            "arm": 95,
            "bats": "S",
            "throws": "R",
            "age": 23,
            "role": "Star",
        },

        {
            "name": "Cole Harbor",
            "team": "SEA",
            "position": "2B",
            "lineupspot": 6,
            "overall": 92,
            "contact": 94,
            "power": 85,
            "speed": 91,
            "fielding": 95,
            "arm": 88,
            "bats": "L",
            "throws": "R",
            "age": 22,
            "role": "Starter",
        },

        {
            "name": "Nico Wave",
            "team": "SEA",
            "position": "3B",
            "lineupspot": 7,
            "overall": 90,
            "contact": 89,
            "power": 93,
            "speed": 79,
            "fielding": 91,
            "arm": 96,
            "bats": "R",
            "throws": "R",
            "age": 26,
            "role": "Starter",
        },

        {
            "name": "Zane Mariner",
            "team": "SEA",
            "position": "LF",
            "lineupspot": 8,
            "overall": 89,
            "contact": 91,
            "power": 86,
            "speed": 93,
            "fielding": 90,
            "arm": 87,
            "bats": "L",
            "throws": "L",
            "age": 25,
            "role": "Starter",
        },

        {
            "name": "Eli Deepwater",
            "team": "SEA",
            "position": "DH",
            "lineupspot": 9,
            "overall": 88,
            "contact": 87,
            "power": 94,
            "speed": 68,
            "fielding": 72,
            "arm": 75,
            "bats": "R",
            "throws": "R",
            "age": 31,
            "role": "Starter",
        },
    ]

    bench = [
        {
            "name": "Finn Breaker",
            "team": "SEA",
            "position": "OF",
            "overall": 86,
            "contact": 87,
            "power": 82,
            "speed": 94,
            "fielding": 88,
            "arm": 87,
            "bats": "L",
            "throws": "R",
            "age": 24,
            "role": "Bench",
        },
        {
            "name": "Derek Anchor",
            "team": "SEA",
            "position": "C",
            "overall": 84,
            "contact": 82,
            "power": 87,
            "speed": 61,
            "fielding": 89,
            "arm": 92,
            "bats": "R",
            "throws": "R",
            "age": 30,
            "role": "Bench",
        },
        {
            "name": "Owen Reef",
            "team": "SEA",
            "position": "IF",
            "overall": 83,
            "contact": 86,
            "power": 77,
            "speed": 88,
            "fielding": 87,
            "arm": 84,
            "bats": "S",
            "throws": "R",
            "age": 23,
            "role": "Bench",
        },
        {
            "name": "Brady Surge",
            "team": "SEA",
            "position": "1B",
            "overall": 85,
            "contact": 83,
            "power": 92,
            "speed": 64,
            "fielding": 82,
            "arm": 79,
            "bats": "L",
            "throws": "L",
            "age": 28,
            "role": "Bench",
        },
    ]

    rotation = [
        {
            "name": "Ace Tempest",
            "team": "SEA",
            "position": "P",
            "rotationnumber": 1,
            "overall": 99,
            "velocity": 99,
            "control": 97,
            "break": 99,
            "stamina": 98,
            "pitching": 99,
            "throws": "R",
            "age": 26,
            "role": "Ace",
            "pitchcount": 0,
            "energy": 100,
        },
        {
            "name": "Logan Leviathan",
            "team": "SEA",
            "position": "P",
            "rotationnumber": 2,
            "overall": 96,
            "velocity": 96,
            "control": 95,
            "break": 98,
            "stamina": 96,
            "pitching": 96,
            "throws": "L",
            "age": 28,
            "role": "Starting Pitcher",
            "pitchcount": 0,
            "energy": 100,
        },
        {
            "name": "Tate Whirlpool",
            "team": "SEA",
            "position": "P",
            "rotationnumber": 3,
            "overall": 93,
            "velocity": 94,
            "control": 93,
            "break": 96,
            "stamina": 92,
            "pitching": 93,
            "throws": "R",
            "age": 25,
            "role": "Starting Pitcher",
            "pitchcount": 0,
            "energy": 100,
        },
        {
            "name": "Miles Kraken",
            "team": "SEA",
            "position": "P",
            "rotationnumber": 4,
            "overall": 91,
            "velocity": 92,
            "control": 90,
            "break": 94,
            "stamina": 91,
            "pitching": 91,
            "throws": "R",
            "age": 30,
            "role": "Starting Pitcher",
            "pitchcount": 0,
            "energy": 100,
        },
        {
            "name": "Theo Riptide",
            "team": "SEA",
            "position": "P",
            "rotationnumber": 5,
            "overall": 89,
            "velocity": 91,
            "control": 87,
            "break": 90,
            "stamina": 89,
            "pitching": 89,
            "throws": "L",
            "age": 24,
            "role": "Starting Pitcher",
            "pitchcount": 0,
            "energy": 100,
        },
    ]

    bullpen = [
        {
            "name": "Blake Undertow",
            "team": "SEA",
            "position": "P",
            "overall": 96,
            "velocity": 99,
            "control": 94,
            "break": 98,
            "stamina": 63,
            "pitching": 96,
            "throws": "R",
            "age": 27,
            "role": "Closer",
            "pitchcount": 0,
            "energy": 100,
        }
    ]

    randomizer = random.Random(1818)

    for number in range(2, 9):
        bullpen.append(
            {
                "name": makeplayername(
                    randomizer
                ),
                "team": "SEA",
                "position": "P",
                "overall": clamp(
                    94 - number
                ),
                "velocity": clamp(
                    97 - number
                ),
                "control": clamp(
                    93 - number
                ),
                "break": clamp(
                    95 - number
                ),
                "stamina": 58,
                "pitching": clamp(
                    94 - number
                ),
                "throws": randomizer.choice(
                    ["R", "R", "L"]
                ),
                "age": randomizer.randint(
                    23,
                    34,
                ),
                "role": "Reliever",
                "pitchcount": 0,
                "energy": 100,
            }
        )

    return {
        "hitters": hitters,
        "bench": bench,
        "rotation": rotation,
        "bullpen": bullpen,
    }


def generaterosters():
    rosters = {}

    for teamindex, team in enumerate(
        getteams()
    ):
        if team["abbr"] == "SEA":
            rosters["SEA"] = (
                makeseattleroster()
            )
            continue

        randomizer = random.Random(
            teamindex * 1007 + 42
        )

        hitters = []

        for index, position in enumerate(
            POSITIONS
        ):
            hitters.append(
                makehitter(
                    randomizer,
                    team,
                    position,
                    index + 1,
                )
            )

        bench = []

        benchpositions = [
            "C",
            "IF",
            "OF",
            "UTIL",
        ]

        for position in benchpositions:
            player = makehitter(
                randomizer,
                team,
                position,
                0,
            )

            player["overall"] = clamp(
                player["overall"] - 5
            )

            player["role"] = "Bench"
            bench.append(player)

        rotation = []

        for number in range(1, 6):
            rotation.append(
                makepitcher(
                    randomizer,
                    team,
                    number,
                    bullpen=False,
                )
            )

        bullpen = []

        for number in range(1, 9):
            bullpen.append(
                makepitcher(
                    randomizer,
                    team,
                    number,
                    bullpen=True,
                )
            )

        rosters[team["abbr"]] = {
            "hitters": hitters,
            "bench": bench,
            "rotation": rotation,
            "bullpen": bullpen,
        }

    return rosters


ROSTERS = generaterosters()


def getroster(teamabbr):
    return ROSTERS.get(teamabbr)


def gethitters(teamabbr):
    roster = getroster(teamabbr)

    if roster is None:
        return []

    return roster["hitters"]


def getpitchers(teamabbr):
    roster = getroster(teamabbr)

    if roster is None:
        return []

    return (
        roster["rotation"]
        + roster["bullpen"]
    )


def getrotation(teamabbr):
    roster = getroster(teamabbr)

    if roster is None:
        return []

    return roster["rotation"]


def getbullpen(teamabbr):
    roster = getroster(teamabbr)

    if roster is None:
        return []

    return roster["bullpen"]