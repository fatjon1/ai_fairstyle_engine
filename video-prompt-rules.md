---
trigger: always_on
---

# Video Prompt Rules

Apply these rules to EVERY video generation prompt. They are model-independent. If a request conflicts with them or information is missing, ask before generating.

## 1. Workflow (in this order)

1. Write the **Character Bible** (section 2).
2. Write the **Scene Bible**: location, layout, key props, time of day, lighting, style, aspect ratio.
3. Write a **shot list**: one short action per shot.
4. Create and check a **first-frame image** for each shot that has characters (if image tools are available).
5. Write each prompt with the template (section 6).
6. Run the **pre-flight checklist** (section 7).
7. Generate, then run **quality control** (section 8).

Save the bibles to `video/bible.md`. All agents read it and copy from it. Never invent or rephrase character details.

## 2. Character Bible

For each character record:

- **ID and name**, unique (e.g. `C1 Arta`). No two characters share similar names, outfits or colors.
- **Identity block**: one fixed sentence covering age, build, face, hair, skin, clothing and footwear.
- **Height** in cm and body proportions.
- **Scale relations**: e.g. "C2's head reaches C1's shoulder."
- **Scale anchor**: how they compare to a fixed object, e.g. "C1's hip is level with the tabletop."
- **Reference image**: one person, one pose, full body, plain background.

## 3. No duplicated characters

- State the exact number of people in every prompt: "Exactly two people are in the shot: ..."
- Introduce each character **once** per prompt. Afterwards use the same short label ("Arta", "the tall man"). Never swap in synonyms such as "the woman", "the girl", "the figure", which can read as new people.
- Give each character one clear position: left, right, foreground, background.
- Do not use collages, character sheets or multi-view turnarounds as video inputs.
- Use one reference image per character. Never put the same character in two reference images unless the tool is designed for multiple angles.
- Avoid mirrors, reflective glass, screens, posters and photos showing people, unless the story needs them.
- Avoid crowds. If extras are required, describe them as visibly different from the main characters.
- One main action per character per shot. Avoid "then appears", "another", "again".
- Entrances and exits: say who moves, from which side, and where they stop. Never have a character enter if they are already visible in the first frame.
- If the tool has a negative prompt field, add: `duplicate person, clone, twin, extra people, split screen, collage`. If not, rely on the positive count sentence.

## 4. Consistent size and proportions

- Repeat the height relation and scale anchor **word for word** in every shot where it applies.
- Build shots from approved first frames. Check relative height in the image **before** animating it.
- Keep camera height and lens consistent within a scene (default: eye level, normal lens).
- Avoid wide-angle lenses, extreme low or high angles, and characters walking toward the lens, unless requested.
- Keep characters on the same depth plane when their heights must be compared.
- Specify shot size every time: wide, medium or close-up.
- Do not change shot size and character position drastically in the same cut.
- To continue a scene, use the last good frame of the previous shot as the next first frame, if it still matches the reference images. If it has drifted, rebuild from the references.

## 5. Input modes

| Mode | What the prompt must contain |
|---|---|
| Text only | Full identity blocks, verbatim, plus setting, action, camera, style |
| First frame | Short labels and only what changes: motion, camera, environment, audio. Do not redescribe appearance |
| First + last frame | The movement that connects them. Both frames must have the same people, sizes and setting |
| Reference images | Which character or object each image shows (by description), and what happens in the new scene |

## 6. Prompt template

Write prompts in English. Keep dialogue in the language the user asks for.

```
SHOT: [scene.shot, duration, aspect ratio]
COUNT: Exactly [N] people: [labels].
CHARACTERS: [identity blocks, or short labels in frame mode]
SCALE: [height relation + scale anchor]
POSITIONS: [who is where]
SETTING: [location, lighting, key props]
SUBJECT MOTION: [one action per character]
CAMERA: [shot size, angle, ONE movement or "locked off"]
ENVIRONMENT MOTION: [wind, rain, etc. or "still"]
HOLD STEADY: faces, clothing, body proportions, object sizes, background layout.
AUDIO: [Name says: "..."; sound effects; ambience]
STYLE: [same style line in every shot]
NEGATIVE: [only if the tool supports it]
```

If the model expects natural language, turn these fields into a short paragraph without dropping any information. Keep the labels out of spoken dialogue.

## 7. Pre-flight checklist

- [ ] People count stated and matches the frames and references
- [ ] Each character introduced once, with a consistent label
- [ ] Identity blocks and scale lines copied exactly from the bible
- [ ] One action per character, one camera movement
- [ ] Style, lighting and aspect ratio match the previous shot
- [ ] Action and dialogue fit the clip duration
- [ ] Input mode is supported by the chosen tool

## 8. Quality control

Inspect frames from the start, middle and end of each clip. Reject if:

- a character appears twice, or an extra person appears
- relative height or proportions differ from the bible
- face, clothing or important props change

When rejecting, change **one thing** at a time: simplify the action, fix the first frame, reduce characters in the shot, or lock the camera. After 3 failed attempts, stop and report to the user. If you cannot inspect the video, say so and ask the user to check it. Never claim a clip passed without inspecting it.

## 9. Concrete visual language (avoiding literal artifacts)

Video models interpret poetic or geometric words literally, creating unwanted objects or shapes. Always describe physical reality directly:

- **No geometric shape words for air, mist, or magic:** Never use `"swirling"`, `"curling"`, `"spiraling"`, or `"twisting"` for fog, mist, smoke, or light—models often draw literal solid spiral shapes in mid-air. Use `"soft low-lying wispy fog"`, `"thin mist drifting slowly"`, or `"soft diffused glow"`.
- **No physical-object metaphors for light or weather:** Avoid `"curtain of mist"`, `"ribbon of light"`, or `"blanket of fog"` (models may render literal cloth or ribbons). Use `"thin mist parting slowly"`, `"soft beam of golden light"`, or `"low white fog resting near the ground"`.
- **Keep sound words in `AUDIO` only:** Never put `"whispering"`, `"echoing"`, `"singing"`, or `"ticking"` inside `SETTING` or `SUBJECT MOTION`; keep all sound cues strictly inside `AUDIO`.
- **Show visible cues, not abstract states:** Replace abstract ideas (`"frozen in time"`, `"magical energy"`, `"feeling brave"`) with visible details (`"closed flower buds and motionless clock hands"`, `"warm golden light spreading across the leaves"`, `"standing tall with chin up and a small smile"`).
- **Match the reference image's lighting:** Do not feed a dark twilight reference image and ask for harsh noon sunlight in the same shot; keep lighting aligned with the input frame or reference.
- **Explicit walking & camera direction:** On front-facing first frames, never write `"forward dolly"` (causes backwards walking). Use `"locked off"`, `"slow gentle pan"`, `"walks left-to-right"`, or `"rear tracking behind them"`.
