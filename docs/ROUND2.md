# Round two verification

Baseline `7b2ab7b` passed 43 existing tests. Adding the supplied review suite produced eight failures and one error. Run the new suite from the repository root with pygame-ce installed.

```bash
python -m unittest discover -s tests -v
python -m unittest tests.test_round2 -v
python -m tests.measure_manager
python -m tests.capture_views
```

## Evidence by change

| Change | How to check |
| --- | --- |
| Port 6080, second launch and local Python environment | [Launcher tests](../tests/test_launcher.py) hold an actual listening socket or an active lock. [Desktop smoke test](../tests/desktop_smoke.py) launches a temporary season under Xvfb, checks the noVNC page and matching password, sends SIGINT to the process group and checks the saved game. Run on Linux with desktop packages installed, port 6080 free and a project .venv. |
| Interrupts and crash recovery | [Signal tests](../tests/test_recovery.py) send SIGINT, SIGTERM and SIGHUP to a running Python process. [Interruption tests](../tests/test_interruption.py) check exactly one result across reopens. [Round two](../tests/test_round2.py) checks the 10–0 lead. Recovery simulates from a checkpoint, without replaying the interrupted pitch or awarding an automatic win. |
| Manager | [Seeded measurement](../tests/measure_manager.py) below and the round two power comparison. |
| Rewards | Both one-action cases in round two, the Career sim and full Manager game in [recovery tests](../tests/test_recovery.py). The earlier Quick Play integration test now expects zero profile games and zero credits after voluntary simulation. |
| Writes | [Recovery tests](../tests/test_recovery.py) inject a transient lock and persistent permission failures for profile, career and league. Old bytes must survive. A failure displays a warning. Changes in memory can still be lost if the user closes without saving successfully. |
| Amateur rosters | The roster test checks both teams, pitchers, box score and repeatability for school and college. [High school view](school.webp). |
| Uniforms, catchers and PCI | Round two compares both uniform regions and checks the catcher draw call. [Flight tests](../tests/test_flight.py) compare all three jersey poses and the contact radius. [Ready](plate.webp), [pitch](pci.webp), [swing result](hit.webp). |
| Short singles, hidden panel and defense | [Flight tests](../tests/test_flight.py) sample 3,000 contacts, click through a hidden pitch panel, compare caught and missed flies, and test early, late and missed ground plays. [Fly](defense.webp), [grounder](grounder.webp), [throw](throw.webp). |
| Cleanup and CI | Removed 29 starter stubs and five unreferenced implementations. See the [test workflow](../.github/workflows/game.yml) and the full import and gameplay suite after removal. |

## Manager simulation

30,000 fresh plate appearances per plan using the same team selection and seeds as the supplied review. Pitching rows are opponent results. No human input or live defensive plays enter this measurement.

| Plan | AVG | OBP | SLG | Walks | Strikeouts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Swing away | .265 | .316 | .403 | 6.95% | 19.68% |
| Work count | .236 | .335 | .341 | 12.98% | 22.88% |
| Power | .260 | .313 | .404 | 7.17% | 22.86% |
| Mix | .263 | .314 | .401 | 6.91% | 19.68% |
| Attack | .285 | .290 | .442 | 0.75% | 19.77% |
| Paint | .184 | .468 | .243 | 34.85% | 13.15% |

Power has only a small slugging advantage. Painting every pitch is expensive. These trade-offs warrant further testing in full games.

## Scope

[Captured views](../tests/capture_views.py) use the game renderer and scripted inputs, with chosen contact parameters for repeatable fielding situations. They do not measure input latency, audio or enjoyment.

Live pitches use an approximate trajectory with drag, gravity and roll. Fast simulation and Manager retain the statistical model. Manual grounders and throws to first are in Quick Play, Seasons and Championship. Career still schedules position-specific fly chances. Full relays, tags, manual choices for every runner, error scoring and multi-base throws remain future work.
