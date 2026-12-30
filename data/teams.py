"""
All fictional teams for Diamond Dynasty Legends.

League structure:
- Legends League
- Champions League
- Three divisions per league
- Five teams per division
- Thirty teams total
"""


TEAMS = [
    # =====================================================
    # LEGENDS LEAGUE — PACIFIC DIVISION
    # =====================================================

    {
        "id": "seattle",
        "city": "Seattle",
        "name": "Sea Dragons",
        "fullname": "Seattle Sea Dragons",
        "abbr": "SEA",
        "league": "Legends League",
        "division": "Pacific",
        "overall": 97,
        "offense": 98,
        "pitching": 97,
        "defense": 96,
        "speed": 94,
        "primary": (5, 33, 72),
        "secondary": (30, 188, 185),
        "accent": (245, 190, 45),
        "stadium": "Dragon Harbor Park",
        "ranking": 1,
    },

    {
        "id": "portland",
        "city": "Portland",
        "name": "Pioneers",
        "fullname": "Portland Pioneers",
        "abbr": "POR",
        "league": "Legends League",
        "division": "Pacific",
        "overall": 87,
        "offense": 85,
        "pitching": 88,
        "defense": 87,
        "speed": 84,
        "primary": (45, 22, 62),
        "secondary": (185, 150, 98),
        "accent": (240, 240, 235),
        "stadium": "Pioneer Field",
        "ranking": 12,
    },

    {
        "id": "sanfrancisco",
        "city": "San Francisco",
        "name": "Golden Foxes",
        "fullname": "San Francisco Golden Foxes",
        "abbr": "SFG",
        "league": "Legends League",
        "division": "Pacific",
        "overall": 90,
        "offense": 91,
        "pitching": 88,
        "defense": 90,
        "speed": 86,
        "primary": (32, 32, 42),
        "secondary": (229, 145, 35),
        "accent": (245, 235, 215),
        "stadium": "Golden Gate Grounds",
        "ranking": 7,
    },

    {
        "id": "losangeles",
        "city": "Los Angeles",
        "name": "Solar Kings",
        "fullname": "Los Angeles Solar Kings",
        "abbr": "LAK",
        "league": "Legends League",
        "division": "Pacific",
        "overall": 94,
        "offense": 96,
        "pitching": 92,
        "defense": 91,
        "speed": 89,
        "primary": (22, 48, 105),
        "secondary": (242, 174, 46),
        "accent": (245, 245, 245),
        "stadium": "Crown Stadium",
        "ranking": 2,
    },

    {
        "id": "sandiego",
        "city": "San Diego",
        "name": "Wave Riders",
        "fullname": "San Diego Wave Riders",
        "abbr": "SDW",
        "league": "Legends League",
        "division": "Pacific",
        "overall": 88,
        "offense": 89,
        "pitching": 87,
        "defense": 86,
        "speed": 91,
        "primary": (12, 73, 98),
        "secondary": (38, 180, 205),
        "accent": (245, 210, 90),
        "stadium": "Pacific Wave Park",
        "ranking": 10,
    },

    # =====================================================
    # LEGENDS LEAGUE — MOUNTAIN DIVISION
    # =====================================================

    {
        "id": "denver",
        "city": "Denver",
        "name": "Peak Wolves",
        "fullname": "Denver Peak Wolves",
        "abbr": "DEN",
        "league": "Legends League",
        "division": "Mountain",
        "overall": 86,
        "offense": 88,
        "pitching": 83,
        "defense": 86,
        "speed": 87,
        "primary": (70, 32, 105),
        "secondary": (180, 180, 192),
        "accent": (240, 240, 245),
        "stadium": "Summit Park",
        "ranking": 15,
    },

    {
        "id": "phoenix",
        "city": "Phoenix",
        "name": "Firebirds",
        "fullname": "Phoenix Firebirds",
        "abbr": "PHX",
        "league": "Legends League",
        "division": "Mountain",
        "overall": 91,
        "offense": 92,
        "pitching": 90,
        "defense": 88,
        "speed": 90,
        "primary": (105, 20, 25),
        "secondary": (245, 115, 32),
        "accent": (255, 212, 55),
        "stadium": "Firebird Coliseum",
        "ranking": 5,
    },

    {
        "id": "saltlake",
        "city": "Salt Lake",
        "name": "Summit Hawks",
        "fullname": "Salt Lake Summit Hawks",
        "abbr": "SLH",
        "league": "Legends League",
        "division": "Mountain",
        "overall": 83,
        "offense": 81,
        "pitching": 85,
        "defense": 84,
        "speed": 83,
        "primary": (26, 67, 112),
        "secondary": (115, 165, 210),
        "accent": (245, 245, 245),
        "stadium": "Summit Sky Field",
        "ranking": 22,
    },

    {
        "id": "lasvegas",
        "city": "Las Vegas",
        "name": "High Rollers",
        "fullname": "Las Vegas High Rollers",
        "abbr": "LVH",
        "league": "Legends League",
        "division": "Mountain",
        "overall": 89,
        "offense": 93,
        "pitching": 85,
        "defense": 84,
        "speed": 89,
        "primary": (20, 20, 25),
        "secondary": (198, 33, 48),
        "accent": (235, 190, 55),
        "stadium": "Jackpot Stadium",
        "ranking": 8,
    },

    {
        "id": "albuquerque",
        "city": "Albuquerque",
        "name": "Roadrunners",
        "fullname": "Albuquerque Roadrunners",
        "abbr": "ABQ",
        "league": "Legends League",
        "division": "Mountain",
        "overall": 80,
        "offense": 79,
        "pitching": 78,
        "defense": 81,
        "speed": 94,
        "primary": (135, 53, 30),
        "secondary": (235, 174, 45),
        "accent": (245, 240, 215),
        "stadium": "Desert Run Field",
        "ranking": 27,
    },

    # =====================================================
    # LEGENDS LEAGUE — HEARTLAND DIVISION
    # =====================================================

    {
        "id": "dallas",
        "city": "Dallas",
        "name": "Stampede",
        "fullname": "Dallas Stampede",
        "abbr": "DAL",
        "league": "Legends League",
        "division": "Heartland",
        "overall": 92,
        "offense": 91,
        "pitching": 94,
        "defense": 90,
        "speed": 85,
        "primary": (25, 55, 105),
        "secondary": (180, 30, 42),
        "accent": (245, 245, 245),
        "stadium": "Stampede Grounds",
        "ranking": 4,
    },

    {
        "id": "houston",
        "city": "Houston",
        "name": "Comets",
        "fullname": "Houston Comets",
        "abbr": "HOU",
        "league": "Legends League",
        "division": "Heartland",
        "overall": 90,
        "offense": 92,
        "pitching": 88,
        "defense": 89,
        "speed": 86,
        "primary": (15, 40, 75),
        "secondary": (235, 105, 32),
        "accent": (245, 245, 240),
        "stadium": "Orbit Field",
        "ranking": 6,
    },

    {
        "id": "kansascity",
        "city": "Kansas City",
        "name": "Thunder",
        "fullname": "Kansas City Thunder",
        "abbr": "KCT",
        "league": "Legends League",
        "division": "Heartland",
        "overall": 84,
        "offense": 83,
        "pitching": 84,
        "defense": 86,
        "speed": 88,
        "primary": (25, 80, 150),
        "secondary": (115, 175, 225),
        "accent": (245, 245, 245),
        "stadium": "Thunder Valley Park",
        "ranking": 19,
    },

    {
        "id": "oklahoma",
        "city": "Oklahoma City",
        "name": "Bison",
        "fullname": "Oklahoma City Bison",
        "abbr": "OKC",
        "league": "Legends League",
        "division": "Heartland",
        "overall": 81,
        "offense": 82,
        "pitching": 79,
        "defense": 82,
        "speed": 80,
        "primary": (92, 48, 29),
        "secondary": (202, 152, 78),
        "accent": (245, 239, 220),
        "stadium": "Bison Territory",
        "ranking": 25,
    },

    {
        "id": "minneapolis",
        "city": "Minneapolis",
        "name": "Frost Giants",
        "fullname": "Minneapolis Frost Giants",
        "abbr": "MIN",
        "league": "Legends League",
        "division": "Heartland",
        "overall": 85,
        "offense": 82,
        "pitching": 88,
        "defense": 87,
        "speed": 81,
        "primary": (20, 60, 105),
        "secondary": (155, 215, 235),
        "accent": (248, 250, 250),
        "stadium": "Frozen North Field",
        "ranking": 17,
    },

    # =====================================================
    # CHAMPIONS LEAGUE — ATLANTIC DIVISION
    # =====================================================

    {
        "id": "newyork",
        "city": "New York",
        "name": "Empire",
        "fullname": "New York Empire",
        "abbr": "NYE",
        "league": "Champions League",
        "division": "Atlantic",
        "overall": 93,
        "offense": 95,
        "pitching": 91,
        "defense": 90,
        "speed": 87,
        "primary": (12, 32, 68),
        "secondary": (190, 30, 48),
        "accent": (238, 238, 240),
        "stadium": "Empire Stadium",
        "ranking": 3,
    },

    {
        "id": "boston",
        "city": "Boston",
        "name": "Harbor Knights",
        "fullname": "Boston Harbor Knights",
        "abbr": "BOS",
        "league": "Champions League",
        "division": "Atlantic",
        "overall": 89,
        "offense": 88,
        "pitching": 91,
        "defense": 89,
        "speed": 82,
        "primary": (18, 44, 78),
        "secondary": (160, 28, 43),
        "accent": (225, 190, 78),
        "stadium": "Harbor Fortress",
        "ranking": 9,
    },

    {
        "id": "philadelphia",
        "city": "Philadelphia",
        "name": "Liberty",
        "fullname": "Philadelphia Liberty",
        "abbr": "PHI",
        "league": "Champions League",
        "division": "Atlantic",
        "overall": 87,
        "offense": 90,
        "pitching": 85,
        "defense": 84,
        "speed": 83,
        "primary": (125, 22, 42),
        "secondary": (36, 90, 158),
        "accent": (245, 245, 245),
        "stadium": "Liberty Bell Park",
        "ranking": 13,
    },

    {
        "id": "baltimore",
        "city": "Baltimore",
        "name": "Blackbirds",
        "fullname": "Baltimore Blackbirds",
        "abbr": "BAL",
        "league": "Champions League",
        "division": "Atlantic",
        "overall": 84,
        "offense": 86,
        "pitching": 81,
        "defense": 85,
        "speed": 89,
        "primary": (20, 20, 25),
        "secondary": (238, 125, 25),
        "accent": (245, 245, 240),
        "stadium": "Blackbird Yard",
        "ranking": 18,
    },

    {
        "id": "washington",
        "city": "Washington",
        "name": "Sentinels",
        "fullname": "Washington Sentinels",
        "abbr": "WAS",
        "league": "Champions League",
        "division": "Atlantic",
        "overall": 82,
        "offense": 81,
        "pitching": 83,
        "defense": 84,
        "speed": 79,
        "primary": (18, 48, 102),
        "secondary": (185, 35, 48),
        "accent": (240, 240, 240),
        "stadium": "Sentinel Park",
        "ranking": 23,
    },

    # =====================================================
    # CHAMPIONS LEAGUE — CENTRAL DIVISION
    # =====================================================

    {
        "id": "chicago",
        "city": "Chicago",
        "name": "Wind Riders",
        "fullname": "Chicago Wind Riders",
        "abbr": "CHI",
        "league": "Champions League",
        "division": "Central",
        "overall": 88,
        "offense": 87,
        "pitching": 89,
        "defense": 90,
        "speed": 84,
        "primary": (32, 74, 138),
        "secondary": (170, 205, 235),
        "accent": (245, 245, 245),
        "stadium": "Wind City Field",
        "ranking": 11,
    },

    {
        "id": "detroit",
        "city": "Detroit",
        "name": "Iron Tigers",
        "fullname": "Detroit Iron Tigers",
        "abbr": "DET",
        "league": "Champions League",
        "division": "Central",
        "overall": 85,
        "offense": 84,
        "pitching": 87,
        "defense": 85,
        "speed": 82,
        "primary": (26, 36, 58),
        "secondary": (225, 105, 30),
        "accent": (205, 210, 220),
        "stadium": "Ironworks Park",
        "ranking": 16,
    },

    {
        "id": "cleveland",
        "city": "Cleveland",
        "name": "Guardians",
        "fullname": "Cleveland Stone Guardians",
        "abbr": "CLE",
        "league": "Champions League",
        "division": "Central",
        "overall": 83,
        "offense": 80,
        "pitching": 86,
        "defense": 86,
        "speed": 85,
        "primary": (68, 68, 75),
        "secondary": (175, 35, 43),
        "accent": (225, 225, 230),
        "stadium": "Guardian Fortress",
        "ranking": 21,
    },

    {
        "id": "stlouis",
        "city": "St. Louis",
        "name": "Archers",
        "fullname": "St. Louis Archers",
        "abbr": "STL",
        "league": "Champions League",
        "division": "Central",
        "overall": 86,
        "offense": 85,
        "pitching": 86,
        "defense": 89,
        "speed": 82,
        "primary": (145, 23, 42),
        "secondary": (238, 190, 55),
        "accent": (245, 245, 245),
        "stadium": "Gateway Grounds",
        "ranking": 14,
    },

    {
        "id": "milwaukee",
        "city": "Milwaukee",
        "name": "Lake Monsters",
        "fullname": "Milwaukee Lake Monsters",
        "abbr": "MIL",
        "league": "Champions League",
        "division": "Central",
        "overall": 79,
        "offense": 80,
        "pitching": 78,
        "defense": 79,
        "speed": 77,
        "primary": (15, 55, 88),
        "secondary": (55, 145, 125),
        "accent": (230, 188, 62),
        "stadium": "Monster Lake Park",
        "ranking": 29,
    },

    # =====================================================
    # CHAMPIONS LEAGUE — SOUTHERN DIVISION
    # =====================================================

    {
        "id": "atlanta",
        "city": "Atlanta",
        "name": "Blaze",
        "fullname": "Atlanta Blaze",
        "abbr": "ATL",
        "league": "Champions League",
        "division": "Southern",
        "overall": 90,
        "offense": 93,
        "pitching": 88,
        "defense": 87,
        "speed": 91,
        "primary": (155, 30, 38),
        "secondary": (240, 125, 35),
        "accent": (245, 210, 65),
        "stadium": "Blaze Field",
        "ranking": 6,
    },

    {
        "id": "miami",
        "city": "Miami",
        "name": "Tidal Sharks",
        "fullname": "Miami Tidal Sharks",
        "abbr": "MIA",
        "league": "Champions League",
        "division": "Southern",
        "overall": 82,
        "offense": 84,
        "pitching": 79,
        "defense": 81,
        "speed": 94,
        "primary": (10, 80, 105),
        "secondary": (25, 190, 188),
        "accent": (242, 100, 150),
        "stadium": "Tidal Bay Stadium",
        "ranking": 24,
    },

    {
        "id": "tampa",
        "city": "Tampa Bay",
        "name": "Storm Rays",
        "fullname": "Tampa Bay Storm Rays",
        "abbr": "TBR",
        "league": "Champions League",
        "division": "Southern",
        "overall": 84,
        "offense": 82,
        "pitching": 87,
        "defense": 86,
        "speed": 88,
        "primary": (12, 47, 88),
        "secondary": (80, 190, 220),
        "accent": (245, 220, 62),
        "stadium": "Storm Dome",
        "ranking": 20,
    },

    {
        "id": "nashville",
        "city": "Nashville",
        "name": "Sound",
        "fullname": "Nashville Sound",
        "abbr": "NAS",
        "league": "Champions League",
        "division": "Southern",
        "overall": 80,
        "offense": 82,
        "pitching": 77,
        "defense": 80,
        "speed": 84,
        "primary": (55, 28, 82),
        "secondary": (220, 155, 45),
        "accent": (245, 245, 245),
        "stadium": "Music City Park",
        "ranking": 26,
    },

    {
        "id": "neworleans",
        "city": "New Orleans",
        "name": "Voodoo",
        "fullname": "New Orleans Voodoo",
        "abbr": "NOV",
        "league": "Champions League",
        "division": "Southern",
        "overall": 78,
        "offense": 80,
        "pitching": 75,
        "defense": 78,
        "speed": 86,
        "primary": (62, 25, 82),
        "secondary": (35, 155, 105),
        "accent": (235, 190, 52),
        "stadium": "Bayou Ballpark",
        "ranking": 30,
    },
]


def getteams():
    """Return every team."""
    return TEAMS


def getteam(teamabbr):
    """Find one team by abbreviation."""
    for team in TEAMS:
        if team["abbr"] == teamabbr:
            return team

    return None


def getleague(league):
    """Return every team in a league."""
    return [
        team
        for team in TEAMS
        if team["league"] == league
    ]


def getdivision(league, division):
    """Return every team in a division."""
    return [
        team
        for team in TEAMS
        if (
            team["league"] == league
            and team["division"] == division
        )
    ]


def getrankedteams():
    """Return teams ordered strongest to weakest."""
    return sorted(
        TEAMS,
        key=lambda team: team["ranking"],
    )