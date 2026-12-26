---
name: precise-3d
description: Build a 3D character that matches its approved drawing detail by detail, and make ready-made animation clips play on it without sliding feet, shaking, pops or limbs passing through each other. Use when modelling a head or body from a character sheet in Blender by script, when joining walk, turn, sit and prop clips in a game engine, when a reviewer says a model "does not look like the drawing" or a movement "shakes", "slides" or "looks artificial", when people who sit and talk look stiff, sway in step, or all show the same face, and before showing either to the person who judges it.
---

# precise-3d

Two jobs, one way of working: **measure the source first, change as little as possible, and judge with the picture the reviewer will see, not with a score.**

Everything here was learned on one game project: four human characters built from drawn sheets, moved with ready-made humanoid clips at 60 frames a second. The numbers are that project's. Treat them as starting points and say so when you quote them.

## Before anything else

1. Find out who judges the result and what they compare it with (the drawing, the raw clip, an earlier version). That comparison is the finish line.
2. Keep every original: the sheet, the clip, the last accepted model. Write new files beside them.
3. Read [references/dont.md](references/dont.md). It lists what was tried, rejected on sight, and why. Most of the rejected things looked like good ideas.

## Modelling a character from a sheet

Follow [references/modelling.md](references/modelling.md) in its order. The order is the method:

1. Lay the new sheet beside every existing character. If two could be mistaken for each other, stop and ask for another drawing.
2. Measure the whole sheet, enlarged and with a grid, before any modelling code (`tools/sheet_tools.py crop`, `dark`, `mirror`).
   Compare clay and sheet outlines with `overlap`.
3. Build the form in grey clay. No colour until the form stands in all four views.
4. Every pass: close-up pairs of sheet and model (`pair`), write down the three worst differences, fix exactly those.
5. Paint by rule from about 60 sampled points (`points`), including the shadows the drawing shades because of form.
6. Join head, body, bones and face shapes with one script, then look at it in the engine's own light under a sit, a walk and a talk clip.

Give each head or body to a fresh worker with a written brief and an empty folder: [references/worker-brief.md](references/worker-brief.md).

## Animating with ready-made clips

Follow [references/animation.md](references/animation.md). The short form:

1. The clip is already good. Measure it raw before adding anything.
2. Join clips only where their poses already meet. Find that moment from foot and body data, not by eye.
3. When something looks wrong, change the clip, the join, the route or the furniture. Do not correct the pose.
4. One correction to the pose survived review: the legs, so that a planted foot stays put. The foot goes to its place at once; the body follows slowly. Smaller exceptions are in `references/animation.md` and `references/seated-scene.md`: the arms hold their standing pose into a sit, a hand is led at the moment of contact, grips are posed to the fingers, a hand that is inside something is moved out by as much as it is inside (`references/contact.md`), and a resting clip whose hands hang in the air is made again for that body, outside the game.
5. Several people sitting and talking: [references/seated-scene.md](references/seated-scene.md). Seating first, then calm idles with a time of their own for each person, hands that touch, and looks and faces written line by line.
6. Expressions and speech: [references/face.md](references/face.md); `tools/face_keys.py` adds the keys to a finished head.
7. For an action with a hand (take, put, drink), look for a ready clip first and lead the hand only at the moment of contact. If no clip fits, ask for one.

## Measuring

[references/measure.md](references/measure.md) describes the per-frame trace and how to read it with `tools/trace_check.py` (`jerk`, `shiver`, `rough`, `slide`, `calm`, `sync`). Measure in seconds, render last.

For foot slide in an exported GLB walk, [references/foot-slide.md](references/foot-slide.md) explains how to use [Motion Ground](https://github.com/egebese/motion) as an inspector, and where it should not be trusted.

## Hard rules

- Never answer the reviewer with a score. Send the close-up pair or the side-by-side film.
- One change at a time, and measure it on **every** character. A fix for one body was the fault on another.
- A number that does not move while the picture stays wrong is measuring the wrong thing.
- Show the old and the new version side by side, once at normal speed and once at half speed, before asking for a verdict.
- If more than one earlier version exists and the reviewer says "the old one was better", cut the versions side by side and let them pick before touching code.
- Do not give the asset files of store-bought characters or clips to an AI tool, and do not ship them in a repository. Rendered footage is a separate question; check each asset's licence for both.
- Say what you did not check. A film nobody watched is not evidence.
