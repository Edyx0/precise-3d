# Four ways to move one body

A test on the game this skill came from (WINNING NUMBERS, Unity 6, humanoid rigs, 60 fps). One character, moved in four ways, filmed by the same camera and measured with the same tool.

| | What moves the body |
|---|---|
| **1 No system** | The raw walk and idle clips on a plain Animator. The body is pushed along at the game's pace; the walk fades in and out over 0.25 s and a turn is a spin on the spot. |
| **2 Motion Ground** | Take 1, recorded bone by bone, exported as GLB and repaired by [Motion Ground](https://github.com/egebese/motion) 0.3.0-rc.9. |
| **3 The game's system** | The game's own movement code as it stood on the day: untouched clips joined where their poses meet, the walk computed on a straight line and bent, feet placed at once and the body following slowly. |
| **4 Game + Motion Ground** | Take 3, recorded and repaired by Motion Ground in the same way. |

Read these three choices before the numbers:

- **"No system" is the test's own construction.** The game walks at 1.08 m/s and the walk clip was made for 1.54 m/s. Pushing the raw clip at the game's pace with its own travel switched off makes the feet slide by design. That is the case Motion Ground is built for, and it is what a game without a movement system does, but the size of the slide in column 1 is chosen by this set-up.
- **Motion Ground bakes its repair offline**, so "together" means *Motion Ground applied to the game system's output*. The other order, the game's system playing clips that Motion Ground repaired first, was not tested.
- **Columns 2 and 4 are the same body and the same path as 1 and 3.** Motion Ground changed the legs only.

## 1. Straight walk: Motion Ground's accepted repairs

**Film:** [straight_walk.mp4](straight_walk.mp4) (the cruise three times at real speed, then twice at half speed; whole body above, feet below).

![straight walk](straight_walk.jpg)

The steady part of a five-metre walk, with the first and last second cut off (frames 90 to 246 of take 1 and 91 to 260 of take 3). `motion fix --no-loop` accepted its repair of both takes.

Motion Ground's own report (toe joint, the stances it inferred):

| Take | Stances | Slide per stance, median | After `motion fix` | Largest leg edit |
|---|---|---|---|---|
| 1 No system | 6 | 204 mm | 4.8 mm (peak 6.6 mm) | 27.6° |
| 3 The game's system | 6 | 25.9 mm | 0.00 mm | 7.1° |

The same yardstick for all four, measured in the engine on the played-back takes:

```sh
python3 tools/trace_check.py slide trace_TAKE.csv toeL --lift 0.012 --slow 99 --usual
python3 tools/trace_check.py rough trace_TAKE.csv kneeL --top 1
python3 tools/trace_check.py jerk  trace_TAKE.csv hips
```

| | Toe travel while low, median per span (left / right) | Knee off its smooth curve, worst (left / right) | Hips: largest change of velocity in a frame |
|---|---|---|---|
| 1 No system | 213 / 190 mm | 0.95° / 0.41° | 1.9 mm |
| 2 Motion Ground | 11.3 / 12.8 mm | 0.94° / 0.33° | 1.9 mm |
| 3 The game's system | 23.8 / 18.4 mm | 1.00° / 1.03° | 1.6 mm |
| 4 Game + Motion Ground | 0.2 / 0.1 mm | 1.14° / 0.86° | 1.6 mm |

"Low" is within 12 mm of the height the toe usually rests at, at any speed, so the spans include the roll of the foot at push-off; they are not pure slide.

What this says:

- On a steady straight walk Motion Ground took the toe travel of the plain take from about 20 cm to about 1 cm, and that of the game's own take from about 2 cm to under a millimetre.
- It did so without roughening the knee: the off-curve values stay near 1° in all four columns.
- On the game's take its largest leg edit was 7.1°. On this project a knee change of that size was seen when it came suddenly (see [references/dont.md](../../references/dont.md)); here the knee curve stayed smooth, so whether it shows is for the eye, on the feet row at half speed.

The slide in column 1 is easier to see on a squared floor, with a red disc where the ball of each foot comes down:

![Feet at half speed, raw clip pushed along and the game's system](feet.gif)

## 2. Whole route: edits Motion Ground refused

**Film:** [whole_route.mp4](whole_route.mp4) (five metres, a quarter turn, three metres; real speed, then half speed).

![whole route](whole_route.jpg)

On the full takes, with a start, a turn and a stop, `motion fix` found the stances, built an edit for each take and then **refused both** with `unprotected-low-motion`: the edit moved a low foot more than 5 mm outside the stances it had pinned. Both output files were byte copies of their inputs.

**Columns 2 and 4 of this film are therefore not what Motion Ground ships.** They are the edits it built and rejected, saved by calling its estimator without that check ([harness/unguarded.mjs](harness/unguarded.mjs)), and shown so that the refusal can be judged. With the guard on, column 2 equals column 1 and column 4 equals column 3.

| | Toe travel while low, median per span (left / right) | Knee off its smooth curve, worst | Hips: largest change of velocity in a frame | Frames above 3.5 mm |
|---|---|---|---|---|
| 1 No system | 213 / 182 mm | 1.5° | 17.6 mm | 8 |
| 2 Motion Ground (rejected edit) | 0.1 / 0.1 mm | 3.4° | 17.6 mm | 8 |
| 3 The game's system | 25.3 / 22.4 mm | 1.7° | 2.8 mm | 0 |
| 4 Game + Motion Ground (rejected edit) | 12.9 / 4.0 mm | 2.2° | 2.8 mm | 0 |

What this says:

- **Motion Ground does not touch the body's path.** The eight hard frames of column 1 (the instant start, the instant stop, the spin) are all still in column 2. The game's system has none, because shaping the body's path is what it does.
- **Outside a steady walk the rejected edits roughen the knee**: 1.5° to 3.4° and 1.7° to 2.2°. Its guard refused them, and by this measure it was right to.
- **Seen on the way:** in column 3 the boot tips stand about 1 cm higher at rest than in the raw idle (toe joint at 22 to 28 mm against 16 mm). The project's own earlier traces of the same character show the same heights, so this is the game system's state on the day and not an effect of the test.

## In short

| | Steady straight walk | Starts, stops, turns |
|---|---|---|
| Motion Ground alone | removes most of the slide a wrong pace causes | refuses; leaves the body's jolts as they are |
| The game's system alone | about 2 cm of toe travel left | no jolts |
| Both | under a millimetre, knee still smooth | Motion Ground refuses; the game's system is unchanged |

The two do different jobs. The game's system shapes the path and the joins; Motion Ground pins a foot inside a steady walk. On this one test they did not get in each other's way where Motion Ground accepted its own edit.

## Which looked better

A second viewer (Gemini, a model that watches video) was given both films slowed down, with the four columns shuffled and labelled only A to D. It sampled about one picture a second, so it cannot see single-frame faults.

| | Its ranking, most natural first |
|---|---|
| Straight walk | Game + Motion Ground, the game's system, no system, Motion Ground alone |
| Whole route | the game's system and Game + Motion Ground (could not tell them apart), no system, Motion Ground alone |

What decided it, checked against the traces:

- **Motion Ground alone came last.** Pinning the feet of a walk played 30 % too slow shortens the stride and bends the knees: mean knee bend 42.7° against 36.0° for the raw clip, largest gap between the ankles 0.60 m against 0.68 m. The slide is gone and the walk reads as a crouched shuffle.
- **The game's system and the combined version were close.** Their knee bend (37.0° and 37.2°) and stride (0.65 m both) are the same. On the straight walk the viewer preferred the combined version for a cleaner toe-off, with moderate confidence; on the whole route it could not separate them.
- It also saw, unprompted, the raised boot tip at the final stop in both versions that use the game's system.

So on this test, with a walk played 30 % slower than it was made: the game's system decided whether the walk looked right; Motion Ground on top of it was a small gain on a steady walk and changed nothing elsewhere; Motion Ground alone was ranked below the untouched clip. That is one character, one pace, one run and one viewer that samples a picture a second; the person who judges the game has not ruled on it.

## How it was made

1. `Record` in [harness/FourWayFilm.cs](harness/FourWayFilm.cs) plays takes 1 and 3 in the engine and writes the local position and rotation of every transform on every frame.
2. [harness/takes.py](harness/takes.py) turns each record into a GLB (skeleton and one animation, no mesh) and checks the way back: positions return to within 0.001 mm.
3. `motion inspect` and `motion fix --no-loop` run on the GLBs: the full takes, and the straight cruise cut out of them. For the full takes `unguarded.mjs` then saves the edits that were refused.
4. `takes.py csv` reads the baked GLBs back into records.
5. `Film` plays four records on four floors with one camera rule (the body's path with half a second of smoothing, so the camera does not rock with the steps) and writes pictures and a trace per take.

The harness is specific to that game and is kept here as an example of the method, not as a tool.

## Not in this folder

The bone records and GLB files are not included: they contain animation from a licensed clip library.

## Not checked

- No person watched either film from start to end before it was put here. A video model watched slowed, anonymised copies; single frames were looked at and the traces were measured.
- One character, one route, one run of each.
- Sitting, props and the face are outside Motion Ground's scope and were not part of the test.
- Motion Ground's `--speed` mode on an in-place loop, `compare`, `--issues` and its MCP server were not tried.
- Whether Motion Ground's repair survives being played through the engine's humanoid retargeting was not tested; the takes were recorded from, and played back on, the character's own skeleton.
