# Diamond Dynasty Legends

Shiven's baseball game for Python and pygame-ce. Lead the Seattle Sea Dragons or choose one of 29 other fictional teams in Quick Play. In Career, create a position player, starting pitcher, or two-way player and play through a high school season.

This is the **Final GitHub Demo**. The original game source and sound effects are included. No update installer is needed.

## Play on Windows

1. Choose **Code → Download ZIP** on GitHub and extract the whole ZIP.
2. Open the folder that contains `main.py`, `requirements.txt`, and `assets`. Open PowerShell in that folder.
3. With Python 3.13 installed, run these commands.

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py
```

On later launches, just run `py -3.13 main.py` from the same folder. If Python says it cannot open `main.py`, run `dir` and open the inner project folder if necessary. Keep the game files together so sound effects and saves load correctly.

## First game

- **Career** — Choose an empty slot, customize your player, then select **Start Career**. A two-way player can bat, field, and pitch in the opener. On scheduled starts, choose between key plays and pitching a full seven-inning game.
- **Quick Play** — Choose your team with the left and right arrow keys. Press Tab to switch to the opponent, then Enter to choose a difficulty. Press Space to start a pitch, swing while batting, or advance after a play. Press M to simulate the game.

| Action | Keys |
| --- | --- |
| Navigate and select | Arrow keys or WASD, then Enter or Space |
| Aim a pitch or move the batting target | Arrow keys or WASD |
| Swing, pitch, or attempt a catch in Career | Space |
| Sprint while fielding in Career | Shift |
| Go back | Esc |
| Toggle fullscreen | F11 |

Career progress stays in the local `saves/` folder. Back it up before replacing a downloaded copy. See the [build notes](FINAL_GITHUB_BUILD_NOTES.md) for more on the three slots, qualifiers, and Diamond 1250 tournament.

## Demo limits

Quick Play and Career are playable. The remaining game modes and Settings display a coming-soon screen. In Quick Play, all contact results in a hit and outs come from strikeouts, so games can run long and scores can be unusually high.
