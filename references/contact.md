# Hands and arms that do not go through things

A clip was recorded on another body, on another chair. Played on yours, the hands sink into the thighs, the forearm lies in the arm of the couch and a finger comes out on the other side. The reviewer: "hands and arms can still pass through things", and "putting the ticket somewhere mostly looks wrong".

![Handing a ticket over and putting it into a pocket, before and after](../media/hands_before_after.jpg)

## In this order

1. **Measure what is inside what**, over the whole scene ([measure.md](measure.md), "Inside each other").
2. **Change the clip where it does not fit at all.** One angry gesture had been recorded on a chair without arms; on the couch both hands went below the seat. It was used on one line. Another gesture, recorded on a sofa, took its place, and most of the worst readings were gone.
3. **Then the limit below.** It moves a hand that is inside something by as much as it is inside. A hand that touches nothing is not touched. It is newer than the rest of this repository: checked in frames and by measurement, not yet accepted by the reviewer.

## The limit

After the clip and the feet, for each arm: a few round points on the forearm, the palm and the fingers, against the trunk, the other arm, the thighs and the seat. The wrist is moved by the way out, the elbow follows, the hand keeps its turn and the fingers keep their pose.

The shapes can be simple: an oval trunk with a few measured girths per body, tapered rods for limbs, boxes for the seat, its back and its arms. Measure the boxes on the model. A box 2.6 cm lower than the real arm of the couch left the fingers in it.

What made it stand still:

| Rule | Without it |
|---|---|
| **One way out per obstacle, always the same.** Thigh and seat: up. The other arm: ahead. The trunk: away from it. | With "the nearest way out" a hand between thigh and armrest went to and fro. One scene had 322 jerks over 2 cm in 23,500 body frames; with everything on this page it had 11 in 27,400, and those were quick reaches, walking arms and a head going forward to stand up |
| The way out grows from zero at the first touch and has no hard edge anywhere, below the hips too | a step of 2 to 8 cm as a point crossed the edge |
| Take hold in about 0.1 s, let go in about 0.35 s, but in 0.1 s too when the hand is on its way to something it has to touch | the hand dropped back and was lifted again; let go slowly everywhere, it would arrive 3 to 4 cm beside its place |
| At the narrow side of an armrest it has to be up at once (over 1 cm, not 3) | the fingers went down through the edge |
| Folded arms are left to their clip. Each wrist is then near the other elbow (12 to 15 cm here; nobody else came under 24) | the tucked hand was pushed ahead, through the other forearm, and the upper hand hung in the air beside the arm it lies on |
| Off while the hand is on its way to something it has to touch, back in softly afterwards | it never arrived, or sank in again on the way home |

Write the shapes as plain functions and sweep a point through them, a millimetre at a time. `python3 tools/contact.py selftest` does that for the ones in this repository, and `sweep` prints the way out so you can see an edge before anyone sees it on a character.

## The elbow

Describe the elbow by **one angle** round the line from shoulder to wrist, measured from where an arm hangs by itself. Keep it inside what a shoulder can do (here -45 to 95 degrees) and follow it softly.

- Worked out from a position, the elbow crossed to the other side of the body when the hand passed close to the shoulder: 17 cm in one frame.
- Everybody who asks where the elbow is has to get the same limited answer: the search for a good elbow, the solver and the wrist. When only the solver was limited, the hand was turned wrong by the difference.
- Turn the wrist against the elbow that **is there**, not the one that is wanted. Otherwise a resting hand rolls by a few degrees each time the search changes its mind.
- A table top belongs in that search. A hand resting on the table says nothing about the elbow, and with two people at supper the upper arm hung 7.8 cm inside the wood. Add a cost for how far the elbow and the forearm lie under a surface they are above in plan: 3.5 cm were left, under the edge where nobody sees them.
- Put a resting point in front of the shoulder. One that lay slightly behind it made the elbow jump 26 cm when the character leaned.

## Behind a cut

A character who is put somewhere behind a cut has to stand there from the first frame. Three things came late here, each for a few frames, and together they looked like a jolt:

- The hand lies on something the other arm carries. The coat goes with the arm, the arm with the body, the body after the hand. Run that circle until it rests **before** the first frame (16 rounds).
- The animation layers got their weights one frame after the body was moved: the shoulders rose by 6 cm in the second frame.
- The standing pose leaned on one leg and was drawn upright because the hands were busy: the hips slid 4 cm in a quarter of a second. Start upright when the hands have work.

The jump to the resting state is only for what was ordered **with** the cut. An order that came a frame later was settled at once too, and the trunk leapt 13 cm to follow the arm.

Check it by printing the hands for the first five frames after every cut. They should not move at all.

## Into a pocket

Three moves: to the opening, straight in, out again empty.

- The long side of the paper goes first, in line with the fingers. Held across, it went edge-on through the shirt beside the pocket.
- Into the inside pocket of a jacket the hand goes **across**, from the front, a little downwards. From above, with a ticket in the fingers, the hand stood in front of his face.
- Into a jacket that lies beside him the way in follows the forearm. A wrist bends about 50 degrees. Where the way in asks for more, the end of the paper starts 5 to 6 cm beside the opening: move the hand until the **end of the paper** is at the opening, half the way at a time (whole steps swing to and fro on a folded arm).
- The thing disappears when it is in, not after a fixed time. The sound belongs to that moment, and the shot waits for it, or the cut comes in the middle and the hand goes on in the next shot. Both read well. A thing that vanishes from an open hand does not.
- A T-shirt has no inside pocket. Let the hand go down out of the picture instead.

## From hand to hand

One holds out, the other takes. Sending both hands to the same point put one through the other. The giver's hand goes out and stays; the taker's hand comes to the thing, from the side where the giver's fingers are not, and closes before the other opens. The taker uses the hand that is nearer or already raised.

Two people sitting side by side, both looking ahead, have to cross their forearms for it: 5 to 7 cm inside each other here, whichever hand took. Cut instead. One holds the paper out, and in the next shot the other is looking at it in her own hand.

## Holding a thing

Photograph every hand that holds something from 45 cm away, twice: from the scene's camera and from the side. In the wide picture a fist around a ticket passes; from near it does not. What held up here:

- **Paper and bills**: the paper lies between the thumb and the side of the index finger. The index finger follows the back of the paper, bent about 40 degrees at the knuckle and 45 in the middle. The other three stay half open. At 54 to 66 degrees and 68 to 76 they closed to a fist and the ticket seemed stuck to it.
- **A pen**: the hand lies on the paper. Knuckles about 26 degrees higher than the wrist, the wrist 4 to 5 cm above the sheet, the pen at 55 to 60 degrees over the knuckle of the index finger. Pitched down from above, the wrist stood 15 cm up, and hand and forearm looked like one long arm.
- **An open palm on a table**: with the elbow lying out, the wrist has to turn about 135 degrees before the palm looks up. A limit of 95 left the hand standing on its edge with the thumb in the air. Allow the larger turn for an empty, open hand only; the sleeve hides it.
- **A hand laid in that palm**: level, palm down, with the flat fingers of a hand on a table. A grip made for a shoulder pushed the fingers 8 cm into the other hand.
- **A screen turned by its side**: four nearly straight fingers flat on the back, the edge in the fork of the thumb, the thumb bent onto the front frame. Make the place a child of the screen, so the hand follows while it turns.
- Measure from the shoulder to that edge before you blame the hand. Turned one way the edge was .89 m away and the arm could not reach it, turned the other way .53 m.
- Between two ways of holding, limit how fast the wrist may turn (1000 degrees a second here). Without the limit a hand with a torch was thrown round in one picture, the fingertips by 17 cm.

## Small jumps the limit makes itself

Found at 60 pictures a second in hands that only rested:

- The elbow was found anew whenever the hand began to touch: 5 mm at once. Let the new elbow come in with the push, from none at 0 to all of it at 12 mm.
- The best swivel of the elbow was searched in steps of 5 degrees, and a hand on the table twitched by 6 mm each time the best step changed. Fit a parabola through the best step and its two neighbours and take its lowest point.

## Letting go

- What falls to the floor falls by its weight. What is let go just over its place lies there after about a tenth of a second. With real weight, two dollar bills bounced off the fingers that dropped them and were gone.
- A seated character who gets up in front of a table is carried forward by the clip, into the table. Stand him up behind a cut, beside the chair.
