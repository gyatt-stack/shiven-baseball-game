# Road to the Legends • First playable milestone

[Game clip with audio](swing.mp4) · [Concept art and implementation](ART.md) · [Round two evidence](https://github.com/gyatt-stack/shiven-baseball-game/blob/67dd53f58608bd2a0982bd6d5c5f2ab8a1811d55/docs/ROUND2.md) · [Independent review guide](REVIEW.md)

Start from [67dd53f](https://github.com/gyatt-stack/shiven-baseball-game/tree/67dd53f58608bd2a0982bd6d5c5f2ab8a1811d55), the tested round-two revision following Claude’s review of `7b2ab7b`. Run `git rev-parse HEAD` in the checkout under review and include that hash in findings. The complete changed-file list is available with `git diff --stat 67dd53f HEAD`.

## What shipped and how to check it

| Area | Verified change | Evidence |
| --- | --- | --- |
| Hitting | Three swing choices, rating and difficulty scaling, configurable reticle and a left or right batting stance. C increases coverage and timing tolerance while reducing contact quality. X trades coverage for power. | [Before](https://github.com/gyatt-stack/shiven-baseball-game/blob/67dd53f58608bd2a0982bd6d5c5f2ab8a1811d55/docs/pci.webp) · [After](pci.webp) · [Timing and flight](hit.webp) · AtBat tests |
| Throwing | An optional second tap during the windup scales the sampled pitch location error. Centering at 72% of the windup leaves 42% of the original deviation. A bad tap can raise it to 160%. One tap preserves the usual control calculation. | [Release meter](delivery.webp) · test_release_only_changes_location_once |
| Presentation | Six batting and six pitching poses, team-colored jerseys, numbered backs, leg-cycle frames and fielding actions. CPU contact gets a follow-through before the fielding timer runs. | [Clip](swing.mp4) · [First base](throw.webp) · test_real_time_poses_through_follow_through and test_cpu_follow_through_preserves_fielding_time |
| Parks | The shared live camera loads different backdrops by career level. | [Before](https://github.com/gyatt-stack/shiven-baseball-game/blob/67dd53f58608bd2a0982bd6d5c5f2ab8a1811d55/docs/school.webp) · [School](school.webp) · [College](college.webp) · [Minors](minors.webp) · [Pro](plate.webp) |
| Sound | The game owns eight mixer channels. Five volume levels, global mute and PCI color persist. New music, contact sounds, crowd and celebrations respond to scene and play events. | [Settings](audio.webp) · AudioMix tests · [SDL mix in the clip](swing.mp4) |
| Career | The player card shows real career totals, a role-based ratings average, level, goals and progress. Tab changes batting side during creation. Existing slots without a handedness field default to right. | [Old hub](https://github.com/gyatt-stack/shiven-baseball-game/blob/67dd53f58608bd2a0982bd6d5c5f2ab8a1811d55/docs/career-hub.webp) · [New hub](career-hub.webp) · [Creation](creator.webp) |
| Recruiting | At 30 interest, choose Summit State for up to six draft-stock points or Cascadia for two tokens, three at 60 interest. The draft remains an immediate option. The campus survives reload and determines the school and roster. | [Signing day](offers.webp) · test_scholarship_gate_choice_and_school_identity |
| Training | C on Batting Cage starts five live pitches. Three fair balls earn 15 bonus XP on top of the normal 35. Completion costs 15 energy, uses one workout, gives up to one contact point and does not touch official stats or pack credits. Esc cancels. | [Cage](cage.webp) · test_five_pitches_one_reward_and_reload and test_cancel_does_not_spend_workout |

The new [integration tests](../tests/test_legends.py) use disposable slots. One scenario advances a legacy slot to year three with controlled wins, saving and reloading after each game or decision. The existing mode tests play through games for all three roles. Controlled wins check progression logic, not typical promotion difficulty.

### Reproduction

Use a fresh checkout with the dependencies in [requirements.txt](../requirements.txt). Run the following from the project root.

```bash
python -m unittest discover -s tests -v
python -m unittest tests.test_round2 -v
python -m unittest tests.test_legends -v
python -m tests.capture_views
python -m tests.measure_presentation
python -m tests.measure_presentation --clip
```

The last command needs FFmpeg, libx264 and SDL disk audio. It records 240 frames and plays the same seeded inputs through SDL’s audio clock to avoid encoder delays. The script checks that both passes produce identical game history. The screenshots use [scripted controls](../tests/capture_views.py) and selected pitches, fielding opportunities and career stages. All HUD values and players are rendered by the game. Concept art is catalogued separately.

Local Linux runs on Python 3.12 and 3.13 passed 86 tests each, with zero failures or errors. The 12 supplied round-two cases also passed as a standalone suite. The new suite adds 14 cases. A fast scene switch initially left music playing under the crowd. Recording the mix exposed it. Loop entry now starts immediately and a regression test checks both directions after 450 ms.

The initial [Windows jobs at d4048e6](https://github.com/gyatt-stack/shiven-baseball-game/actions/runs/53231085809) exposed two portability problems. SDL kept a malformed audio file locked after a failed decode. The loader now closes the disk file before decoding in memory. The test deletes the file immediately with the mixer still running. The career round-trip test also used the system text encoding when comparing the save to the reloaded slot. It now uses UTF-8 like the existing save reader. See the [latest checks](https://github.com/gyatt-stack/shiven-baseball-game/actions/workflows/game.yml) for results by commit.

### Rendering measurement

[Measurement script](../tests/measure_presentation.py), Linux, pygame-ce 2.5.9, 1280 × 720 canvas scaled to a dummy 1024 × 576 display. Each scene gets 60 warm-up draws followed by 600 measured draws. The 16.67 ms column counts draws over a 60 Hz frame budget.

| Scene | Median | 95th percentile | Over 16.67 ms |
| --- | ---: | ---: | ---: |
| Incoming pitch | 4.15 ms | 7.49 ms | 4 of 600 |
| Ball in play | 3.13 ms | 5.79 ms | 1 of 600 |

These numbers cover drawing and display scaling only. They exclude the game update, initial asset loading, input latency, network transport and hardware display synchronization. Encoding 60 frames per second does not measure the frame rate of a player’s device.

## Architecture audit and next milestones

| System | Audit at 67dd53f and current boundary | Next change and proof |
| --- | --- | --- |
| Game loop | [Game](../game.py) already routed events to a fixed 720p surface with viewport-aware input. Camera changes were hard cuts. | Keep the aim plane fixed. Profile cold starts and test resize, Alt-Tab, fullscreen and input on real Windows hardware. |
| Rendering | Three poses per athlete and painted-over dirt limited motion. [Motion](../ui/motion.py) now selects registered frames. [Ballpark](../ui/ballpark.py) caches jerseys and draws a shared projected field. | Add transitions, proper sprint phases, sliding and alternate catches. Record both handednesses and compare cleat registration and contact timing. |
| Audio | The old player belonged to the Career screen. [Audio](../engine/audio.py) now splits music, crowd bed, reactions, calls, menu, air, glove and bat sounds. | Add dirt, grass, footsteps, wall, debut and award events only as those plays exist. Check clipping, mute and voice overlap with a real output device. |
| Live play | [Gameplay](../engine/gameplay.py) uses the same PCI math as [rules](../engine/rules.py). [Flight](../engine/flight.py) supplies measured exit speed, launch, spray, drag and roll. Manager and fast sim still use probability tables. | Compare controlled outcomes against simulation across all ratings and difficulty levels. Confidence, batter tendencies, wall rebounds and errors need separate models. |
| Defense and running | [Fielding](../engine/fielding.py) gives control on flies and grounders, a timed dive and a race to first. Steals are manual, most other advances automatic. | Extend to throws to every base, tags, run-downs, double plays and jumps. Test forced and unforced situations for all outs and base states. |
| Persistence | [Storage](../data/storage.py) validates saves, preserves backups and reports failed writes. [Career](../screens/careermode.py) owns three slots and migrates older data. The postgame card now reports failed saves. | Add a versioned season ledger, fixtures for older slots, interrupted-write tests and game IDs for exactly-once credit. |
| Platform | [Launcher](../play.sh) reserves 6080. The actual Codespace at 67dd53f served noVNC, repeated the same password and recorded one 18–0 result on SIGINT from a temporary 10–0 game. The [workflow](../.github/workflows/game.yml) runs Linux and Windows tests. | Check interactive login, desktop input and timing on the new build. The web desktop is silent. |

### Career data flow

The creator owns identity, number, position, archetype and batting side. Career ratings combine the archetype with training, capped at 99. [PlayerLock](../career/playerlock.py) applies energy penalties, builds fictional rosters and simulates teammates until a user appearance. [Cage](../career/cage.py) shares the live controller and keeps workouts outside the official results path.

A finished match feeds [progression](../career/progression.py) once. It accumulates hitting, pitching, catches and steals, adjusts trust, energy, interest, draft stock and XP, and advances the active stage. The screen writes the slot and [Career UI](../ui/career.py) reads that state. Four school games lead to two qualifiers, then a possible ten-round knockout and signing day. College lasts five games. Draft stock and the college bonus assign one of 150 picks. A, AA and AAA stints last four, five and six games and need two impact points per game to advance. Seven wins in a twelve-game pro season qualify for the best-of-three title series. Offseason signing advances the year.

### Partial work and future phases

1. **Audit, graphics, sound and presentation** have a working first milestone. The plate camera is fixed. The overhead park is shared at every level. Poses switch discretely and the barrel does not articulate to every possible pitch height. The current mix uses limited takes and may repeat.
2. **Career foundation** should next add appearance, gear, physical dimensions and a season-by-season ledger. Keep career totals from older slots. Start new season records only where complete events exist. Use the ledger to compute rate stats, including sacrifice flies for OBP and earned runs for ERA.
3. **Amateur play** needs tryouts, depth charts, rivalries, conference schedules, more playable workouts, recruiting visits and an interactive draft board. Current practice stations other than the optional cage are menu actions.
4. **Professional play** needs roster competition, demotions, full schedules and contract terms. Current call-ups use impact points. Offseason offers switch clubs without salaries or negotiation.
5. **Advanced gameplay** should replace scheduled Career fly chances with live defensive assignments. Expand fielding and pitching only with repeatable trajectory and balance tests.
6. **Long-term career** needs trades, injuries, record tracking, awards and retirement. Store decisions and honors as year-specific events so the legacy screen can be rebuilt from saved facts.
7. **Polish** should follow real Windows and Codespaces playtests with keyboard, mouse, audible local playback and measured frame pacing.

### Untested and known limitations

The browser password prompt, interactive Windows controls, speaker mix, network latency, perceived smoothness, long-run competitive balance and live gameplay at 60 FPS remain unverified. The earlier Codespace result covers the launcher and interrupt path only. No new score is assigned. The test suite cannot establish the absence of defects.
