# Foot slide in a GLB: using Motion Ground

[Motion Ground](https://github.com/egebese/motion) (MIT) is an offline editor for game animation. It opens a self-contained binary glTF, reports which foot moved and when, can bake a correction into a **copy**, and compares the copy with the original. It ships a `motion` command line, an MCP server and its own agent skill (`skills/motion-ground/SKILL.md` in that repository). This skill does not copy any of it; install it from its repository and follow its `ground/GETTING_STARTED.md`.

The steps below are from Motion Ground's own documentation (JavaScript 0.3.0-rc.9). `inspect` and `fix` were run with that version on its own example and on two recorded takes from a game; the result is in [tests/four-way](../tests/four-way/README.md). `compare`, the MCP server and `--issues` were not run.

## Where it fits here

Use it as a second opinion on a walk, at the point where [measure.md](measure.md) says "slide":

- You have the walk as a GLB (exported from Blender or the engine) and know the speed the game moves the character at.
- You want to know which foot slides, in which interval, before deciding what to change.

```sh
motion inspect walk.glb --clip walk --speed 1.20
motion fix     walk.glb --clip walk --speed 1.20 -o walk.fixed.glb --report fix.json
motion compare walk.glb walk.fixed.glb --clip walk --speed 1.20
```

`--speed` is net world travel in metres per second along +Z. It is not a playback multiplier. Leave unknown settings out instead of inventing them.

If a reviewer has named the foot and the moment, pass that instead of trusting detection:

```json
[{"side": "left", "start": 0.15, "end": 0.45, "marker": "toe"}]
```

Times are seconds from the clip's start. Verify the character's anatomical side first.

## How to read its answer

- Read `status` per clip: `inspected`, `repaired`, `unchanged`, `refused`, `compared`. A command can succeed and refuse the edit. A refusal with its `reasons` is a result; report it.
- Compare with the same clip, speed and issues you inspected with.
- Its measure is one point per shoe. A better number says nothing about the sole, the knee, balance or how the step looks. Look at approach, release, loop seam, hips and knees at normal and slow speed.

## Where not to trust it

Its own documentation is plain about this, and it matches what was learned here:

- It is a research preview. Its external test failed the general release gate (107 of 576 new recordings passed on the first attempt). Use it with a known game speed or a reported stance, not as unattended clean-up for a clip library.
- On two continuous takes (a start, a turn, a stop) it reported stances for both feet throughout and then refused both of its own edits with `unprotected-low-motion`. Cut down to the steady straight walk, it accepted both. Give it the cruise, not the whole take; expect refusals on anything else and treat them as an answer.
- It edits the legs only. Jolts in the body's path at a start, a stop or a turn stay exactly as they were.
- A pin can remove slide and still look wrong: several of its repaired clips had higher sole acceleration. That is the same lesson as the rejected leg corrections in [dont.md](dont.md).
- Flat ground and plain walks only. Not for a deliberate slide, a pivot, stairs, an airborne move or a moving platform.
- A baked repair is one more intervention on the clip. Under this skill's rules it comes **after** trying another clip, another join, another route and other furniture, and it is shown beside the untouched clip before it replaces anything. In the one test made here it did earn its place on a steady walk: about 2 cm of toe travel left by the game's own system went to under a millimetre, with the knee curve still smooth.

## Reading a foot-slide report (from its second skill, `skills/motion/SKILL.md`)

- Reproduce the report on the original file first. Write down clip, ground height, scale, speed, loop, the character's side, the contact point and the time range.
- Do not assume the boot on the left of the screen is the character's left boot.
- Convert frame numbers to seconds with the original frame rate and time origin.
- Confirm the support was meant. Do not pin a deliberate slide, and do not turn a skin-weight fault into a contact edit.
- After a repair, measure the same point in the same window in both playbacks, then look at the other foot, the start and release, the loop seam, the knee and any clamped samples. If the clip was already inside tolerance, say that.

## Its scripted Blender character

`characters/gauge/` in that repository builds a mannequin entirely by script: bones from one table in millimetres, body and clothing as separate skinned layers attached to the rig with no construction objects or modifiers left behind, and walks baked from a few gait numbers with the sole planned on the ground. It is a compact example of the "one script rebuilds everything" rule in [modelling.md](modelling.md). It is a mannequin, not a likeness, so it does not replace reading a drawn sheet.

## What this skill borrows from it

Not code, but habits worth keeping:

1. Inspect before editing.
2. Never overwrite the input; write a new file.
3. Refuse an edit that fails its own check instead of forcing it.
4. Report status and reasons, not just "done".
5. Say what the measurement does not cover.
6. A numerical pass is necessary, not sufficient, for visual acceptance.
