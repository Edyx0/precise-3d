# Brief for a modelling worker

One head or one body per worker, with a clean context, an empty folder and this brief filled in. Patching an earlier attempt in a long conversation did not converge; a fresh worker with a written brief did.

A brief for the accepted heads ran to about 1,000 words. Short-haired heads were estimated at 3 to 4 hours of work, long-haired ones at 5 to 6.

---

## Task: `<character>`'s `<head | body>` in Blender, as close to the approved drawing as `<the accepted example>` is to its own

You work in `<repository>`, on branch `<branch>`; do not switch. Use Blender headless only (`blender -b --python script.py -- args`). Never open its window, never connect to a running Blender, never open the game engine.

### Read first
- `references/modelling.md`: the method, its order and its finish line. **The order is the point.** Do the steps in that order and finish each one.
- `tools/sheet_tools.py`: crops with a grid, lifted darks, sheet and model pairs, mirrored overlap, colour points.
- `<path to the accepted example's scripts and final comparison picture>`: the code and the quality to reach. Read only. You may copy a file's *structure*; **every table of numbers starts empty and is read off this drawing**. Left and right are read separately.

### References (look at them yourself, full size, then cropped and enlarged)
- `<head sheet path>` (`<size>`): front, three-quarter, profile, back at one scale. **The master.**
- `<body sheet path>`: the same person, whole. Head size against the body (`<height>` m from hair top to soles) is taken from here.

### What is special about this character
`<Three to six sentences: age, build, mood, and the features someone would name first. End with what the face must read as and what it must not: "a decent tired man, not old, not angry, not comic".>`

### Traps on this sheet
`<What will mislead a measurement: which way the three-quarter view is turned, guide lines that are not part of the figure, a fringe that hides the forehead's edge in profile, stubble that is colour and not bumps, clothing that belongs to the other worker.>`

### Build
1. Read the whole sheet first, enlarged and gridded. Type every table from these pictures. Sample about 60 named colour points into a json file. No modelling code before this is done.
2. The form in grey, shown beside the sheet before Blender is started where possible.
3. Hair as one volume fitted to four silhouettes, then every lock edge as a line read off one view.
4. Grey clay in four views plus close-up pairs. No colour until the form stands. A first clay below 0.97 means the sheet was not read: go back to step 1. **Hand back here and wait.**
5. Paint by rule, the drawn shadows included. Compare the colour points after every pass.
6. Face shapes: `<names>`.

### Interface (the other half and the engine hang on it)
- Object, armature, bone and material names: `<list>`.
- Scale, origin and axes: `<hair top at z = … m, front centre at x = 0, which way the figure faces>`.
- The neck: `<a closed tube that follows the drawn lean and runs on below the neckline, so it ends inside the shirt>`. Write scale, origin, neck axis and joints into `README.md`.
- Triangle budget: `<number>`.

### Passes
Look at your own renders beside the sheet, write down the three worst differences, fix exactly those, repeat. **Close-up pairs first; numbers alone do not pass.**

Finish line: overlap at least 0.98 per view; landmarks under 1 % of head height; mean brightness difference at the points in single digits; the pairs can lie beside the accepted example's without an excuse.

### Rules
- Write only under `<output folder>`: scripts, renders (at most `<size>`), the `.blend`, the export, a short `README.md` and a `build.sh` that rebuilds everything with one command.
- Do not touch `<other characters' folders, the method folder, the engine's asset folder>`. Do not commit, push, install, download or start other agents.
- No generation service of any kind. No meshes from a store or from existing characters.
- One Blender at a time; commands about a minute, longer ones in the background.

### Hand back (at most 400 words)
First after the clay stands, before paint: the paths of the four-view comparison and the close-up pairs; overlap and landmark tables; triangle counts; the three worst remaining differences in plain words; and an honest answer to one question: **does the clay look as much like its drawing as the accepted example looks like its own?** Then wait to be told to go on.
