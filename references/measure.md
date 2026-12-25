# Measuring movement

A measurement is for finding the frame to look at. It is never the answer given to the person who judges the result.

## The trace

Every frame, after animation and any correction, write one row:

```
t,hips_x,hips_y,hips_z,head_x,head_y,head_z,footL_x,footL_y,footL_z,footR_x,footR_y,footR_z,kneeL,kneeL_clip,...
```

Positions in metres in world space, time in seconds, angles in degrees. One file per person. Add what the fault needs: hands, the state name, the knee angle after correction and the clip's own knee angle on the same frame.

Record the **raw** motion once (clip only, no corrections) next to the corrected one. Tuning against a recorded run outside the engine takes seconds; a try inside it took two minutes.

## Reading it

`tools/trace_check.py` needs only Python with numpy.

```sh
python3 tools/trace_check.py jerk  run.csv hips          # shaking and pops
python3 tools/trace_check.py shiver run.csv hips head # trembling that never stops
python3 tools/trace_check.py rough run.csv kneeL --top 7 # a joint leaving its smooth curve
python3 tools/trace_check.py slide run.csv footL         # travel of a planted foot per stance
python3 tools/trace_check.py calm clip.csv handL handR   # the part of a clip to cut an idle from
python3 tools/trace_check.py sync a.csv b.csv        # do two people sway together
python3 tools/trace_check.py selftest
```

### jerk: change of velocity from frame to frame

How much the step between two frames changes from one frame to the next, in millimetres, scaled to 60 fps. It is the second difference of position, taken per axis; the largest axis is reported. It is not jerk in the physical sense, and it needs evenly spaced samples: the tool warns when a frame is missing.

| Value at the hips | What it was |
|---|---|
| up to 2.4 mm | a clean walk |
| 3.5 mm and above | worth looking at |
| about 5 mm | called "shaking" by the reviewer |
| 14 mm | a visible jump |

Measured on three human characters. Other builds, speeds and cameras will move these marks.

Then look at **when** the peaks come:

1. **Every step cycle** (every 67 frames on one walk): look in the loop first: the loop seam, a height table, the weight change.
2. **Once or twice**: look at what changes at that moment, most often a join between two clips.
3. **Irregular**: split the total into its parts (the clip alone, the height table alone, the foot correction alone) and measure each. That split found the culprit when one character shook and the others did not.

### shiver: trembling that never stops

`jerk` finds a jump and says little about a small tremble, because every step in it is tiny. `shiver` reads the movement between 2.2 and 12 beats a second in pieces of three seconds and takes the median, so a gesture now and then does not count.

| Hips of a seated person | What it was |
|---|---|
| 0.5 to 0.6 mm at 3.2 to 3.8 a second | "they tremble when they sit and talk" |
| 0.01 to 0.03 mm | still, after the clip was slowed down |

If everybody in the scene trembles at nearly the same beat, look in the clip they share. Take the trace in the built program at its full frame rate: a film of 30 frames a second, checked for steps over 2 cm, showed none of this. A head that looks around on purpose reads 0.5 to 1 mm, so compare the hips first.

### rough: off the smooth curve

For each sample, its distance from the curve through the two samples before and the two after. Use it on the knee angle and compare with the same measure on the clip's own knee: 0.9 degrees against the clip's 0.8 was accepted; a knee path 6.5 cm off was not, 2 cm was.

Foot slide alone misleads. On these characters, with the leg nearly straight, 5 mm at the foot were 8 degrees at the knee, and the eye goes to the knee.

### slide: a planted foot

Horizontal travel while the foot is low (within `--lift`, 2 cm by default) and slow (under `--slow`, 0.3 m/s by default). Both are needed: a swinging foot passes low too. The speed gate also hides a gross slide: a foot dragged at walking pace is never slow, so no stance is found. If the worst value looks too good, run again with `--slow 99` and a small `--lift` and read the median. A median of 0.3 mm per frame was invisible; 1 to 2 cm per stance passed; 4 cm and more was seen as sliding. The start of a walk and the moment of sitting down are the usual worst places.

For an exported GLB walk, see [foot-slide.md](foot-slide.md).

## Other checks that earned their place

- **Pops.** A major bone's rotation per frame during a transition above 8 degrees *and* above 1.5 times the fastest that bone moves elsewhere in the same run. A plain "3 times the median" flags the walk clip's own knee swing.
- **Through each other.** Distance of hands to thighs, of the lower legs to each other, of skin to furniture boxes, over the **whole** run. A check that only ran while seated missed hands entering the thighs while standing.
- **Arrival.** Distance and angle to the mark when the character stops. Within 5 cm was the working limit; a few millimetres is reachable.
- **Hands at rest.** Middle of the palm (between wrist and middle knuckle) to the nearest cloth, per body and clip: 3 to 5 cm touches, 7 to 9 cm was seen as floating. Distance alone also accepts the side and the underside of the leg, so read the height over the upper side as well.
- **Together.** `trace_check.py sync`: do two people breathe in step? 0.77 to 0.86 was seen as swaying together.
- **Heads apart.** The smallest distance between two heads over a whole conversation. 35 to 42 cm read as overlapping.
- **Seat.** Gap between hips and seat, rise and fall of the hips once seated, how far the soles leave the floor.
- **Frame sheet.** A dump of 24 frames looked at one by one. A half-transparent doubled leg in a blurred frame means a jump inside that frame.

## Inside each other

"Hands to thighs" finds what you thought of. To find the rest, ask it of everything:

1. While the scene plays, write down for about ten moments a second where each body's bones are and what is in the picture. Do nothing else then, so the run stays even.
2. Afterwards put each moment back, and test points on the forearm, palm and fingers against the closed meshes of that body, of the others and of the furniture near it. Keep how deep, in what, and in which shot.
3. Join neighbouring moments into one case: depth, length, limb, thing. Sort by depth times length and look at the pictures of the first ten.

Traps: a thing that is held is always "inside" the hand, so leave it out. Clothes that are sewn on have no closed mesh of their own. And let the tool say how many moments it finished. One that had stopped with an error reported "nothing inside", and it was believed for an evening.

Up to about 2 cm in cloth or a cushion looks like something soft. The same 2 cm in wood is seen.

## Order of work

1. Trace first: a run can be measured in under a minute without recording pictures.
2. Look at the frames the trace points to.
3. Film last, old and new side by side, normal and half speed.
4. Have a second viewer watch if you can, with slowed clips. Check every fault it reports against frames before acting on it: half of one such list turned out to be camera angle.

## What a measurement cannot do

- An overlap of silhouettes cannot see a face.
- A slide number cannot see a knee.
- A passing test cannot see a film nobody watched.
- A number that stays the same while the picture is still wrong is measuring the wrong thing. Change the measurement, not the picture's verdict.
