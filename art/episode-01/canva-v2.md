# پرامپت‌های Canva — قسمت ۱ (نسخه‌ی ۲، متناسب با داستان جدید)
> قانون‌ها همان قانون‌های `canva-complete.md` است: فقط ابزار ساخت **تصویر** (نه ارائه)؛ پرامپت را کامل بین کادر پیست کنید؛ هر ۱۰ تصویر یک پرامپت؛ بعد از هر پرامپت زیپ را بفرستید.
>
> **چه چیزی دوباره ساخته نمی‌شود (تأییدشده و ذخیره):** ویکوی بزرگسال (قطعه‌ها، زاویه‌ها، راه رفتن، حالت‌ها، ژست‌ها)، نانوا، سلمانی، بچه‌های شهر، مترسک، ۳۰ پس‌زمینه‌ی قبلی و ۱۰ شیت وسایل قبلی. این‌جا فقط چیزهای **تازه‌ی** داستان جدید ساخته می‌شود: ویکوی کودک و نوجوان و ژست‌های تازه، زاگوی کامل، پدربزرگ، دزدان دریایی، حیوان‌ها، پس‌زمینه‌های وسترن/صحرا/دریا/شب/جنگل/برف، وسایل، جلوه‌ها و کارت‌های الگو.
>
> **ترتیب:** ۱) ویکو ← ۲) زاگو ← ۳) بقیه‌ی کاراکترها ← ۴ و ۵) پس‌زمینه‌ها ← ۶) وسایل ← ۷) جلوه‌ها ← ۸) کارت‌ها.
## نقشه‌ی نام فایل‌ها (برای جلسه‌ی تولید)

شماره‌ی تصویر داخل هر پرامپت ← نام فایلی که جلسه‌ی تولید باید به آن بدهد (`art/episode-01/v2/`).

- **پ۴ (پس‌زمینه‌ی وسترن و صحرا):** ۱ `bg-town-street` ۲ `bg-town-street-top` ۳ `bg-saloon-wide` ۴ `bg-saloon-table` ۵ `bg-town-gate-line` ۶ `bg-clock-face` ۷ `bg-desert-noon` ۸ `bg-canyon-alley` ۹ `bg-cliff-sea` ۱۰ `bg-mirage`
- **پ۵ (دریا، شب، جنگل):** ۱ `bg-legend-night` ۲ `bg-ship-deck` ۳ `bg-mast-top` ۴ `bg-storm-sea` ۵ `bg-calm-sea` ۶ `bg-night-island` ۷ `bg-jungle-deep` ۸ `bg-jungle-canopy` ۹ `bg-crossroads-20` ۱۰ `bg-snow-road`
- **پ۶ (وسایل):** ۱ `prop-revolver` ۲ `prop-pocket-watch` ۳ `prop-pencil-eraser` ۴ `prop-trunk` ۵ `prop-map-piece-states` ۶ `prop-ink-running` ۷ `prop-saloon-set` ۸ `prop-ship-set` ۹ `prop-jungle-set` ۱۰ `prop-desert-set`
- **پ۷ (جلوه‌ها):** `fx-dust`, `fx-sparks`, `fx-smoke-flash`, `fx-explosion`, `fx-fire`, `fx-water`, `fx-marks`, `fx-clouds`, `fx-wind`, `fx-weather`
- **پ۸ (کارت‌ها):** `card-burst-rg`, `card-zigzag-yb`, `card-stripes-ob`, `card-swirl-bo`, `card-swirl-rainbow`, `card-burst-br`, `card-checker`, `card-circles`, `card-diamonds`, `card-title-blank`
- **کاراکترها:** پ۱ `viko2-*`، پ۲ `zago-*`، پ۳ `grandpa-*`, `captain-*`, `pirates`, `vultures`, `horse-*`, `shark`, `monkeys`, `cactus` (به ترتیب شماره)

---

## پرامپت ۱ — ویکو: سن‌ها و ژست‌های قسمت ۱
> (مرجع: viko-sheets و approved-style را آپلود کنید.)
```
=== MASTER STYLE + CHARACTER BIBLE (paste at the top of EVERY Canva prompt, in EVERY episode) ===

REFERENCE IMAGES: the attached images show the exact look wanted. Redraw everything in that same look: same line, same flat colors, same proportions, same character designs. Copy the attached drawings' style, not realistic rendering.

STYLE: a flat 2D TV cartoon drawing, like a classic hand-drawn television cartoon for kids. Every shape is a thin, slightly wobbly dark-brown ink outline filled with ONE solid flat color. Colors are bright and saturated. Everything looks like a flat vector drawing seen straight on: every surface is one even color, every edge is an ink line, the whole picture is flat like a printed page. Backgrounds are flat color areas with a few simple flat patterns (stripes, waves, dots, small ground patches). Mood: playful, bright, warm. The picture contains only drawn shapes, with no lettering of any kind.

CHARACTER DRAWING: every head is a completely blank, smooth white oval (a plain white egg shape with nothing drawn on it). Bodies are simple ellipses, cones or beans; arms and legs are thin dark-brown lines; hands are tiny white circles; shoes are tiny flat ovals. A character is recognized only by its hat, color, shape and prop. Feelings are shown only with body posture and small ink marks around the head (sweat drops, tear drops, sparks, "!" "?", motion lines, tremble lines).

CHARACTERS (fixed designs):
- VIKO (hero): wide-brim BLUE hat with a YELLOW band; tall mustard-yellow oval body; orange-brown shoes; holds a simple brown WOODEN SWORD. Tall and thin.
- BAKER (woman): round brick-red body, white apron with a bow behind, holds bread. Bare blank head.
- BARBER (man): tall slim green body with darker green vertical stripes, holds big silver scissors. Bare blank head.
- TOWN KIDS: small bean-shaped bodies in different flat colors (purple, blue, pink, teal, orange, yellow), bare blank heads.
- ZAGO (rival, later): short and wide, magenta CONE body, tall black pointed hat, black boots.
- SCARECROW: straw-colored body on a pole, brown pointed hat, red patched shirt, blank white head.
- GRANDFATHER (old man): tall thin pale-green bean body with a long beige cardigan shape, a plain brown cane, small round white-line beard shape drawn on the body only (head stays blank white oval), grey hat flat round. Slow and shaky.
- PIRATE CAPTAIN: wide dark-red body, three-cornered black hat, a silver hook for one hand, a wooden peg leg. Blank white head.
- PIRATES: bean bodies in striped red-white, striped blue-white and plain black, with bandana-shaped caps. Blank white heads.
- ANIMALS (horse, vultures, shark, monkeys) also have plain smooth heads with nothing drawn on them (no eyes, no mouth); they are recognized by silhouette and colors only.

=== THIS PROMPT ===
Generate EXACTLY these 10 separate PURE ARTWORK IMAGES, in this order, 16:9. This is NOT a presentation: no slide layout, no title, no heading, no subtitle, no caption, no label, no page number, no logo, no words, no letters, no numbers anywhere. Each image is only the drawing itself, filling the whole frame, characters drawn on a plain white page like a cartoon studio model sheet. Do not invent other pictures.

IMAGES:
1. CHILD VIKO (about 7 years old), all separate body pieces FRONT view on a plain white page: same blue wide-brim hat with yellow band (a little too big for him), blank white oval head, short mustard oval body, upper arms, forearms with small white hands, thighs, shins with small orange-brown shoes, a small brown stick. Everything smaller and rounder than adult Viko.
2. CHILD VIKO, 6 full-body poses in a row: walking, tiptoeing forward, sitting and watching something, running, crying with blue tear drops, laughing with sparks.
3. TEEN VIKO (about 14 years old), 4 full-body views in a row: front, three-quarter, side, back, a little shorter than adult Viko, same blue hat with yellow band, mustard body, orange-brown shoes, small wooden sword.
4. VIKO duel poses, 8 full-body poses on a plain white page: standing ready facing right holding the wooden sword, knees shaking with sweat drops, sword raised high, jerking back from a hit, leaping forward, dodging sideways, ducking, falling backward.
5. VIKO under pressure, 6 full-body poses: lying flat pretending to be asleep, crawling on the ground, crouching under a table, hands up in surrender, hiding behind his own hat, peeking out from behind something.
6. VIKO reading a small paper piece, 6 poses: holding a small folded paper in both hands (front), opening it (side), looking at it surprised with a big '!' (three-quarter), holding it high excitedly, hiding it behind his back, tucking it into the band of his blue hat.
7. VIKO on a ship, 6 full-body poses: tied up with a rope around his body, walking a plank with arms out, climbing a mast, hanging from a rope, clinging to a floating plank, sitting on the plank rowing with his hands.
8. VIKO in a jungle, 6 full-body poses: swinging on a vine, grabbing a vine and jumping, hitting a tree trunk face first (flat against it), tumbling through the air, being pulled in several directions, running through tall grass.
9. VIKO talking to the viewer, 8 upper-body poses facing front on a plain white page: waving hello, pointing at himself proudly, arms wide open, hand on chest, whispering with a hand beside the head, shouting with both hands around the head, shrugging, nodding.
10. VIKO in the cold, 6 full-body poses: shivering with tremble lines and a small snowflake on the hat, sitting by a fire shivering, wrapped hugging himself, sneezing (small spray marks), walking forward in snow, wiping his nose. Also one extra drawing: the blue hat alone with one round hole through the crown.

FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon matching the attached references, one flat color per shape, blank white oval heads, nothing written anywhere.
```

---

## پرامپت ۲ — زاگو: کتابخانه‌ی کامل
> (مرجع: viko-sheets، zago.png و approved-style را آپلود کنید.)
```
=== MASTER STYLE + CHARACTER BIBLE (paste at the top of EVERY Canva prompt, in EVERY episode) ===

REFERENCE IMAGES: the attached images show the exact look wanted. Redraw everything in that same look: same line, same flat colors, same proportions, same character designs. Copy the attached drawings' style, not realistic rendering.

STYLE: a flat 2D TV cartoon drawing, like a classic hand-drawn television cartoon for kids. Every shape is a thin, slightly wobbly dark-brown ink outline filled with ONE solid flat color. Colors are bright and saturated. Everything looks like a flat vector drawing seen straight on: every surface is one even color, every edge is an ink line, the whole picture is flat like a printed page. Backgrounds are flat color areas with a few simple flat patterns (stripes, waves, dots, small ground patches). Mood: playful, bright, warm. The picture contains only drawn shapes, with no lettering of any kind.

CHARACTER DRAWING: every head is a completely blank, smooth white oval (a plain white egg shape with nothing drawn on it). Bodies are simple ellipses, cones or beans; arms and legs are thin dark-brown lines; hands are tiny white circles; shoes are tiny flat ovals. A character is recognized only by its hat, color, shape and prop. Feelings are shown only with body posture and small ink marks around the head (sweat drops, tear drops, sparks, "!" "?", motion lines, tremble lines).

CHARACTERS (fixed designs):
- VIKO (hero): wide-brim BLUE hat with a YELLOW band; tall mustard-yellow oval body; orange-brown shoes; holds a simple brown WOODEN SWORD. Tall and thin.
- BAKER (woman): round brick-red body, white apron with a bow behind, holds bread. Bare blank head.
- BARBER (man): tall slim green body with darker green vertical stripes, holds big silver scissors. Bare blank head.
- TOWN KIDS: small bean-shaped bodies in different flat colors (purple, blue, pink, teal, orange, yellow), bare blank heads.
- ZAGO (rival, later): short and wide, magenta CONE body, tall black pointed hat, black boots.
- SCARECROW: straw-colored body on a pole, brown pointed hat, red patched shirt, blank white head.
- GRANDFATHER (old man): tall thin pale-green bean body with a long beige cardigan shape, a plain brown cane, small round white-line beard shape drawn on the body only (head stays blank white oval), grey hat flat round. Slow and shaky.
- PIRATE CAPTAIN: wide dark-red body, three-cornered black hat, a silver hook for one hand, a wooden peg leg. Blank white head.
- PIRATES: bean bodies in striped red-white, striped blue-white and plain black, with bandana-shaped caps. Blank white heads.
- ANIMALS (horse, vultures, shark, monkeys) also have plain smooth heads with nothing drawn on them (no eyes, no mouth); they are recognized by silhouette and colors only.

=== THIS PROMPT ===
Generate EXACTLY these 10 separate PURE ARTWORK IMAGES, in this order, 16:9. This is NOT a presentation: no slide layout, no title, no heading, no subtitle, no caption, no label, no page number, no logo, no words, no letters, no numbers anywhere. Each image is only the drawing itself, filling the whole frame, characters drawn on a plain white page like a cartoon studio model sheet. Do not invent other pictures.

IMAGES:
1. ZAGO, all separate body pieces FRONT view on a plain white page: tall black pointed hat, blank white oval head, short wide magenta CONE body, left and right arms in two pieces each with tiny white hands, legs in two pieces each with black boots, a small black revolver. Zago is short and wide, shorter than Viko.
2. ZAGO, all separate body pieces SIDE view (facing right): hat, head, cone body, arm pieces and hands, leg pieces and black boots, revolver.
3. ZAGO, separate pieces from BEHIND and THREE-QUARTER view in two rows: hat, head, cone body, arms, legs and boots for each view.
4. ZAGO's head from 8 angles in a grid (front, three-quarter left, left, back, three-quarter right, right, up, down), repeated in THREE versions in three rows: with the tall black pointed hat, with NO hat (bare blank white oval head), and wearing a big flat green leaf as a hat.
5. ZAGO hands and boots sheet: tiny white hands in 8 poses (open, fist, holding a revolver, pointing, grabbing, snatching, crumpling a paper, flat), black boots in 6 views, and the black revolver in 4 views.
6. ZAGO complete character turnaround, 6 full-body views in a row: front, three-quarter front, side, three-quarter back, back, and a sneaking pose.
7. ZAGO walk cycle: 8 side-view frames in a row, then a second row of 6 running frames, then a third row of 6 heavy stomping steps.
8. ZAGO feelings through posture, 8 full-body poses, each with small ink marks beside the head: furious (sparks and stomping), laughing silently (shaking shoulders), sneaking, shocked (!), cold and wet (water drops and tremble lines, no hat), defeated (slumped), triumphant (arm raised), snatching.
9. ZAGO duel poses, 8 full-body poses: standing ready with a hand over the holstered revolver, drawing the revolver, firing with a recoil, kicked backward, leaping, dodging, ducking, falling forward.
10. ZAGO action poses, 6 full-body poses: riding a horse (side view, simple), swinging on a vine, hanging with a vine wrapped around his neck, holding a small paper up triumphantly, crumpling and throwing the paper, standing on a floating barrel.

FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon matching the attached references, one flat color per shape, blank white oval heads, nothing written anywhere.
```

---

## پرامپت ۳ — پدربزرگ، دزدان دریایی، حیوان‌ها
> (مرجع: approved-style و characters-others را آپلود کنید.)
```
=== MASTER STYLE + CHARACTER BIBLE (paste at the top of EVERY Canva prompt, in EVERY episode) ===

REFERENCE IMAGES: the attached images show the exact look wanted. Redraw everything in that same look: same line, same flat colors, same proportions, same character designs. Copy the attached drawings' style, not realistic rendering.

STYLE: a flat 2D TV cartoon drawing, like a classic hand-drawn television cartoon for kids. Every shape is a thin, slightly wobbly dark-brown ink outline filled with ONE solid flat color. Colors are bright and saturated. Everything looks like a flat vector drawing seen straight on: every surface is one even color, every edge is an ink line, the whole picture is flat like a printed page. Backgrounds are flat color areas with a few simple flat patterns (stripes, waves, dots, small ground patches). Mood: playful, bright, warm. The picture contains only drawn shapes, with no lettering of any kind.

CHARACTER DRAWING: every head is a completely blank, smooth white oval (a plain white egg shape with nothing drawn on it). Bodies are simple ellipses, cones or beans; arms and legs are thin dark-brown lines; hands are tiny white circles; shoes are tiny flat ovals. A character is recognized only by its hat, color, shape and prop. Feelings are shown only with body posture and small ink marks around the head (sweat drops, tear drops, sparks, "!" "?", motion lines, tremble lines).

CHARACTERS (fixed designs):
- VIKO (hero): wide-brim BLUE hat with a YELLOW band; tall mustard-yellow oval body; orange-brown shoes; holds a simple brown WOODEN SWORD. Tall and thin.
- BAKER (woman): round brick-red body, white apron with a bow behind, holds bread. Bare blank head.
- BARBER (man): tall slim green body with darker green vertical stripes, holds big silver scissors. Bare blank head.
- TOWN KIDS: small bean-shaped bodies in different flat colors (purple, blue, pink, teal, orange, yellow), bare blank heads.
- ZAGO (rival, later): short and wide, magenta CONE body, tall black pointed hat, black boots.
- SCARECROW: straw-colored body on a pole, brown pointed hat, red patched shirt, blank white head.
- GRANDFATHER (old man): tall thin pale-green bean body with a long beige cardigan shape, a plain brown cane, small round white-line beard shape drawn on the body only (head stays blank white oval), grey hat flat round. Slow and shaky.
- PIRATE CAPTAIN: wide dark-red body, three-cornered black hat, a silver hook for one hand, a wooden peg leg. Blank white head.
- PIRATES: bean bodies in striped red-white, striped blue-white and plain black, with bandana-shaped caps. Blank white heads.
- ANIMALS (horse, vultures, shark, monkeys) also have plain smooth heads with nothing drawn on them (no eyes, no mouth); they are recognized by silhouette and colors only.

=== THIS PROMPT ===
Generate EXACTLY these 10 separate PURE ARTWORK IMAGES, in this order, 16:9. This is NOT a presentation: no slide layout, no title, no heading, no subtitle, no caption, no label, no page number, no logo, no words, no letters, no numbers anywhere. Each image is only the drawing itself, filling the whole frame, characters drawn on a plain white page like a cartoon studio model sheet. Do not invent other pictures.

IMAGES:
1. GRANDFATHER, all separate body pieces FRONT view on a plain white page: flat round grey hat, blank white oval head, tall thin pale-green bean body with a long beige cardigan shape, arms with small white hands, legs with brown slippers, a plain brown cane.
2. GRANDFATHER, 8 full-body poses: sitting in a chair by a window (side view), standing and gazing into the distance, walking slowly with the cane, waving a trembling hand, pointing at something far away, lying in bed, coughing (small marks), sleeping with a curved 'z' mark replaced by simple small curved lines.
3. PIRATE CAPTAIN, separate pieces FRONT view plus 4 full-body poses: wide dark-red body, three-cornered black hat, silver hook hand, wooden peg leg, blank white head; poses: standing with hands on hips, pointing with the hook, laughing (shaking), striding.
4. THREE PIRATES, each in 4 full-body poses (12 small drawings, 3 rows): striped red-white bean pirate, striped blue-white bean pirate, plain black bean pirate with a bandana cap; poses: standing, running, grabbing, falling.
5. VULTURES (large flat dark-brown birds with bald plain heads, long wings, no eyes), 8 drawings: gliding, circling, landing, standing, hopping, flapping, perched on a branch, flying away.
6. ZAGO'S HORSE (simple flat brown horse with a plain smooth head, no eyes, black mane), model sheet: side view, three-quarter front view, back view, rearing up, stopping suddenly (front legs stiff), and a saddle drawn separately.
7. THE HORSE gallop cycle: 8 side-view frames in a row, then a second row of 6 walking frames.
8. SHARK (flat blue-grey, plain head with nothing drawn on it), 8 drawings: only the triangular fin above wavy water, swimming side view, leaping out of the water with an open mouth shape (a simple dark curve), diving, turning, front view, chomping a black hat, belly up.
9. MONKEYS (flat orange-brown small monkeys with plain smooth heads, long curled tails, no eyes), 8 drawings: swinging, hanging by the tail, running on all fours, jumping, grabbing, throwing a banana, sitting scratching, a group of three together.
10. A talking CACTUS character (flat green saguaro with two arms and many spikes drawn as short lines, plain surface, no face), 6 drawings: standing still, arms raised, shooting a burst of spikes outward (motion lines), shaking, bent over, and a normal still cactus for the background.

FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon matching the attached references, one flat color per shape, blank white oval heads, nothing written anywhere.
```

---

## پرامپت ۴ — پس‌زمینه‌ها: شهر وسترن و صحرا
> (فقط ابزار ساخت تصویر. مرجع آدم‌دار آپلود نکنید؛ فقط bg-square-wide.png و bg-white-line.png از art/episode-01/backgrounds.)
```
Generate EXACTLY these 10 separate images, in this order, 16:9. Each image is pure artwork filling the whole frame, no slide layout, no title, no heading, no caption, no label, no words, no letters, no numbers. Do not invent other scenes. Do not make general landscapes.

STYLE: a flat 2D TV cartoon drawing of an EMPTY PLACE, matching the attached reference pictures. Every shape is a thin, slightly wobbly dark-brown ink outline filled with ONE solid flat color. Every surface is one even color: the sky is a single flat color, water is flat wave stripes of two flat blues, clouds are plain flat white shapes, sand and grass are a flat color with a few small flat tufts or ripples. Colors are bright and saturated. The whole picture is flat like a printed page, drawn like a simple children's TV cartoon. Buildings are simple boxes with flat roofs and plain flat windows. Signs are blank colored shapes with a simple symbol and nothing written.

THE SCENE IS DESERTED: a quiet moment with the place completely to itself. Only buildings, plants, furniture, signs and objects are drawn, and the open ground is wide and clear. Compose it in clear horizontal layers (sky, far shapes, middle shapes, ground strip) with the middle of the frame open and uncluttered.

IMAGES:
1. A western town main street in daylight, wide shot from the front: a two-storey wooden saloon with swinging doors, a bank with flat columns, a small church with a bell, wooden hitching posts, a water barrel, a flat dusty sand street, a pale orange-cream sky, a distant clock tower with a stopped clock. Wide clear ground in the middle.
2. The same western town street seen from high above at an angle, rooftops and the sandy street, hitching posts, barrels. Clear middle.
3. The interior of the saloon, wide shot from the front: a wooden bar counter along one wall, shelves of bottles, round tables with chairs, a hanging lamp with a flat yellow glow, a wood-plank floor, swinging doors on one side. Open floor in the middle.
4. A close view of one saloon table with four chairs, a mug and a bottle on it, plain wood floor and plain wall behind, hanging lamp at the top.
5. The edge of the town: a wooden arch gate over a sand road, a very thick perfectly STRAIGHT white band painted across the whole road from left to right in front of the gate, behind the gate a wide empty orange desert, pale sunrise sky.
6. A close-up of a clock tower face with a stopped clock: a round clock face with small dots instead of numbers and two simple hands, a wooden tower wall around it, pale sky.
7. A desert at noon, wide shot: orange sand dunes in layers, a big flat red sun high in a pale yellow sky, one tall saguaro-style cactus in the distance, small flat ripples on the sand, a clear flat horizon.
8. A rocky canyon alley at noon: two tall flat red-rock walls leaving a straight corridor of sand between them in the middle, a narrow strip of bright pale sky above, a few small flat rocks, a long clear ground.
9. A cliff edge: a flat sandy ground in the foreground ending at a cliff edge, below it a wide flat blue sea with wave stripes, a small distant ship with a white flat sail on the horizon, pale sky with two flat clouds.
10. A mirage: a shimmering golden flat town with a wavy outline floating on the horizon of a vast empty orange desert, flat pale sky, a few sand ripples in the foreground, wide shot.

FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon, one flat color per surface, empty places, nothing written anywhere.
```

---

## پرامپت ۵ — پس‌زمینه‌ها: دریا، شب، جنگل، چهارراه، برف
> (فقط ابزار ساخت تصویر. مرجع آدم‌دار آپلود نکنید؛ از art/episode-01/backgrounds مثل sunset-sea.png، crossroads-signposts.png و hill-night.png آپلود کنید.)
```
Generate EXACTLY these 10 separate images, in this order, 16:9. Each image is pure artwork filling the whole frame, no slide layout, no title, no heading, no caption, no label, no words, no letters, no numbers. Do not invent other scenes. Do not make general landscapes.

STYLE: a flat 2D TV cartoon drawing of an EMPTY PLACE, matching the attached reference pictures. Every shape is a thin, slightly wobbly dark-brown ink outline filled with ONE solid flat color. Every surface is one even color: the sky is a single flat color, water is flat wave stripes of two flat blues, clouds are plain flat white shapes, sand and grass are a flat color with a few small flat tufts or ripples. Colors are bright and saturated. The whole picture is flat like a printed page, drawn like a simple children's TV cartoon. Buildings are simple boxes with flat roofs and plain flat windows. Signs are blank colored shapes with a simple symbol and nothing written.

THE SCENE IS DESERTED: a quiet moment with the place completely to itself. Only buildings, plants, furniture, signs and objects are drawn, and the open ground is wide and clear. Compose it in clear horizontal layers (sky, far shapes, middle shapes, ground strip) with the middle of the frame open and uncluttered.

IMAGES:
1. The legend night: an empty desert at night, a big pale round moon in a deep dark-blue flat sky with small flat stars, dark purple dunes in layers, wide shot.
2. The deck of a wooden pirate ship, wide shot from the front: wooden plank floor, a tall mast with flat cream sails, rope coils, barrels, a wooden railing, flat blue sea and sky behind. Open deck in the middle.
3. The top of a ship's mast, looking up: a flat cream sail, a plain black flag with no symbol, ropes, a small crow's nest, a flat blue sky with a few flat clouds.
4. A stormy sea: a dark grey-blue flat sky with big flat black clouds, large flat wave stripes in dark blues and white foam shapes, one flat yellow zigzag lightning bolt, empty horizon.
5. A calm sea in daytime, wide shot: wave stripes of two flat blues, a flat yellow sun, a flat pale sky with two flat white clouds, empty horizon.
6. A tiny night island: a small flat sand island with a ring of stones and a campfire with flat orange flames in the center, a pure flat black sky with a big pale moon, dark sea stripes around the island.
7. A deep jungle, wide shot: dense flat green trees with huge flat leaves, long hanging vines, orange and pink flat flowers, flat yellow patches of light on the ground, a clear dirt path in the middle.
8. A jungle canopy: a thick horizontal brown branch across the middle, many hanging vines, bright flat green leaves, patches of flat blue sky, wide shot.
9. A clearing at the edge of a jungle with a crossroads of sand paths and twenty wooden signposts around it, every signpost board showing a different simple flat symbol (a snowflake, a cave, a castle, a pyramid, a moon, a circus tent, a fish, a volcano, a car, a train and more); the signpost in the center shows a snowflake. Front-wide view.
10. A snowy road at dusk: white flat snowy hills in layers, a pale pink-and-blue flat sky, a straight pale-grey road leading to the horizon, a few flat bare trees, small flat snowflakes in the air.

FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon, one flat color per surface, empty places, nothing written anywhere.
```

---

## پرامپت ۶ — وسایل قسمت ۱
```
Generate EXACTLY these 10 separate PURE ARTWORK IMAGES, in this order, 16:9. No slide layout, no title, no heading, no caption, no label, no words, no letters, no numbers. Each image shows only the listed objects drawn on a plain white page, spaced apart, each object separate, like a prop model sheet. No characters in these pictures.

STYLE: flat 2D TV cartoon drawing, thin slightly wobbly dark-brown ink outline, every shape filled with ONE solid flat bright color, matching the attached references.

IMAGES:
1. A black revolver in 4 views (side, angled, from the back, pointing at the viewer) and a brown leather belt with a holster.
2. A round pocket watch with a gold case in 4 views: closed, open showing a plain white face with small dots instead of numbers, swinging on its chain, and the chain alone.
3. A big yellow pencil with a sharp tip (side view and angled view), a big pink eraser block (side and angled), a short worn pencil stub; each also drawn a second time at a tilt.
4. A small wooden trunk: closed, open showing a blue wide-brim hat with a yellow band, a brown wooden sword and a folded paper piece inside.
5. A torn paper map PIECE in 5 versions: folded small; opened showing twenty small circles joined by a dotted line with the first circle drawn only halfway; fully finished with a tiny drawing of a person in a blue hat on the first circle; completely blank white; crumpled into a ball.
6. A torn paper piece with its ink running away: 8 small frames of a paper piece where the drawing breaks into tiny black dots that scurry off like little ants until the paper turns blank white.
7. Saloon things: a round wooden table, a chair in three views, a mug, a bottle, a pair of swinging doors in two pieces, a wanted-poster-style blank paper (no drawing).
8. Ship things: a floating wooden plank, a small wooden raft, a broken mast piece with a torn sail, an oar, a coil of rope, a wooden barrel, a wooden plank walk (a plank sticking out).
9. Jungle things: three long vines with leaves, a bunch of bananas, a coconut, five big flat leaves of different shapes, a small log, a wooden signpost board (blank) in two angles.
10. Desert things: a horse skull, a rolling tumbleweed in 4 poses, a cactus spike burst, two halves of a broken wooden sword, a small water bucket, a wooden stool.
FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon, one flat color per shape, nothing written anywhere.
```

---

## پرامپت ۷ — جلوه‌ها: گردوغبار، شلیک، انفجار، حرکت
> (همه روی زمینه‌ی سفید، بدون کاراکتر.)
```
Generate EXACTLY these 10 separate PURE ARTWORK IMAGES, in this order, 16:9. No slide layout, no title, no heading, no caption, no label, no words, no letters, no numbers. Each image shows only the listed objects drawn on a plain white page, spaced apart, each object separate, like a prop model sheet. No characters in these pictures.

STYLE: flat 2D TV cartoon drawing, thin slightly wobbly dark-brown ink outline, every shape filled with ONE solid flat bright color, matching the attached references.

IMAGES:
1. Dust-cloud fight clouds: 8 different flat outlined cloud blobs made of overlapping round puffs in cream and light brown, each with small flat debris around it.
2. Impact stars and sparks: 8 different bursts (spiky stars, small sparks, a round POW-shape with no letters) in yellow, orange and white with brown outlines.
3. Gun smoke and muzzle flash: 8 drawings (a pointed yellow-orange flash, round grey smoke puffs, a trail of three puffs).
4. Explosions: 4 big flat bursts in red, orange and yellow with spiky edges, and 4 smaller ones.
5. Fire: 6 flat flame shapes in orange, yellow and red, plus 4 small flame frames for a campfire.
6. Water splashes and foam: 6 flat splash shapes in two blues and white, 4 foam curl strips.
7. Feeling marks, drawn alone: sweat drops (3), tears (3), tremble lines (4 sets), a big '!' and a big '?' in several sizes, small hearts-free sparkle stars (4), motion speed lines (6 sets).
8. Clouds: 10 different flat white clouds with brown outlines, plus 4 small flat grey storm clouds.
9. Wind and dust: a rolling dust trail (6 puff frames), curling wind swirls (6), blowing sand lines (4).
10. Weather: flat zigzag lightning bolts (5), strokes of rain (3 sets), falling snowflakes (6 flat shapes), small flat stars (6).
FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon, one flat color per shape, nothing written anywhere.
```

---

## پرامپت ۸ — کارت‌های الگوی تمام‌صفحه
> (کارت‌های انتقال بین نماها. فقط الگو، بدون متن.)
```
Generate EXACTLY these 10 separate images, in this order, 16:9. Each image is a pure flat pattern card filling the whole frame: no slide layout, no title, no heading, no caption, no label, no words, no letters, no numbers, no characters. Style: bold flat 2D graphic shapes with thin dark-brown ink outlines, saturated flat colors, like a classic TV cartoon transition card.

IMAGES:
1. A radial burst of alternating red and green wedges spreading from the center.
2. A big zigzag pattern in yellow and blue stripes across the whole frame.
3. Bold diagonal stripes in orange and black.
4. A hypnotic swirl spiral in black and orange.
5. A swirl spiral in rainbow colors (red, yellow, green, blue, purple).
6. A radial burst of alternating black and red wedges.
7. A big checkerboard in purple and yellow.
8. Concentric circles in pink, teal and cream.
9. A field of large diamonds in green and orange.
10. A warm cream paper background with a simple hand-drawn double border line in brown ink and nothing else (an empty title card).
FINAL REMINDER: ten images exactly as listed, flat 2D ink-outline cartoon, one flat color per shape, nothing written anywhere.
```
