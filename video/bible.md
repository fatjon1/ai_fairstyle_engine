# Lilo's Wonder Tales — Master Character & Scene Bible

> **Canonical reference for all video prompts.**
> Copy identity blocks, scale relations, scale anchors, and the `STYLE` line **word for word** into every prompt. Never rephrase character descriptions or swap character names for synonyms (such as "the toddler", "the boy", "the child", "the creature").

---

## 1. Fixed Global Video Spec & Style Line

- **Aspect ratio:** `16:9`
- **Frame rate:** `24 fps`
- **Clip duration:** `8 seconds`
- **Dialogue language:** English only (max 1 short sentence, 6–10 words per 8s clip)
- **Fixed `STYLE` line (copy verbatim into every shot):**
  `3D Pixar-style animated feature film, storybook fantasy lighting, rich tactile textures, soft volumetric rays, expressive childlike animation, consistent color grading, 16:9, 24 fps, no subtitles, no captions, no visible text, no logos, no watermarks.`
- **Fixed `HOLD STEADY` line:**
  `HOLD STEADY: faces, clothing, body proportions, relative heights, object sizes, background layout.`

---

## 2. Character Bible

### `C1 Lilo`
- **Short label:** `Lilo` *(never replace with "toddler", "boy", or "child")*
- **Identity block:** `Lilo is a 3-year-old boy with a round face, rosy cheeks, short tousled wavy dark-brown hair, large brown eyes, round green glasses, a rust-red short-sleeve T-shirt, medium-blue denim overalls with metal buckles, rolled cuffs, and an embroidered smiling orange-yellow sun on the front pocket, wearing tan lace-up ankle boots.`
- **Height & proportions:** `92 cm` tall; soft rounded toddler proportions (head is ~1/4 of total height).
- **Scale relations:** Reference baseline (`C1 Lilo = 92 cm`).
- **Scale anchor:** `Lilo's hip is level with the cottage garden gate latch (~48 cm); his chest reaches the wooden bridge railing (~70 cm).`
- **Reference image rule:** One full-body front-standing pose of `Lilo` on a plain neutral background (`00_Referenca_dhe_Branding/Karakteret/C1_Lilo_ref.png`). Do not use multi-view sheets.
- **Episode state rules:**
  - Default: no flower crown.
  - Only wears the golden flower crown if explicitly required by the episode script.

### `C2 Goldie` (Golden Baby Dragon)
- **Short label:** `Goldie` *(or `the tiny golden dragon` on first mention only; never "the dragon" as a second entity)*
- **Identity block:** `Goldie is a tiny golden baby dragon with a rounded plush body, soft golden-yellow scales, large expressive blue eyes, two tiny cream horns, small rounded wings, a short tail, and a friendly childlike face.`
- **Height & proportions:** `42 cm` tall when sitting/standing; compact chubby baby proportions.
- **Scale relations:** `Goldie's head reaches Lilo's knee (Goldie is less than half of Lilo's height).`
- **Scale anchor:** `Goldie is roughly the size of a small garden flower pot (~42 cm tall) and stays beside Lilo's boot or knee—never taller than Lilo's waist.`
- **Reference image rule:** One full-body single pose of `Goldie` on a plain neutral background (`00_Referenca_dhe_Branding/Karakteret/C2_Goldie_ref.png`). Do not use multi-view sheets.

### `C3 Pipi` (Little Blue Owl)
- **Short label:** `Pipi` *(never swap with "the bird" or "the owl" as a second entity)*
- **Identity block:** `Pipi is a tiny fluffy pastel-blue baby owl with a rounded plush body, soft cream-white belly feathers, large expressive golden-amber eyes, two tiny pastel-blue feather ear tufts, small rounded wings, a tiny orange beak, and tiny orange feet.`
- **Height & proportions:** `30 cm` tall; small round owlet proportions.
- **Scale relations:** `Pipi's head reaches Lilo's shin (Pipi is slightly smaller than Goldie and about one-third of Lilo's height).`
- **Scale anchor:** `Pipi fits comfortably beside Lilo's tan boot (~30 cm tall) and is slightly shorter than the Moon Lantern.`
- **Reference image rule:** One full-body single pose of `Pipi` on a plain neutral background (`00_Referenca_dhe_Branding/Karakteret/C3_Pipi_ref.png`). *(Note: crop a single front pose from `CHAR_BABY_OWL_ref_v1.jpg` before using as a Google Flow video input.)*

### `C4 Sunny` (Golden Butterfly)
- **Short label:** `Sunny`
- **Identity block:** `Sunny is a tiny magical golden butterfly with delicate translucent wings shimmering with warm golden light.`
- **Height & proportions:** `8 cm` wingspan.
- **Scale relations:** `Sunny is smaller than Lilo's hand.`
- **Scale anchor:** `Sunny's wingspan is roughly the width of one lens of Lilo's round green glasses.`
- **Usage rule:** Only include `Sunny` in shots where it has a clear guiding action; avoid placing 4 characters in one 8-second shot.

---

## 3. Recurring Scene Bible (Locations & Lighting)

### `S1 Cottage & Garden`
- **Location & layout:** Cozy stone cottage with a rounded wooden front door, warm glowing mullioned windows, a winding flat-stone garden pathway, colorful flowers along both sides, and a low wooden garden gate (`~85 cm` tall) opening into the forest.
- **Lighting variants:**
  - *Morning:* Warm golden sunbeams through tall green trees, blue sky.
  - *Twilight/Night:* Deep indigo-purple starry sky, warm amber glow from cottage windows and hanging brass garden lanterns.

### `S2 Enchanted Forest Path`
- **Location & layout:** Winding mossy woodland path framed by ancient gnarled trees, textured roots, wildflowers, and glowing forest mushrooms.
- **Lighting variants:**
  - *Day:* Volumetric golden sunlight filtering through dense emerald canopy.
  - *Night:* Soft twilight blue atmosphere with bioluminescent cyan mushrooms and warm golden firefly trails.

### `S3 Wooden Bridge & Stream`
- **Location & layout:** Old rustic wooden plank-and-rope bridge (`railing ~70 cm high`) spanning a clear forest stream with smooth pebbles and mossy banks.
- **Lighting variants:**
  - *Day:* Sparkling sunlit water and dappled green leaves.
  - *Night:* Silver moonlight reflections on water, optional warm hanging lanterns along the posts.

### `S4 Key Recurring Props (with Scale Anchors)`
- **Moon Lantern (`P1`):** Small ornate brass-and-glass fairy lantern (`~28 cm` tall, about the height of Lilo's forearm). Carried easily in one of Lilo's hands.
- **Golden Star (`P2`):** Five-pointed glowing golden star (`~18 cm` wide, fits comfortably in Goldie's two paws).
- **Whispering Compass (`P3`):** Antique round brass-and-crystal compass (`~10 cm` wide, fits inside Lilo's palm) with a glowing golden-teal needle that spins and chimes softly when pointing toward hidden magic.
- **Giant Leaf Boat (`P4`):** Enchanted curved emerald-green giant lily-leaf boat (`~180 cm` long, `~100 cm` wide) where Lilo sits safely in the center, Goldie sits on the left rim, and Pipi perches on the right rim.
- **Three Spring Gears (`P5`):** Three glowing crystal clockwork gears (`~12 cm` wide each — emerald green, sky blue, and warm amber-gold) that fit into sockets on the Crystal Spring Clock.

### `S5 Misty Forest Riverbank (EP003)`
- **Location & layout:** Quiet enchanted forest riverbank wrapped in soft low-lying white morning fog, with smooth mossy boulders, closed pale flower buds waiting to bloom, and a still teal river disappearing into luminous white mist.
- **Lighting:** Cool misty morning silver-teal light with soft golden sunbeams trying to pierce the fog.

### `S6 Mist-Veiled Island Shore (EP003)`
- **Location & layout:** Mysterious rocky island emerging through parting silver mist, lined with ancient carved mossy stone arches, faint glowing teal runes, and silent unbloomed flower buds.
- **Lighting:** Dreamy misty silver-blue daylight with mysterious teal rune reflections.

### `S7 Clockwork Garden & Crystal Spring Clock (EP003)`
- **Location & layout:** Sacred circular stone courtyard at the center of the hidden island featuring a towering `350 cm` tall ornate Crystal Spring Clock with translucent glass gears, golden hands frozen just before twelve, and three empty glowing circular gear sockets at Lilo's chest height (`~75 cm` off the ground).
- **Lighting:** Initially cool misty silver-teal; transforms into radiant warm golden spring sunlight with blooming flowers when the clock restarts.

---

## 4. Google Flow Practical Rules (Supplement to `video-prompt-rules.md`)

1. **Max 3 characters per 8s shot** whenever possible to prevent morphing or duplicated wings/limbs.
2. **Camera & walking direction:** Never use `"forward dolly"` on a front-facing First Frame (causes backwards walking). Use explicit direction: `"walks left-to-right"`, `"rear tracking behind them"`, or `"locked off"`.
3. **New location = Reference Images mode (no First Frame):** When cutting from one environment to a brand-new location (e.g., forest path → wooden bridge), start fresh from Reference Images so new structures exist cleanly at `00:00` instead of popping out of thin air.
4. **First-Frame mode:** When continuing the exact same location from the previous shot's last frame, use short labels (`Lilo`, `Goldie`, `Pipi`) and describe **only** what moves/changes + `SCALE` + `HOLD STEADY`.
