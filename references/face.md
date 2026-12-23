# A face that shows something

Two blinks, brows up, brows down and a jaw were enough for a walk and a short sentence. In a two-minute conversation the verdict was "the mouth movements are very subtle" and "they look the same whatever happens".

## The keys

Added to every head by one script, by the same rule, but sized by each head's own mouth, brows and lids: `tools/face_keys.py`. The finished head is only read; the keys go into a copy.

| Part | Keys |
|---|---|
| Mouth | `smile_L`, `smile_R`, `sad`, `press`, `mouthWide`, `mouthRound`, beside the `jawOpen` it has |
| Brows | `browSad` (inner ends up), `browRaise_L`, `browRaise_R`, beside `browRaise` and `browFrown` |
| Lids | `eyeWide`, `squint`, out of the head's own blink |

- **Find the lips, do not type them.** Where two neighbouring points are taken apart by `jawOpen`, there is the mouth. Half its width is the unit for everything else.
- **Brow keys come out of the head's own `browRaise`,** which already slides along the forehead. Weighted from the inner to the outer end it gives sorrow, and by side it gives one raised brow.
- **`eyeWide` and `squint` are fractions of the blink,** with opposite sign for the first.
- Brows and a moustache that are pieces of their own get the same keys with the same names.
- Look at every expression on every head in one sheet before exporting.

## Expressions

An expression is a small table of keys (surprise = brows up 1, eyes wide 1, jaw .3).

- **It comes and goes.** Held at one strength until the next line, good expressions still got the verdict "they look artificial, it stays on one expression too long". What replaced it: quick start (0.13 s, a shock 0.06 s), a peak of about a second, then over 1.3 s down to a trace.
- **A cut finds the feeling, it does not start it.** With the expression given on the same beat as the cut, every shot opened on a blank face that then began to act, and the reviewer said so: "everybody starts the expression after entering the scene; they could have one already". On a cut, do three things in that one frame, where nobody can see them happen. Put an expression given with the cut at half to four fifths of its height and let it go on growing. For a face that was not in the picture before, bring back half of what it felt last, if that has faded. Put the head at the end of its turn, not at the start; a dangling ponytail must be reset in the same frame, or it swings from the jump. An expression that answers something in the shot still comes late, over the old one. Do not blink on that frame.
- **Not at every cut for everybody.** The first version of that rule brought the last expression back to four fifths at every cut, for all. With shots of one to three seconds the same expression then returns at every cut, and somebody who stays in view jumps back to it. Leave alone a face that is in both pictures, and one whose expression has only just begun. Measure both ends: what is on the face in the first picture of a shot, and the longest time it stays strong.
- **The trace is never still.** It wanders between a tenth and four tenths of the peak, each key at its own slow pace.
- **Not everything at once.** The eyes begin, the brows follow by 0.03 to 0.1 s, the mouth by 0.1 to 0.24 s. Left and right are a few per cent apart, and no two times are quite equal.
- The blink goes on over it.
- **A drawn face has a mood of its own.** One head was drawn with sad brows, so anger, firmness and sorrow all came out as sorrow. Take the drawn slope out first (a negative `browSad`), then add the frown.
- **Try it at the distance of the shot.** What reads on a sheet of close-ups does not read three metres away in a wide picture. There the strength that looked right close up had to go up by a third to a half.
- The head goes along: down with sorrow and tiredness, up with laughter and defiance.

## Speech without recorded voice

- One move of the mouth for each vowel of the written line: open for *a*, wide for *e* and *i*, round for *o* and *u*. About five a second, a rest at a comma and a longer one at a full stop.
- Lips shut for a moment before *m*, *b* and *p*. That, more than the size of the jaw, makes it look like words.
- The brows lift a little on the syllables that carry the sentence, the first one and about every fifth after it.
- While the mouth speaks, the expression keeps the brows and lids and about half of its mouth.

## Export

- Know which file the body in the game was made from. A head was exported from an earlier file of the same character: same names, same textures, another unwrap, and the clothes came out as patches.
- Compare vertex counts and one picture before and after, for every body.
