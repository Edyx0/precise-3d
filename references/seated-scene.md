# People sitting and talking

What it took to make four people on a couch, an armchair and in a doorway play a two-minute conversation with library clips. Every fault below was seen by the reviewer in a finished film, while each clip on its own looked right.

## 1. The seating comes before the clips

Three people sat 63 cm apart on one couch, all facing the television. To look at a neighbour one had to turn the neck by 90 degrees, and from every camera the heads covered each other. No clip could repair that.

- Put people where each can see the others within about 50 degrees of straight ahead: one in an armchair at an angle, an empty cushion between the two on the couch, one standing in the doorway.
- Then measure the smallest distance between two heads over the whole scene. It went from 35 and 42 cm to 168 and 108 cm, and the remark "they overlap" stopped.
- Fix the seating with still pictures from the chosen cameras. It costs seconds; a film costs minutes.
- At a table, seat each body by its **belly**, not by the chair. Five of ours had been given the same place on the chair, and their hips stood at the table's edge: the trunks were 1, 11, 12, 18 and 23 cm inside the wood. The slim boy had to go back by 5 cm, the biggest man by 25. Skin the body in its seated pose, take the vertices at the height of the table top, arms left out, and move the seat back until the foremost one is 2 to 4 cm before the edge. Then draw the chair out until its back is behind the elbows (12 cm here).

## 2. Cutting a resting clip

Library talk clips are mostly gestures with calm stretches between them. An idle is one of those stretches.

- Measure the speed of both hands and the head per half second and take the calmest window: `tools/trace_check.py calm clip.csv handL handR head --seconds 7`.
- One idle began in the tail of a movement. The body gave the same jerk every 7.5 s, once per loop.
- A **pose** clip of two frames must not play. It looped thirty times a second and the hand that held a bottle trembled by 8 mm a frame; with the state's speed at 0 it was 0.2 mm.
- A **short** seated loop trembles by itself. Ours was 1.17 s long. The recorded person's small unrest came round again and again, 3.2 to 3.8 times a second: 1.5 mm from end to end at the hips, 3 at the knees, 3 to 5 at the head. Talking gestures played over it, and the viewer called it stammering. Played at 0.15 of its speed it is a slow sway, and the hips went from 0.56 to 0.01 mm (`trace_check.py shiver`).
- The same goes for the **standing** pose. A clip of two frames that differed by up to 5 mm at the head was looped every 1.03 s, so everybody who stood jumped back a little once a second. The engine's loop-pose setting closed the gap.

## 3. Hands that rest

A palm that lay on the thigh of the actor who was recorded hangs 5 to 9 cm above the thigh of another body. It reads at once as "hands in the air".

In this order:

1. **Look for another clip.** Measure, for every seated clip on every body, how far the palm is from the nearest cloth. 3 to 5 cm between the middle of the hand and the cloth is contact, for the hand is that thick. One body found its clip this way: the hands lay together on the crossed leg.
2. **If none fits, make the clip again for that body, once, outside the game.** Trunk, legs and head stay the clip's own. The arm's joints are searched so that
   - wrist and knuckles lie one hand's thickness over the **upper** side of the thigh,
   - the back of the hand points up,
   - the hand stays over the middle line of its own thigh, between half and three quarters of the way to the knee,
   - and each finger bends until its end touches.
   Then every frame is solved again so that the hand stays exactly where it lies while the trunk breathes.
3. Not at run time. Pulling hands to targets while the game runs is on the list of rejected things.

Things that went wrong on the way:

| Measured | What came out |
|---|---|
| distance to the nearest cloth | the hand slid down the outside of the leg, where cloth is near too |
| the same, with the palm's direction the wrong way round | both hands lay under the thighs |
| one starting pose for the search | one hand stood on its edge: the search had stopped in the first hollow. Five forearm turns as starts found the flat one |
| the clip read from a body that was off screen | the pose never arrived and the numbers looked fine. Set the animator to always animate, and look at a picture |

Look at the elbows too. An arm that rests on the thigh passes over the couch's arm, and a folded blanket that hung there was run through in every shot; the reviewer saw it at once. The blanket moved to the empty middle of the couch, the arm stayed as it was. Before filming, put the seated body and the furniture together and list what lies within a forearm's reach.

## 4. Everyone at a time of their own

People who start the same clip together, or share one breathing layer, rise and sink together. The reviewer: "they all sway at the same time".

- Start every resting clip and the breathing layer at another place for each person, and let them run between 0.9 and 1.1 times.
- Check it with `tools/trace_check.py sync a.csv b.csv`: the height of the head over the hips, slower than 0.3 s, in pieces in which nobody turns. Three people who had been called "swaying together" stood at 0.77 to 0.86. With times and speeds of their own it fell to between -0.17 and 0.07.

## 5. Looking at each other

- **The head starts from the middle.** In the talk clip the actor looked 60 degrees left and right on his own account. A look-at to the other side bent the neck until the head lay on the shoulder. Give a seated person's head a layer of its own with a level pose, and turn from there.
- **Only head and eyes turn.** With a tenth of the look given to the trunk, the hands slid 15 cm over the knees at every glance.
- The turn follows its target with a damped speed (0.27 s) and ends at 62 degrees. Eyes lead, and a blink covers a large change of target.
- Nobody stares at one point: let the target wander by 2 to 4 degrees every 1 to 3 s.

## 6. Reactions are written, not chosen by rule

One list for the scene, a row for each line: which camera, who looks at whom, who does what, and what every face shows, each with a delay in seconds.

- The listener's face answers **before** the next line begins. That is where the scene plays.
- Give two people different answers to the same sentence. Moods picked at random, or one mood for the scene, came out as "they look the same whatever happens".
- Change a posture (a leg put down, a lean forward) while the camera is somewhere else.
- An arm gesture played over another seated pose can pull the trunk with it. A raised bottle over one pose was upright, over the next the man lay over sideways. Look at each pairing once.
- How a face is made to show it: [face.md](face.md).

## 7. The camera

- A camera stands where a person could stand, chosen by hand, and follows nobody's head. Within a shot it glides 20 cm at most.
- Cut on a word or a look, listed in the same file as the acting.
- A camera of the game's own that sets itself after yours for one frame shows as a flash between two scenes. Hold the picture until the next shot is set.
