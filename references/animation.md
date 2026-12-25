# Making ready-made clips play without faults

For humanoid clips from a library (a walk, half turns, quarter turns, stand-to-sit, sit-to-stand, idles, gestures, pick and put clips) played in a game engine on characters of different builds.

## The main idea

The clip is already good. Nearly every fault the reviewer saw came from something added on top of it. Measure the raw clip first, then add only what is still missing.

When a movement looks wrong, the order of things to change is:

1. the choice of clip,
2. where two clips join,
3. the route,
4. the furniture,
5. and only then a correction: for the legs, and for a hand that is **inside** something ([contact.md](contact.md)).

Never the pose of the spine or head, and never an arm that touches nothing. If no clip fits, ask for one. Do not synthesise the motion.

One exception, made outside the game and once per body: a resting clip whose palms hang above the thighs on this build ([seated-scene.md](seated-scene.md), section 3). The trunk, the legs and the head stay the clip's own, and nothing is pulled while the game runs.

## Labelling a clip library

- Label each clip from a **time profile** (where the hips and hands are, second by second), not from one total. A clip first labelled "gets up and walks" turned out to walk, sit down and then drink seated; six seconds of it were usable.
- Record for each clip: length, whether it loops, standing or seated, which body parts act, start and end pose, hand positions at the moments that matter, and where it is used.
- Note which clips share a start or end pose. Those are the ones that can join.
- For a seated clip, record per body how far the palms are from the cloth. The same clip rests on one body and hangs in the air on another.

## Joins

1. Two clips join at a moment where their poses already meet. Find it from the feet and the body's speed, not by eye.
2. Do not put a third clip (a breathing idle, say) between two that already share a pose. Its arms were 13.5 cm away from both; that was the arm twitch before sitting and after standing.
3. A turn clip plays whole. A half turn cut at 90 degrees stopped with a foot in the air. Use real quarter-turn clips for quarter turns, and walk other angles in a curve.
4. Do not melt two poses into each other when limbs would cross (crossing the legs, hands going from knees to thighs). Give an order: body first, then the leg lifts and passes over the knee, arms last and one after the other.
5. A walk starts by growing out of the standing pose. A separate "start walking" clip pulled the body back three frames at its join and then threw it forward.
6. Stride length approaches its target softly (about 0.2 s). Growing at a constant rate and then stopping slowed the body by 8 mm in one frame. Let it change only while the feet pass each other. Still growing as a foot landed, it pushed the body on over the rear foot and held it back over the front one, and every walk began with a lunge: 1.7, then 0.4, then 1.4 m/s. After the change the hips fell from 1.5 to 0.75 m/s, about as in a steady step. Read the hips' speed over the ground here, not `jerk`.
7. Stop on whichever foot fits. Tying the stop to one foot shortened the steps to 66 % and the walk turned into a shuffle.
8. Turn on the engine's loop-pose setting for looping clips. A walk whose last pose missed its first by 3 mm ticked once per cycle.

### Worked example: the joins around a seat

Clips hold the hips at different places relative to the body's root. A cross-fade closes that difference by sliding the body. Measured on two characters, in centimetres, positive in front of the root:

| Hips relative to the root | First body | Second body |
|---|---|---|
| End of the sit clip | -38.7 | -41.8 |
| Seated clip | -17.1 | -21.2 |
| Start of the stand-up clip | +3.3 | -1.2 |
| End of the stand-up clip | +40.6 | +37.6 |

1. Play each clip on the body itself and read hips and root on its first and last frame. The numbers differ per body, so a clip's own file is not enough.
2. For each join, gap = hips at the end of the outgoing clip minus hips at the start of the incoming one. Sit to seated on the first body: -38.7 - (-17.1) = -21.6, so the root has to move 21.6 cm backwards for the hips to stay where they are.
3. Move the root by that gap. Moving it during the fade keeps the hips still but shifts the feet by a few centimetres. Moving it during the sit clip, while the hips travel anyway, keeps both: the feet stayed within 6 mm.
4. If it is done during the fade, drive it by the transition's own progress, read after the animation has been applied. On a timer of the same length it ran a frame out of step and gave jolts of 14 to 28 mm at both ends.
5. Check instead of trusting the sum. From stand-up to walk the engine's root motion already carried part of the gap, and applying all 40 cm made the body rush; about two thirds of it was right.
6. Write a trace and look at the hips' change of step through the join (`tools/trace_check.py jerk`). Done right, sit to seated fell from 14 mm to under 3.

## Walking: why a planted foot slides, and how it does not

- **Cause.** In a turn the whole body rotated, planted foot included. The boot was dragged 15 cm and turned 100 degrees.
- **Fix.** Compute the walk on a straight line, then bend the line under the body. A foot stays where it landed on the line. With nothing else added the slide falls from 4.2 cm to 1 to 2 cm.
- Smooth the route: swing wide before a door, start turning before the corner.
- The hips face the middle between the rear and the front foot. Facing only forward twists the trailing leg by 46 degrees. The head enters a turn first.
- Height comes from the foot that stands, never from the one in the air, even where its toe dips through the floor. To find this fault, log the height of each foot in the mixed clip beside the final one; a check for sliding shows nothing, because the foot goes straight up. **The feet take the height at once, the body over about 0.25 s.** When the body took it at once too, a character in thick-soled boots shook on every step (13 mm per step against 3 mm in flat shoes).
- When weight moves from one foot to the other, the hips follow the same path smoothed over about 0.07 s. The feet stay where they are and the leg closes the few millimetres between.
- Limit how fast the hips' velocity may change (10 m/s² here). It removed the hardest moments without visible lag.
- If the toe would go into the floor, bend the shoe at the ball of the foot. The leg does not move.
- A few centimetres of offset left at a join are held, then given back over the next step in proportion to the distance that foot itself travels. Given back over time, it shakes.
- A foot's shadow is cast from that shoe's own outline. A round blob was rejected.

## Matching a walk to the game's speed

From [Motion](https://github.com/egebese/motion)'s stride study, and consistent with what was found here:

- A walk clip supports a range of speeds, not one. Prefer the playback rate closest to 1 times inside a narrow band (0.8 to 1.25 in its example) over stretching one clip to every speed.
- No single clip covers every speed. Keep a slow, a normal and a brisk walk and pick between them; when none fits, return "no" instead of playing a sliding walk.
- Let the contact roll from heel to ball during a stance. A foot planned as one rigid boot rotates through the floor at push-off; the hinge at the ball of the foot moves over a flat toe.
- Plan the sole in the ground's frame, then take out the advancing pelvis. Planning it relative to the body is what makes it slide.

## Arriving and stopping

- When a route ends in a curve, keep the offset between the bent and the straight foot positions and let it melt over the next step. Dropped in one frame, both shoes jumped 5 mm.
- After stopping, close the remaining distance with an eased glide (slow start, slow end), not at constant speed.
- Lining up behind the mark, so that the last metre is straight, only works for somebody who comes from behind it. From the front she walked half a metre past the mark and back round in 0.7 s, and her leg was thrown round by 24 cm in one picture. If the way in and the wanted facing are more than about 120 degrees apart, stop on the mark and play a turn clip there.
- The nearest walkable floor to a mark can lie behind a wall. The path then ends in the next room and the last step goes through the wall. Before using a sampled point, cast a line at chest height from the mark to it; if a wall is in between, there is no path, and she waits.
- Approach a seat from however the character arrived, with one turn, then a short back step, then the sit clip. Leave room for that turn in front of the seat; without it the character passes through the furniture.

## Sitting

- On the way down and up, the seat holds the body. No leg stretch is added while the hips are moving to or from the seat.
- **Build the seat to the body.** One character sat at 39 cm; soft seats were made 41 cm with 13 cm of toe room below, the base set back 18 cm, the backrest leaning 12 degrees. A clip made for another build leaves the shoes up to 6 cm in the air on the wrong seat: let the leg reach for the floor and the sole land flat, and leave a crossed leg's raised foot alone.
- The sit clip begins with the fingers inside the thigh (5.5 to 6.4 cm on these bodies). Keep the arms in their standing pose through the back step and the first 0.5 s of sitting, then pass to the clip over 0.4 s. Held longer than 0.6 s the hands come down through the lap instead.
- Feet do not have to reach the floor on a high seat such as a bed. Forcing them down bent the legs badly.
- After sitting the hips must not bob. A rise of 3.6 cm after landing read as "clipping into place"; 1 to 2 cm passed.
- Several people sitting and talking (where they sit, idles, resting hands, who looks at whom): [seated-scene.md](seated-scene.md).

## Hands and props

Hands that sink into things, pockets, handing over and letting go: [contact.md](contact.md).

- Grips fitted to the fingers are worth keeping. They are the one place where posing by hand was wanted.
- For taking, putting and drinking, first look for a ready clip. Use the part of it that fits this body and lead the hand to the object only over the last moments before contact (0.35 s here).
- The hand's target must be a **fixed copy** of the place, not the prop's own grip point. Once the prop is in the hand its grip point travels with the hand and the arm chases its own target (135 to 170 degrees a frame).
- A held object lies in the fist and leans with the hand. Kept world-upright it reads as "not gripped".
- Measure where the lips are on each head (15.5 cm forward and 1 cm above the head bone on one character). A guessed mouth point was inside the head.
- Clip parts are not automatically better. Shown three versions side by side (the first hand-posed one, a plain eased reach, parts of pick-up clips), the reviewer chose the plain reach with the sip taken from a drinking clip.

## The face

- Blink every 2.5 to 5.5 s, sometimes twice. Move the brows a little every 5 to 11 s while idle.
- Reactions (surprise, doubt, frown) play **before** the line they belong to.
- Match face shapes by name per head. A character never blinked because the code looked for another naming scheme.
- One part of the program owns a face. While an old rig's face was copied onto the new body every frame, the new one's own expressions never showed.
- Expressions, speech and the keys they need: [face.md](face.md).

## Layers that worked

As the system stood after the first accepted version (it has been reworked since; check before copying it). Base layer for the body; a gesture layer masked to the upper body so that talk gestures play over standing or sitting; a head layer; one layer per hand for grips; a thin breathing layer. Play part of a clip by starting a state at a time offset; use two states of the same clip when the second part must start elsewhere. A mirrored state gives the other hand's version. Added later: a level pose on the head layer for seated people, so that a look starts from the middle, and a place in time and a speed per person for the resting and the breathing clip.

## Filming it for review

- A camera fixed to the character's hips shakes with every step and hides shaking. Play the scene twice: the first time only record the path, remove everything faster than a second from it, then let the camera glide on that path the second time (sway fell from 20 mm to 0.5 mm).
- A foot-level shot shows every fault. If the walk is wrong, no camera saves the shot.
- Shallow focus hides faults. Before turning blur off, check round things for corners, grain direction on wood, and things passing through each other.
- Mute audio in automated play runs. Nobody is listening, and the person at the machine is.
