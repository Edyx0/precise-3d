# Modelling a character from its drawn sheet

Built in Blender by script, headless. A head and a body are separate jobs that share one scale, one axis and one neck ring.

The first head made this way was accepted. The second was made from the first one's *scripts* without its *order of work*, and was turned down five times. The order is the method.

## What you need before starting

- An approved body sheet: front, three-quarter, profile and back at one scale.
- A separate head sheet in the same four views. The head on a body sheet is too small to measure a face from.
- The sheets of every character that already exists, to compare against.

## The order

### 1. Is this character different enough?

Lay the new sheet beside all the others and compare face, hair colour, silhouette and clothes colour. One character was stopped mid-modelling because he had another's nose, lids, brows, hair colour and the same shirt. A family likeness is fine, a copy is not. An earlier approval of a single sheet does not prove it works beside the others. Offer several drawings and let the reviewer pick.

### 2. Measure the whole sheet before any modelling code

- Look at the sheet at full size, then every view enlarged 2 to 2.2 times with a 50 px grid: `sheet_tools.py crop`.
- Then the parts with a 20 px grid: eye 6 times, mouth 4.5, the face in profile 5, both ears 4 to 4.5.
- Then the hair 3 times with a 25 px grid in all four views. For dark hair lift the dark tones first (`dark`), or the lock edges cannot be seen.
- Cut the figure out and write down the left and right edge of every view every 20 rows.
- `mirror`: front view against the mirrored back view. A drawing whose own front and back disagree cannot be matched better than that in both views at once, so treat the value as the practical ceiling for the overlap score (0.981 to 0.991 on the sheets used here).
- Fit the real angle of the three-quarter view on pupils, nose tip, mouth corners and chin. It was 20.5 degrees on one sheet and 28.1 on another, never 45.
- Take the head's real size from the body sheet.
- For a body, cut close-ups of chest, hem, elbows, crotch, seat and wrists with a height scale, and read button heights and seam places off them.

Every table of numbers is typed from these pictures. Nothing is carried over from another character, nothing is estimated, and left and right are read separately where the sheet differs.

### 3. The face as one depth field, seen before Blender

- A base: front centre line, half width, depth where the face is widest, roundness, back of the skull.
- On it one small term per form, each with its own place and reach: muzzle, lips, chin, cheek, the fold from nose to mouth, the line where the front turns into the side, brow ridge, eye socket, lids lying on the eyeball, nose ridge with side planes, nose wings, the fold under the eye.
- Soften by about 1.8 px only. More blur melts the nose and the lids.
- Mesh: a grid of quads with rings of their own round eyes, mouth and ears. Nose wings get columns wrapped round them, because a height field cannot stand upright. Rows under the jaw are typed by hand.
- Draw the depth field as a grey shaded picture beside the sheet with numpy alone. It takes seconds and no Blender, and the first corrections happen there.

### 4. Hair as one volume, then pieces

- A radius per direction round one centre: skull inside, silhouette outside, the hairline as a closed line in space.
- Every lock edge is a line read off one view: points, which side stands higher, height of the crest, depth of the fold, width of the step (27 lines on a short-haired head). How dark a fold is painted is a number of its own, separate from its depth.
- Move the surface until its four silhouettes lie on the sheet's, broad corrections first (7.4 px to 1.4 px in eight rounds).
- Brows, moustache, eyeballs and locks that stand free of the head are pieces of their own.
- Long hair that should move gets a few bones (three for a ponytail). It swings with the body's *acceleration*, not its speed, and its angle is limited. Driven by speed it flew out sideways at the start of every walk.

### 5. Grey clay in four views. No colour until the form stands

- Render clay in the sheet's framing and stack it under the sheet in one picture of twice the sheet's height, each view in a column of equal width (the SIDE picture the tools read). Compare overlap per view (`overlap`) and landmarks. A first clay that scores near 0.95 means the sheet was not read: go back to step 2, do not tune.
- The overlap cannot see a face. Cut the same clay beside the sheet at 2 to 4 times for eye, nose, mouth and ear (`pair`), every pass.
- Expect about five clay passes before the first texture.
- Then render the clay once glossy and dark, with light raking from the side and from below. An outline can match the sheet while the surface between the lines is lumpy; the highlight breaks where it is. The usual places are the jaw's edge, where rows of points crowd, and the fold where head and neck meet. Slide the points along the surface until the rows are even, smooth while the drawn outline is held, give every shape key the same movement and renew the normals. On an accepted head this took the edges of chin and jaw that bend by more than 20 degrees from 46 to 0. If a hard step of shadow stays where the form turns gently, look at the stored normals before the points: on long narrow faces, weigh them by angle, not by area.

### 6. Paint by rule, and paint the drawn shadows

- Sample the sheet at about 60 named points first (forehead, under the brow inside, middle and outside, lid, bag, nose ridge and side, under the nose, fold, under the lip, chin, jaw shade, neck, ear rim and inside).
- Copy no light direction from the sheet. Paint what the drawing shades because of its **form**: socket under the brow, side and underside of the nose, crease round the wings, fold, under the lower lip, the darker side plane of the face, inside of the ear. The accepted head had 31 paint layers; the rejected one had 15 and looked flat however right its shape was.
- Stop at the edge of the jaw. The shadow under the chin, on the throat and below the ear falls from one part onto another and moves with the light, so it is left to the light. From the jaw down the skin has one plain tone, taken from the face and faded in just above the edge. Switch off any measured colour correction there too. To check, render once with flat light and no shadows: whatever is still dark is paint. On an accepted head this took the largest colour step across the jaw line from 52 to 15 (of 255).
- Hair: light on the crests, dark in the folds, brushwork dragged along the lock lines.
- After every paint pass read the same points in sheet and model (`points`) and correct the colours by the ratio.

### 7. Passes

Look at the pictures, write down the three worst differences, fix exactly those, look again. The accepted head took ten passes.

### 8. Join, then look in the engine's light

- Head, body, bones and face shapes are joined by one script. If head and body were given the same pixel scale, axis and neck ring from the start, no hand correction is needed.
- Face shapes to start with: blink left and right, brow raise, brow frown, jaw open. Lids must meet without a gap, and the mouth needs a dark inside. They carry a walk and a short sentence. A conversation needs smile, sorrow, pressed lips, wide and round mouth, sad and single brows, wide and narrowed eyes: [face.md](face.md) and `tools/face_keys.py` add them to a finished head.
- Check hands, collar and armpit under a sit clip, a walk clip and a talk clip, in the game's own light. Shadows are darker there than in the comparison renders.

## What the body adds

- An edge that is one line on the sheet comes from one curve in the model. A collar built as a neck ring plus a V underneath read as "a ring round the head".
- Collar band, button strip and hem opening are drawn by one function shared by geometry and paint. Computed separately, the lines did not join, and that reads as wrong at once.
- Cloth falls back between, beside and under the chest. Stretched as one surface it comes out flat.
- Button places and thickness are read off the sheet, not placed by eye.
- Every crease is read as a line of its own: inside the elbows, round the crotch, the back of the trousers. A matching silhouette is not the end.
- The spine's curve comes from the profile view. Centring the side view makes the figure stand bolt upright.
- The cuff closes over the wrist, or the hands look cut off from the arms.
- Model the inside of the collar too. Without it the wall shows behind the neck when the head tilts forward.
- A jacket worn over a shirt hides the shirt and arm faces under it, or they come through the cloth. Check it bent forward too: standing up, a cardigan covered the nape; when she leaned over a table, 34 faces of skin came through the wool under the collar. Remove what no pose shows and keep every other point, weight and key as it was.
- A first-person body is a job of its own: hide the new body in the player's view, take the visible arms from the same model, and light it correctly on the frame it appears.

## When it is done

- Overlap at least 0.98 in every view, or within 0.005 of the `mirror` value.
- Landmarks within 1 % of head height (read by hand on the gridded pairs; no tool for it ships here): hair top, hairline, brow top and bottom, eye line, nose tip, mouth line, chin, ear top and bottom, jaw under the ear, nape.
- Mean brightness difference at the named points in single digits (the first figure `points` prints). A rejected head stood at 23 when it was shown. Brightness lets a wrong hue pass, so read the colour distance beside it as well.
- The close-up pairs can be shown without an excuse.
- If it is not there, say so with the three worst differences. Do not send a whole-figure picture instead.

The reviewer's eye outranks all of these. On one head the contours were 1 px off on average and the verdict was still, rightly, "it does not resemble the drawing": the contours had been forced onto the model, so they proved nothing.

## Editing a generated model instead of building one

When the starting point is a generated mesh the reviewer chose (a building, a prop):

- A surface that should be flat must be flat. Measure the generated model (wall planes, openings, features), rebuild clean low-polygon geometry at the same positions and sizes, and keep the generated look through a baked or matched texture.
- Structural parts that came out crooked (columns, roof, cornices, steps, railings) may be rebuilt clean and textured to match.
- Proportions, openings, materials and colours stay. The line is "still recognisably their model".
- Do not replace it with a plainer design made from the sheet alone, and do not rebuild silently. If a source is beyond repair, say so and ask for a new one.
- Show solid-view and wireframe renders. That is how such models are inspected.

## Engine traps (Unity, humanoid rigs)

Seen on this project; each is a place to look, not a rule.

- Write down which source file the body in the game came from, in the character's folder. An export from an earlier file has the same names and another unwrap, and the clothes come out as patches.
- An asset is renamed after its file. A script that looked for a clip by the name it had given it found nothing and left the animation set half built.
- When a body's rest pose changes, the engine keeps the old skeleton. Empty the avatar description in the import settings before re-importing.
- An animator that culls when off screen applies no pose in a headless test. Set it to always animate.
- Keep hand-set normals of skin and hair on export.
- One skin cut into two meshes gets two ambient lights, because each renderer asks the light probes at its own middle. A bare forearm made of two meshes changed colour half way down, from 221 to 142 of 255, although points, normals and paint are equal along the cut. Give all meshes of a body one place to ask from (`Renderer.probeAnchor`, or the same point if your own code reads the probes).
- Read which way a knee bends from where the foot points, not from the root's direction. Bodies modelled facing the other way bent backwards.
- A body part that vanishes in a close-up has a bounding box that is too small.
- Furniture is built to the body. Measure each character's seat height; here they sat at 36.7 cm and 39 cm.
- An unexpected stain in a texture is looked for in the code first. A variable name used twice silently broke a lid's paint.
