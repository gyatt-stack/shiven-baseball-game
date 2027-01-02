# Review guide

Start with [the recovered demo](https://github.com/gyatt-stack/shiven-baseball-game/tree/74b52c50a98919faff9f593da77595cccdedf83a) as the comparison point. The current entry point is [main.py](../main.py). See the [round two checks](ROUND2.md) for the changes since `7b2ab7b`. Unused starter modules remain available in Git history.

For the next review, compare the live game with [67dd53f](https://github.com/gyatt-stack/shiven-baseball-game/tree/67dd53f58608bd2a0982bd6d5c5f2ab8a1811d55). See [Road to the Legends](LEGENDS.md) for the exact scenarios, actual captures and limitations. Treat every scene in [concepts](concepts) as design material. Please separate verified improvements, partial work, untested claims, remaining defects and new regressions.

## Where to look

| Behavior | Active code |
| --- | --- |
| Scene routing, input scaling, focus and fullscreen | [Game](../game.py), [main menu](../screens/mainmenu.py) |
| Counts, contact, runners, scoring, substitutions and simulation | [Match](../engine/rules.py) |
| Timing windows, pitch flight, replay and live defense | [Gameplay](../engine/gameplay.py), [FlyBall](../engine/fielding.py), [ballpark renderer](../ui/ballpark.py) |
| Pause, simulation, box score and rewards | [Quick Play](../screens/quickplay.py), [box score](../screens/boxscore.py) |
| Audio events, channel gain and mute | [Audio](../engine/audio.py), [Settings](../screens/clubhouse.py) |
| Sprite timing and bat registration | [Motion](../ui/motion.py), [renderer](../ui/ballpark.py) |
| Five-pitch drill | [Cage](../career/cage.py), [integration tests](../tests/test_legends.py) |
| Career slots, player creation and training | [Career screen](../screens/careermode.py), [storage](../data/storage.py) |
| Personal appearances, stats, draft and call-ups | [PlayerLock](../career/playerlock.py), [progression](../career/progression.py) |
| Seasons, bracket and strategy | [schedule](../data/schedules.py), [league screen](../screens/league.py), [Manager](../engine/manager.py) |
| Card collection, settings and offline codes | [Clubhouse](../screens/clubhouse.py) |

## Manual checks

Run the [automated tests](../tests) first. For a manual test with fresh saves on Windows, run the following in a new PowerShell window in the game folder. The variable applies to that window only.

```powershell
$env:DDL_SAVE_DIR = Join-Path $env:TEMP ("ddl-review-" + [guid]::NewGuid())
py -3.13 main.py
```

- **First pitch** — Choose a one-inning game. Resize the window and try mouse aiming. Check that the cursor still lines up with the plate. Tab out during a pitch, return and resume. Check swing timing at both Rookie and Legend.
- **Scoring** — Try taking close pitches and fouling off a two-strike pitch. Steal with first occupied and second open. Compare runs on the line score with each team’s batting tab. Watch a replay and confirm the play only counts once.
- **Career** — Create each role in a different slot. Abandon one game and complete another. Reopen the app. Check the role, playing time, stats, XP and tokens. For migration testing only use a copy of the previous save.
- **Manager** — Swap a bench player into the first batting slot. Check the new leadoff hitter in the dugout, play one batter, simulate the half, change pitchers and finish the game. Reopen the season and verify the result was recorded once.
- **Challenge** — Share an eight-digit code between two machines. Compare the pitch sequence and target distance. Codes carry a seed and a self-reported distance.
- **Presentation** — Check the crowd, glove, bat and umpire sounds at normal volume. Check the game again with Sound Effects off. Verify F11 and focus changes on a real display.

## Scope

The game uses illustrated 2D views shared by all clubs. Fly balls use a timed fielding challenge. Ground balls and most baserunning are automatic. The runner on second in extra innings, short career seasons and knockout playoff format are intentional arcade rules. Seasons simulate the other clubs’ scores from team ratings. Local VS and Friend Challenge work without a server.

## Rechecking the December review

Compare against `e7b6559`. Run `python -m unittest tests.test_review_findings -v` for the 20 reported cases and `python -m unittest discover -s tests` for the full suite. The interruption tests check that reopening a season counts an interrupted game once and leaves completed games alone.

Run `python -m tests.measure_balance` to compare pitch locations and Manager tactics. In a 20,000-appearance Legend simulation, repeatedly aiming a fastball far outside produced zero hits and over 99% walks. This is a stress test. Check normal pitch sequences, two-player aim visibility, swing timing and defensive routes during live play as well. Headless tests cannot measure remote input lag or sound quality.
