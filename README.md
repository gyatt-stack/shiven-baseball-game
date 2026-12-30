# Diamond Dynasty Legends

Shiven’s baseball game for Python and pygame-ce. Take the Seattle Sea Dragons into a rivalry game, build a career from high school, or run the dugout for one of 30 fictional clubs.

![The main menu with Shiven Storm at Dragon Harbor Park](docs/home.webp)

## Play in GitHub Codespaces

Close any running game. In a new terminal at the project root, run

```bash
git pull --ff-only
bash play.sh
```

Open the printed Codespaces link and enter the temporary password from the terminal. If needed, open the **Ports** tab, find the printed web port (usually 6080), leave it **Private**, open its forwarded address and choose **vnc.html → Connect**. Click inside the game for keyboard controls. Leave the terminal running. The remote display is silent.

## Play on Windows

[Download the game ZIP](https://github.com/gyatt-stack/shiven-baseball-game/archive/refs/heads/main.zip) while signed in to GitHub, then extract it. Open PowerShell in the folder containing `main.py`, `requirements.txt` and `assets`. With Python 3.13 installed, run these commands.

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py
```

For later games, run just `py -3.13 main.py`. All art and sound effects load locally. Use the arrow keys or WASD to navigate, Enter to select, Esc to go back, and F11 to toggle fullscreen.

**Updating from the demo?** Keep your old folder. Copy its `saves` folder into the newly extracted folder before the first launch. See [Saves](#saves) for compatibility details.

## Quick Play

Choose a club with A/D, press Tab to pick the opponent, then press Enter. Pick a difficulty with W/S and a game length with A/D. For a first game, try **Rookie, 1 inning** with the pitch guide on.

![A pitch approaching the strike zone against the Seattle skyline](docs/plate.webp)

| Situation | Controls |
| --- | --- |
| Batting | Press Space to start a pitch. Move the gold cursor with WASD, arrows or the mouse. Swing with Space just before the ball reaches the plate, or take the pitch. |
| Power swing | Press X during the pitch. More power comes with a smaller timing window. |
| Baserunning | Press B before the pitch to try stealing second with a runner on first and second open. Other advances are automatic. |
| Pitching | Select 1 fastball, 2 slider, 3 changeup or 4 curve. Aim and press Space to throw. Repeated locations get easier to hit. |
| Fly ball | Move the highlighted player to the gold ring. Hold Shift to sprint. Press Space late for extra reach. Settings lets you automate fly balls in team games. |
| After contact | Space skips the flight. On the result screen press R for a slow replay when offered, or Space to continue. |
| Pause | Press Esc or P to resume, simulate, or leave. While pitching, call a reliever before a pitch. M highlights simulation to the final score. |
| Box score | Press Tab to see the other lineup. Press R for a rematch in standalone games. |

Extra innings start with a runner on second. Starters are relieved after finishing a plate appearance at 97 or more pitches if a reliever is available.

## Career • Road to the Majors

![Career dashboard for a new two-way player](docs/career-hub.webp)

Pick one of three slots. Choose a position player, starting pitcher, or two-way player. On scheduled starts, choose key appearances or pitch until relieved. Player lock advances through teammates’ appearances. On a steal prompt, press S to go or Enter to hold.

1. Play four high school games and two qualifiers. A win in either qualifier earns a place in the ten-round Diamond 1250 knockout tournament.
2. On signing day, enter the draft or accept a five-game college scholarship. Missing the tournament or getting knocked out still leads to signing day.
3. Average two impact points per game to earn each promotion through A, AA and AAA. Hits, walks, runs batted in, steals, catches, pitching outs, strikeouts and wins contribute.
4. Win seven of twelve big-league games for a best-of-three title series. Re-sign or switch clubs in the offseason.

Spend training tokens in **Upgrades**. Every 100 XP earns a token. Practice or recover once between games. A completed game saves its actual box score totals. Leaving an unfinished game discards that game’s stats.

![A controlled center fielder tracking a fly ball under the stadium lights](docs/defense.webp)

## Other modes

| Mode | What to do |
| --- | --- |
| Seasons | Play a 162-game schedule. Press L to reorder the lineup or choose the starter, M to simulate one game, W for a week or F for the remaining regular season. Tab cycles standings and results. |
| Championship | Jump into a single-elimination playoff with your club. Each league has six teams and the first two seeds earn byes. In Seasons, three division winners and three wild cards qualify per league. |
| Manager | Play a separate 162-game run. Use L then B to substitute a reserve. In the dugout, choose an approach for each batter, try a steal, or call the bullpen. Manager games last nine innings plus extras. |
| Home Run Derby | Choose a club with A/D and any starter with W/S. Hit ten pitches for total home run distance. |
| Practice | Choose a hitter. Use 1–4 to repeat a pitch type and Tab to switch between hitting and pitching. |
| Local VS | Share one keyboard. Player 1 bats first. The batter uses WASD and Space or X. The pitcher uses arrows, 1–4 and Enter. Swap controls each half inning. |
| Friend Challenge | Leave the code blank to start. Send the resulting eight digits to a friend for the same ten pitches and a distance to beat. This works offline, with no live network play or score verification. |
| Player Packs | Earn credits by finishing games and derbies. Each pack adds three different hitters to your local collection of 270. |

![Dugout choices before a plate appearance](docs/tactics.webp)

![Swing timing and contact feedback](docs/hit.webp)

## Leaving a game

In league play, **Sim & Exit** finishes the game and records its result. If the process dies after play starts, reopening the league records a 0–1 forfeit. In Quick Play, simulating the entire game without playing earns no credits.

## Saves

Progress stays in `saves/`, outside Git. Each mode has its own file. Careers use `career_slot_1.json` through `career_slot_3.json`. An older `career.json` imports once when slot one is empty, leaving the original intact. On a normal save, a `.bak` copy keeps the previous version. To restore one, close the game and copy the backup over its matching JSON file. Set `DDL_SAVE_DIR` to use an alternate folder.

## Review and test

```powershell
py -3.13 -m unittest discover -s tests -v
```

The tests use disposable saves and dummy SDL video and audio. The [review guide](docs/REVIEW.md) lists the live code paths and manual checks. The [original demo](https://github.com/gyatt-stack/shiven-baseball-game/tree/74b52c50a98919faff9f593da77595cccdedf83a) is preserved in Git history.

## Art and credits

The cover, two ballpark views and batter and pitcher poses are original AI-generated illustrations for this game. The game renders the strike zone, baseball, fielders, movement and score overlays in pygame. Sound effects and umpire calls come from the original project.

- [Tabler Icons](https://github.com/tabler/tabler-icons) under the [MIT license](assets/icons/LICENSE)
- [Barlow Condensed](https://github.com/google/fonts/tree/main/ofl/barlowcondensed) under the [SIL Open Font License](assets/fonts/barlowcondensed-OFL.txt)
- [DM Sans](https://github.com/google/fonts/tree/main/ofl/dmsans) under the [SIL Open Font License](assets/fonts/dmsans-OFL.txt)
