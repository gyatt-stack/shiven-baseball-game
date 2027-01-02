# Road to the Legends • Art direction

The [game capture](swing.mp4) shows what the Python build renders. The paintings linked below are separate visual references. Their text, stats, key labels and buttons are illustrative. The game uses fictional clubs and its own UI, artwork, scoring, timing and input rules.

## A • [Batting camera](concepts/batting.webp)

The supplied collage emphasized a low angle, a readable yellow aiming point and an unobstructed pitcher. The single-screen study reserves the center for the release. The game keeps the scoreboard left, puts the pitcher card on the right and moves the hitter panel opposite the batter. The reticle has a contrasting outline that works against dirt and grass.

On a 1280 × 720 canvas, draw one [stadium plate](../assets/art/lights.webp). Place outfielders near y=335 and the pitcher at (640,372). Register the batter’s cleats using the per-frame origins in [motion.py](../ui/motion.py), reflecting the image for lefties before printing the number. Crop the catcher and umpire below the plate. Overlay a 144 × 184 zone centered on (640,446). The cursor uses the same contact, difficulty and swing inputs as the hit test. Draw the baseball last at the position returned by the pitch model. The guide can be turned off.

The aim plane stays fixed throughout a pitch so camera motion cannot foul up mouse input. The pitch scales toward the camera and the field camera cuts after contact. A continuous camera pan and stadium-specific defensive cameras are future work.

## B • [Player animation](concepts/motion.webp)

The reference shows the kinetic chain from feet to hips to shoulders, plus the return to balance. It guides timing and silhouette selection. In the game, [batting](../assets/art/hitter.webp) and [delivery](../assets/art/delivery.webp) each use six independent 512 px cells. [Running and fielding](../assets/art/paths.webp) use 256 px cells. The catcher and umpire come from [plate](../assets/art/plate.webp). Neutral shadows survive tinting. The renderer caches cells and scaled poses so changing jerseys does not require per-frame pixel scans.

The 440 ms windup passes through set, lift, stride and rotation. Release and follow-through use pitch progress. The batter loads and steps as the ball approaches, accelerates on input and makes contact after 85 ms. The contact animation gets another 190 ms before defensive time starts. Runner frames follow progress between bases. Scoops and throws are tied to the fielding state. The sequence remains visibly stepped. Sliding, a full recovery cycle and continuous joint animation are future work.

## C • Stadiums

The [pro park](../assets/art/lights.webp) puts a dark sight screen against the Seattle sunset. [High school](../assets/art/school.webp) has a small set of bleachers and evergreens. [College](../assets/art/college.webp) has student stands and a campus tower. The [minor league park](../assets/art/minors.webp) has a river bridge and a smaller crowd. All four are used in the plate view. Shared plate geometry keeps the same aim coordinates across levels. Crowd gain increases with park size. The [overhead field](../assets/art/diamond.webp) is shared. Dugouts, moving spectators, animated lighting and unique wall geometry remain design work.

## D through J • Individual studies

| Reference | Design, reusable parts and Pygame integration | Motion, cost and remaining scope |
| --- | --- | --- |
| [D • Career home](concepts/hub.webp) | Anchor the player on one side and place the next decision near the top. [Current hub](career-hub.webp) uses a cropped player sprite, role-based overall, XP, results and a live goal. | Cache the park and portrait. Short goal-meter transitions, equipment, awards and contract panels remain planned. |
| [E • Creator](concepts/creator.webp) | Change one trait at a time beside a large preview. [Current creator](creator.webp) uses archetype bars, a printed number and a mirrored bat-side preview. | Change the cached pose only when selection changes. Full appearance layers, physical dimensions, gear and rotation remain planned. |
| [F • Fielding](concepts/fielding.webp) | Color-code the controlled player and landing point. [Current defense](grounder.webp) projects the ball and its shadow from one flight. | Reuse sampled positions for the trail. Running, a ground pickup and a throw to first are in game. Additional base targets and closer tracking shots remain planned. |
| [G • Pitching](concepts/pitching.webp) | Separate the pitch choice, aim and release cues. [Current pitching](delivery.webp) uses a teal timing band over the existing plate perspective. | Use one progress value for arm motion and timing. Replacing the camera with a reverse view would need a second matching set of drawings. |
| [H • Draft night](concepts/draft.webp) | Display the actual club, round and pick from progression. A stage, a modular lower third and a jersey would support the announcement. | Current selection uses notifications and crowd sound. Preload a stage once and animate the reveal. The podium and board remain concepts. |
| [I • Training](concepts/training.webp) | Put a measurable objective above the play. [Current cage drill](cage.webp) uses the career park, live pitch and swing code. | Share the core sprites. Indoor netting, lane changes and additional playable stations remain planned. |
| [J • Champions](concepts/champions.webp) | Tie the presentation to the clinching win. Title counts, notices and an audio cue are in the game. | A layered trophy lift, limited confetti pool and stadium light pass remain concepts. |

## Audio and sources

The original menu instrumental, three contact transients, low crowd bed and sustained celebration were generated for this project. Contact clips were cut from one recording and processed for different timbres. Loop edges have short fades. The game ships compressed Ogg files alongside the existing glove, bat, menu, umpire and air effects. No external music, league graphics or third-party sports game files were imported.

The six suggested YouTube videos could not be watched here. The implementation drew on pygame-ce documentation for [surfaces and subsurfaces](https://pyga.me/docs/ref/surface.html), [frame timing](https://pyga.me/docs/ref/time.html) and [sound and mixer channels](https://pyga.me/docs/ref/mixer.html). The game's source files contain the actual timing and gain choices.
