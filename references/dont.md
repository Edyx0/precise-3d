# What not to do

Each row was tried on a real project and rejected by the person judging it, usually on sight. "Said" is that person's remark, translated. The numbers are that project's.

## Animation

### Corrections added on top of clips

The verdict that ended four rewritten versions: *"the more we change on top of the ready-made animations, the more it breaks"*, and a day later: *"apply interventions while disturbing the originals as little as possible, otherwise it looks more artificial after every one"*.

| Do not | Said | Why it failed | Do instead |
|---|---|---|---|
| Hold feet, lift seats, pull hands to targets and cut turns at run time | "more artificial after every intervention" | each correction fought the clip's own motion | play the clip untouched; change clip, join, route or furniture |
| Reach with a straight IK line, an arc, or a delayed slow reach | "the arm follows a stiff path, through his torso and the table" | a hand moving alone has no body behind it | a ready clip for the action, hand led only at the contact; or a plain eased reach if that is what was accepted |
| Add a look-at or head bow before grasping | "bowing the head and stretching the arm straight out looks very mechanical" | an added pose with no weight shift | let the clip carry the head |
| Use a clip against its grain (a twisted backward walk for a straight back step) | "the character bends, it looks very bad" | the clip's root travelled diagonally; straightening it bent the body | leave that action plain until a fitting clip exists, and ask for one |
| Put an idle between two clips that already share a pose | "a sudden hand and arm adjustment before sitting and after standing" | the idle's arms were 13.5 cm away from both | join the two clips directly |
| Cut a half-turn clip at 90 degrees | feet "very elastic", legs through each other | the cut left a foot in the air | play turn clips whole; use quarter-turn clips |
| Cross-fade into crossed legs | "like a fixed state fading in", legs through each other | a blend takes each joint the shortest way and knows nothing of what lies between | give the limbs an order: body, leg over the knee, arms last |
| Keep a held object world-upright | "always vertical, not like it is gripped" | the hand turns, the object does not | the object lies in the fist and leans with it |
| Push a hand out of things by the nearest way | "there are still hitches in the animation" | the hands trembled: the nearest way changes sides from frame to frame | one fixed way out per obstacle ([contact.md](contact.md)) |
| Send two hands to the same point to hand something over | "hands and arms can still pass through things" | both arrive in the same place | one holds out, the other takes from its free side |
| Put a thing into an inside pocket from above | "putting the ticket somewhere mostly looks wrong" | the hand stood in front of his face | across, from the front, long side first |
| Let paper fall from the hand by its weight onto the table | found in the frames | it bounced off the fingers and was gone | let go just above, it lies there in a tenth of a second |
| Lead the hand to the prop's own grip point | arm flailing after every touch | the target moves with the hand once the prop is taken | lead it to a fixed copy of the place |
| Give everyone the same idle, or one breathing layer started together | "they all sway at the same time" | same clip, same start, same speed | another start and speed (0.9 to 1.1) per person |
| Use a resting clip as it is on another build | "the hands stand in the air in a strange place" | palms 5 to 9 cm above the cloth | another clip whose hands touch, or the clip made again for that body, outside the game |
| Play a pose clip of two frames | "it trembles here and there" | it loops thirty times a second | speed 0 |
| Cut an idle where it is convenient | the same jerk every 7.5 s | it began in the tail of a gesture | take the calmest window (`trace_check.py calm`) |
| Start the expression with the cut | "everybody starts the expression after entering the scene" | cut and look on the same beat, the face needs a third of a second | the cut finds it half way ([face.md](face.md)) |
| Hang a blanket over the arm of the couch somebody sits against | "his arm goes into the blanket" | the furniture was dressed before anybody sat | dress it after, or move the blanket, not the arm |
| Turn a seated person's trunk with the look | hands slid 15 cm over the knees | a tenth of the look went to the trunk | head and eyes only |
| Look from the clip's own head pose | the neck broke sideways | the clip already looked 60 degrees the other way | a level head on a layer of its own |
| Seat three people side by side and let them talk | "they overlap", "the looks are not natural" | 90 degrees to a neighbour's face, 35 cm between heads | seat them so that a look is within 50 degrees |
| Lower the feet to the floor on a high seat | "bends too much, does not look good" | the legs are forced into a pose the clip never had | feet may hang on a bed |

### Leg corrections (the one place a correction was allowed)

Five versions were rejected in one evening. Each fault came from a correction, not from the clip.

| Do not | Said | Why | Do instead |
|---|---|---|---|
| Rotate the whole body in a turn, planted foot included | "like sliding", "not really stepping on the floor" | the boot was dragged 15 cm and turned 100 degrees | walk on a straight line, bend the line under the body |
| Lock the planted foot flat until it lifts | "the foot fixed to the floor looks bad" | no heel roll | the heel peels off as the hip passes over |
| Lift both feet by one height, taken from the lowest point of either | "his foot trembles when he comes over" | while a walk is mixed down into standing, the toe of the passing foot points 3.8 cm through the floor. It lifted the standing foot by 4.2 cm too, and that knee bent 14, 44, 3 degrees within 0.4 s | take the height from the foot that stands. A swinging foot that dips clears the floor with its own knee, starting softly over about 5 mm: 4.2 cm became 0.9 |
| Hold a foot and release it in one frame | "it shakes", "it flies, goes to different places" | the released foot caught up 8 to 12 cm in a frame | do not hold; keep the join's offset and return it over the next step |
| Give the knee a target point | "the leg bends in a strange way" | the knee broke sideways in a turn | turn the whole leg first, then bend the knee on its own hinge |
| Pull the foot 5 mm on a nearly straight leg | "the knees jump just as the foot lands" | on these legs 5 mm at the foot was 8 degrees at the knee | give the height to the body, and let the body take it slowly |
| Compute the knee's forward direction from the root | "as if it vanishes and comes back" | the direction flipped for one frame when the leg straightened | take it from where the foot points |
| Let the body take the height of the lower foot at once | "shakes on every step" | thick soles: 13 mm per step straight into the hips | feet at once, body over 0.25 s |
| Change the hips' velocity within one frame at weight change, turn end or last step | shaking, a jump of 14 mm at the hips | no smoothing anywhere on the hip path | smooth the hip path (0.07 s), ease joins (0.2 s), cap the change of velocity |
| Tie the stop to one foot | shuffling walk | strides shortened to 66 % | stop on whichever foot fits |
| Tune one character and ship | a fix for the knees shook another body | builds and soles differ | measure every character after every change |

### Process

| Do not | What happened | Do instead |
|---|---|---|
| Judge a walk by foot slide alone | slide was fine while the knee jumped 8 degrees | compare the knee with the clip's own knee, frame by frame |
| Film from a camera tied to the hips | its sway hid the shaking; once the camera was steadied the reviewer saw it at once | damped camera on a pre-recorded path |
| Trust a viewer that samples one frame a second | it called a 0.4 cm foot "sliding" and missed nothing that shook | give it slowed clips or dense frame sheets, and check each claim against frames |
| Tune inside the engine | one try took two minutes | record the raw motion once, tune outside in seconds |
| Measure only where you expect the fault | hands entered the thighs while standing; the check only ran when the hips were low | measure the whole run |
| Add a `//` comment in the middle of a line by scripted replace | the rest of the line was swallowed; it compiled, and the character walked 27 cm off its mark (three times) | put comments on their own line; re-run the trace after any scripted edit |
| Edit source files while a play run is in progress | the run recompiled or hung | wait for the run to end |
| Show a new version without the old one beside it | "the old animations were better", with two old versions to choose from | cut all versions side by side, normal and half speed |

## Faces

| Do not | Said | Why | Do instead |
|---|---|---|---|
| Pick moods at random, or one for the whole scene | "they look the same whatever happens, they react alike" | nobody answers anybody | write each face for each line; the listener answers before the next line |
| Hold an expression until the next line | "good, but artificial; it stays on one expression too long" | a real face peaks for about a second | quick start, short peak, then a trace that is never still |
| Move only the jaw | "the mouth movements are very subtle" | 6 mm of jaw and nothing else | vowel shapes, lips shut on m, b and p |
| Judge an expression on a close-up sheet | clear there, gone in the scene | the shot is three metres away | render it in the shot's own framing |
| Add a frown to a head drawn with sad brows | anger looked like sorrow | the drawn slope stays under the frown | take the slope out first |

## Modelling

| Do not | Said | Why | Do instead |
|---|---|---|---|
| Reuse another character's tables of numbers | "does not resemble at all", five rejections | the scripts were carried over, the order of work was not | start every table empty and read it off this sheet |
| Paint before the form stands | form judged through paint | colour hides shape errors | grey clay until four views and close-ups agree |
| Answer with an overlap score | "the drawing is independent of the measurements, there is a big difference" | a silhouette cannot see a face | close-up pairs of eye, nose, mouth, ear |
| Tune a first clay that scores 0.95 | several passes with no gain | the sheet was never fully read | go back and measure the sheet |
| Change many things in one pass | no way to tell what helped | | the three worst differences, nothing else |
| Patch an old head in a long conversation | it never converged | old assumptions stay in context | a fresh worker, an empty folder, a written brief |
| Build one drawn edge from two shapes | "a ring forms round the head" | neck ring and V were separate | one curve per drawn edge |
| Compute band, button strip and hem separately | "the lines do not connect with each other" | each had its own maths | one function for geometry and paint |
| Stretch cloth as one surface | "very flat, it should be more curved" | no fall-back between and under forms | cloth drops into the gaps |
| Place buttons by eye | "the buttons stick out", lowest one too low | guessed | read place and thickness off the sheet |
| Judge a jaw by its outline and its paint | "there are slight bumps and lumps on her chin" | dark paint under the jaw had hidden crowded rows of points and a fold of 53 degrees at the neck; they showed once the paint was clean | glossy grey clay under raking light, then even rows and smooth inside the drawn outline |
| Stop when the silhouette matches | elbow, crotch and trouser-back creases named one by one | the reviewer compares detail by detail | read every crease as its own line |
| Centre the profile view | "built far too upright" | the spine's curve was averaged away | take the spine from the profile |
| Leave the cuff off the wrist | "hands cut off from the arms" | a visible gap | the cuff closes over the wrist |
| Accept a sheet on its own | a new character looked like a second copy of another | same nose, lids, brows, hair colour and shirt | compare with all sheets first; offer several drawings |
| Model a head from the body sheet | face too small to measure | | a separate head sheet |
| Copy the sheet's light direction into the paint | | it fights the game's light | paint only shadows that come from form |
| Leave the drawn shadows out | flat face however right the shape | sockets, nose sides, under-lip and ear too light | paint them (31 layers against 15) |
| Paint the shadow the jaw throws on the neck | "the places on her chin that should be shadow are paint" | from the front it passes for shadow; when the head or the light turns, an orange stain stays under the chin | plain skin from the jaw's edge down, the shadow comes from the light |
| Let a rolled cuff and the arm under it follow different bones | "the arm shows through the clothes at the elbow" when seated | at a bent elbow the arm mesh pokes through the cuff | bind the arm near the cuff to the forearm only, do not draw the part under the cuff, and test it seated |
| Rebuild a chosen generated model from scratch | rejected the same evening | the generated look was the look they chose | clean reconstruction at the same positions, same look |
| Use store-bought characters as a base or example, or give them to an AI tool | | the licence of the pack used here forbade it; check each asset's own | build from the approved sheets |

## Reporting

- Do not report "done" for something nobody looked at. Say which frames you checked and what was not checked.
