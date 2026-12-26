# precise-3d

An agent skill for building characters from measured drawings and for joining humanoid animation clips without foot slide, jolts or pops.

It combines a production workflow, four small Python tools and filmed Unity comparisons. Developed in Unity 6 with Mixamo clips on humanoid characters built by script in Blender. Most of its rules replaced something that was tried and rejected; `references/dont.md` lists those.

![Sitting down three ways](media/sit_down.gif)

*Sitting down at half speed, the same clips in all three. Left: one Animator state per clip, 0.25-second cross-fades. He lands on the seat, then slides 22 cm forward to its edge. Middle: the same controller tuned by hand for this body. Right: movement code written by the rules in this repository.*

## What it solves

Clips that look right alone can still produce visible faults where they meet and where a body has to arrive somewhere. The method deals with these cases:

| Problem | What the method does |
|---|---|
| Feet slide when the body turns or walks at another pace than the clip | The walk is computed on a straight line and the line is bent along the route, so a foot stays where it landed |
| The body shakes or jolts on every step, at a start, a stop or the end of a turn | A foot takes its height and place at once; the hips follow over a fraction of a second, with a cap on how fast their velocity may change |
| A pop where two clips meet | Clips join only at a moment where their poses already meet, found from foot and body data |
| Arms twitch before sitting; hands pass through the thighs; shoes hang in the air on a seat | Arms hold the standing pose through the first half second of the sit; the seat is built to the body's measurements |
| Legs pass through each other when crossing, or through furniture when turning | Limbs move in a set order instead of a blend; room for the turn is left in front of the seat |
| Hands float above the thighs, everyone sways in step, all faces look the same | Calm idles with a time of their own per person, a resting clip made again for the body, looks and faces written line by line |
| A model "does not look like the drawing" although its outline matches | The drawing is measured before any modelling, the form is judged in grey, and close-up pairs replace the outline score |
| Each fix breaks something else | One change at a time, measured on every character, shown beside the previous version |

It does not cover physics, uneven ground, crowds, or generating motion that no clip contains.

## Results

### A head from its drawing

![The drawing, the first model and the final one](media/head_before_after.jpg)

Both heads were made after the same drawing. The one on the right followed the rules in [references/modelling.md](references/modelling.md).

![The first head and the final one from all sides](media/head_turn.gif)

### A ticket from hand to hand

![Handing a ticket over and putting it into a pocket, before and after](media/hands_before_after.jpg)

Before, both hands went to the same point and through each other, and on its way to the inside pocket the hand crossed his face. [references/contact.md](references/contact.md) says what was changed.

### Around a seat

The route: walk up to a seat, stop, turn round, sit, get up, walk off. Two characters, three versions, the same clips and the same camera.

- **Untuned.** A plain Animator controller: one state per clip, root motion on, a fixed 0.25-second cross-fade, the body moved onto its mark before the turn.
- **Tuned by hand.** The same controller with its transitions worked on: the walk is steered at its mark and stopped at the right distance, its fades are 0.4 seconds, and at the three joins around the seat the root is shifted during the fade. That takes four distances, measured separately for each body.
- **This method.** Movement code written by the rules here. Its distances are measured from the clips on each body, not set by hand.

All pictures are at half speed. A red disc marks where the ball of a foot comes down.

### Stop and turn round

![Stop and turn round](media/stop_turn.gif)

Untuned, the walk drifts off its line and the body is moved 26 cm onto its mark with the feet standing still. Tuning fixes that. In both Animator versions he then turns right against the seat and a shin passes 10 to 12 cm into it. With this method the turn is played with room left for it and one step back brings him to the seat. The glance over the shoulder is the start of the sit clip and is the same in all three; here it comes after the step back.

### Sit down

![Sit down, second character](media/sit_down_2.gif)

The sit clip leaves her hips 42 cm behind the body's root and the seated clip holds them 21 cm behind it. Untuned, the cross-fade closes that gap by sliding her 21 cm forward along the seat. Tuning removes the slide by moving the root back during the fade, but then the feet have to give: they shift 3 to 5 cm on the floor after she has sat down. With this method the root moves back while she is still on her way down, so the seated clip takes over where the sit clip ended and the feet stay within 6 mm.

### Stand up and walk off

![Stand up and walk off](media/stand_up.gif)

Untuned, he starts from the front edge, is pulled back as the stand-up clip takes over and lurches when the walk fades in. Tuned, he rises from where he sat. With this method the first step also grows out of the standing pose.

### In numbers

Hardest jolt at the hips in each state: the largest change, on any axis, of the hips' step from one frame to the next, in millimetres at 60 fps (`tools/trace_check.py jerk`). On the test characters a clean walk stayed under 2.4 and about 5 was seen as shaking.

| | First character: untuned | tuned | this method | Second character: untuned | tuned | this method |
|---|---|---|---|---|---|---|
| Walk up | 10.6 | 7.2 | 2.8 | 11.0 | 7.0 | 2.7 |
| Stop | 10.2 | 2.6 | 2.0 | 10.1 | 1.9 | 2.0 |
| Turn round | 11.2 | 10.9 | 3.1 | 11.1 | 10.7 | 3.1 |
| Sit down | 14.3 | 3.0 | 2.3 | 13.6 | 3.2 | 2.0 |
| Seated | 14.4 | 2.9 | 2.0 | 13.7 | 2.5 | 1.6 |
| Stand up | 24.6 | 4.6 | 2.5 | 23.9 | 5.0 | 2.7 |
| Walk off | 6.5 | 6.5 | 2.8 | 6.5 | 5.9 | 2.7 |

| | First character: untuned | tuned | this method | Second character: untuned | tuned | this method |
|---|---|---|---|---|---|---|
| Hips slide along the seat | 22 cm | 0 | 0 | 21 cm | 0 | 0 |
| Shin inside the seat during the turn | 12 cm | 10 cm | 0 | 13 cm | 10 cm | 0 |
| Toes shift after sitting down | 15 to 20 cm | 5 to 7 cm | under 1 cm | 17 to 20 cm | 3 to 5 cm | under 1 cm |

Tuning by hand solves the seat. What it leaves are the jolts where a walk or a turn begins, the leg through the furniture and the feet that shift, and its distances have to be measured again for every body and every new pair of clips. This method takes about two seconds longer over the route (16.5 against 14.7), because it walks a little slower and adds the step back.

[tests/four-way](tests/four-way/README.md) puts a walk beside [Motion Ground](https://github.com/egebese/motion), an open-source foot-slide repair tool, alone and on top of this method.

## Contents

| | |
|---|---|
| [SKILL.md](SKILL.md) | Entry point for an agent: when to use the skill, the order of work, the hard rules |
| [references/dont.md](references/dont.md) | What was tried and rejected, what the reviewer said, why it failed, what replaced it |
| [references/modelling.md](references/modelling.md) | From a drawn sheet to a head and a body |
| [references/animation.md](references/animation.md) | Joins, walking, turning, sitting and props |
| [references/contact.md](references/contact.md) | Hands and arms that do not go through things: contact limit, elbow, cuts, pockets, handing over |
| [references/seated-scene.md](references/seated-scene.md) | People sitting and talking: seating, idles, hands that touch, looks, reactions, camera |
| [references/face.md](references/face.md) | Face keys, expressions that come and go, speech from the written line |
| [references/measure.md](references/measure.md) | What to record every frame and how to read it |
| [references/foot-slide.md](references/foot-slide.md) | Inspecting foot slide in a GLB with Motion Ground |
| [references/worker-brief.md](references/worker-brief.md) | Brief template for handing one head or body to a fresh agent |
| [tools/sheet_tools.py](tools/sheet_tools.py) | Gridded crops of a drawing, drawing-and-model pairs, outline overlap, colour at named points |
| [tools/trace_check.py](tools/trace_check.py) | Shaking, off-curve joints, planted-foot travel, the calm part of a clip and shared sway from a per-frame CSV |
| [tools/contact.py](tools/contact.py) | The way out of a limb, a trunk or a seat, and a sweep that shows its hard edges |
| [tools/face_keys.py](tools/face_keys.py) | Blender: adds eleven expression keys to a finished head, sized by its own mouth, brows and lids |
| [tests/four-way](tests/four-way/README.md) | The comparison with Motion Ground: films, tables, harness |

Start with `references/dont.md` to see which fixes failed, why, and what replaced them.

## Install

```sh
git clone https://github.com/Edyx0/precise-3d ~/.claude/skills/precise-3d
cd ~/.claude/skills/precise-3d
```

The tools need Python 3 with numpy and Pillow. Each one checks itself:

```sh
python3 -m pip install numpy pillow
python3 tools/trace_check.py selftest
python3 tools/sheet_tools.py selftest
```

## Usage

Reading a per-frame trace (`t`, then `NAME_x`, `NAME_y`, `NAME_z` per point, in metres):

```sh
python3 tools/trace_check.py jerk  run.csv hips            # shaking and pops
python3 tools/trace_check.py shiver run.csv hips head      # trembling that never stops
python3 tools/trace_check.py rough run.csv kneeL --top 7   # a joint leaving its smooth curve
python3 tools/trace_check.py slide run.csv toeL --usual    # travel of a planted foot per stance
python3 tools/trace_check.py calm  clip.csv handL handR    # the part of a clip to cut an idle from
python3 tools/trace_check.py sync  a.csv b.csv             # do two people sway together
```

Adding expression keys to a head (needs Blender; the input file is not changed):

```sh
Blender -b --factory-startup --python tools/face_keys.py -- in.blend out.blend Head Brows --sheet looks/
```

Measuring a character sheet:

```sh
python3 tools/sheet_tools.py crop   sheet.png 0,0,700,900 2 front.png 50   # enlarged, with the sheet's pixel grid
python3 tools/sheet_tools.py mirror sheet.png 0,700 2100,2800 0,900        # front against mirrored back
python3 tools/sheet_tools.py overlap side.png 700                          # outline overlap per view
```

Each tool prints its full usage when run without arguments.

## Scope

- The workflow was developed with Mixamo humanoid clips in Unity 6 at 60 frames a second. Other rigs and engines need fresh measurements.
- It is a method and a set of measuring tools, not a runtime. The movement code is yours to write; `references/animation.md` says what it has to do.
- No models, drawings or clips are included. The engine code under `tests/four-way/harness` produced the pictures; it depends on the game's own movement code and assets, so it can be read but not run from here.
- The thresholds in `references/measure.md` come from the test characters. Measure a clean walk on your own rig first and set yours from that.
- Known limitation: at rest the test character's toe joints sit about 1 cm higher than in the original idle clip.

## Licence

Code and text are MIT, see [LICENSE](LICENSE). The films and pictures under `media/` and `tests/` show characters from the game WINNING NUMBERS; they are included for illustration and are not covered by the MIT licence. Motion Ground is a separate project under its own MIT licence; none of its code is included.
