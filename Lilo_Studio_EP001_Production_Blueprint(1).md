# Lilo Studio — EP001 Production Blueprint

> **Episode:** Lilo and the Secret of the Enchanted Forest  
> **Project ID:** `EP001`  
> **Production status:** Blueprint / ready for structured production setup  
> **Primary video format:** 16:9 cinematic 3D animation  
> **Scene plan:** 45 scenes × approximately 8 seconds = approximately 6 minutes  
> **Video generation:** Google Flow, operated manually by the user  
> **Workflow model:** Semi-automated production management

---

## 1. Purpose

This document defines the production structure for the first Lilo film and the foundations of the Lilo Studio Manager.

The Studio Manager should keep the story, character identities, environments, visual references, prompts, generated clips, revisions, and final exports organized in one place.

It should prepare production materials for Google Flow, but it must **not assume that Google Flow offers a supported public API** or promise automatic generation/upload. The user remains in control of generation and approval inside Flow.

## 2. Production principles

1. **One source of truth:** the Studio Manager is the canonical record for the episode and its assets.
2. **Preserve the script:** retain the supplied scene descriptions and Albanian dialogue verbatim. Any editorial change must be explicit and versioned.
3. **Reusable global settings:** store global visual instructions once and combine them with each scene prompt when creating a Flow Scene Pack.
4. **Character identity lock:** use approved character references and stable descriptions in every relevant scene.
5. **Continuity between clips:** record the final state of each scene and use it to guide the next scene.
6. **Version everything:** never overwrite an original generated clip or prompt.
7. **Human approval:** generated clips are not considered final until reviewed and approved by the user.
8. **Reuse for Shorts:** use approved scenes as source material, while checking composition and action suitability for vertical edits.

## 3. Language policy

- This production blueprint is written entirely in English.
- All character dialogue and narration in this document are in English.
- Use English for production notes, prompts, scene descriptions, labels, and metadata.

## 5. Episode overview

### Title

**Lilo and the Secret of the Enchanted Forest**

### Story premise

Lilo discovers an enchanted forest and meets a sad little golden dragon that has lost its magical star. Together, they travel through the forest, solve a magical stone puzzle, discover a hidden crystal chamber, and recover the star. The dragon's magic restores light to the forest. Before they part, the dragon gives Lilo a flower crown as a symbol of friendship.

### Main story arc

| Act | Scenes | Story function |
|---|---:|---|
| Act 1 | 01–09 | Lilo discovers the enchanted forest and meets the dragon. |
| Act 2 | 10–18 | Lilo promises to help; the friends begin their journey. |
| Act 3 | 19–27 | They find the hidden entrance and solve the ancient door puzzle. |
| Act 4 | 28–36 | They recover the lost star and restore the forest's magic. |
| Act 5 | 37–45 | The dragon thanks Lilo, gives her a flower crown, and they say goodbye. |

### Runtime

- Planned clip duration: approximately 8 seconds per scene.
- Planned scene count: 45.
- Estimated raw runtime: approximately 360 seconds / 6 minutes.
- Final runtime may change during editing, trimming, transitions, dialogue timing, and sound design.

## 5. Global Google Flow settings

Apply these settings to every scene unless a scene-specific instruction explicitly overrides them.

- Generate an 8-second, 16:9 cinematic 3D animated feature-film clip.
- Use the highest available quality.
- Use 24 fps if supported.
- Use the uploaded World Style Bible images as permanent visual references.
- Use the uploaded Lilo character reference as the exact identity reference whenever Lilo appears.
- Maintain the same storybook fantasy world, detailed vegetation, warm golden sunlight where appropriate, volumetric lighting, realistic shadows, expressive animation, smooth cinematic camera movement, and consistent color grading.
- Maintain character designs, proportions, clothing, colors, and facial features consistently.
- Do not generate subtitles, captions, visible text, logos, or watermarks.
- Do not introduce additional cast characters.

**Important:** The Studio Manager should store this as a reusable global prompt template. It should not duplicate the complete global prompt manually in every database record. The final Flow Scene Pack can combine the global template with the scene-specific prompt.

## 6. Character Bible

Character records should have stable IDs, approved reference images, canonical descriptions, and a history of revisions.

### 5.1 Lilo

**Character ID:** `CHAR_LILO`

**Canonical appearance**
- Toddler with a round toddler face and rosy cheeks.
- Short, tousled, wavy dark-brown hair.
- Large brown eyes.
- Round green glasses.
- Rust-red short-sleeve T-shirt.
- Medium-blue denim overalls with metal buckles and rolled cuffs.
- Tan lace-up ankle boots.
- An embroidered smiling orange-yellow sun on the front pocket.

**Identity rules**
- Lilo must remain recognizably the same toddler in every scene.
- Do not change facial structure, eye shape/color, hairstyle, glasses, clothing, or body proportions.
- Keep the clothing unchanged throughout this episode.
- The flower crown is a story-state change, not a redesign.

**Story-state continuity**
- Scenes 01–37: Lilo does not wear the flower crown.
- Scene 38: the dragon forms the flower crown above Lilo.
- Scene 39: the crown settles on Lilo.
- Scenes 39–45: the crown remains on Lilo.

### 5.2 Golden Baby Dragon

**Character ID:** `CHAR_GOLDEN_DRAGON`

**Canonical appearance**
- Tiny golden baby dragon.
- Rounded body and soft golden-yellow scales.
- Large expressive blue eyes.
- Two tiny horns.
- Small rounded wings.
- Short tail.
- Friendly face and cute, childlike proportions.

**Identity rules**
- Maintain the same face, body proportions, scale color, eye color, horns, wings, and tail in every scene.
- Preserve its friendly, childlike appearance.
- Track whether the dragon is walking, standing, jumping, flying, or holding the star in each scene.

### 5.3 Golden Butterfly

**Character ID:** `CHAR_GOLDEN_BUTTERFLY`

**Canonical role**
- A golden butterfly acts as a visual guide and recurring magical motif.
- It first attracts Lilo's attention and later helps guide the journey and return home.
- Its appearance should remain visually consistent whenever it reappears.

**Reference requirement**
- Create and approve a dedicated butterfly reference image before production scenes that feature it.

## 7. Environment Bible

Create a persistent record for each environment. Each record should include:
- Environment ID and name.
- Approved reference image(s).
- Visual description and key landmarks.
- Palette, lighting, atmosphere, and time of day.
- Spatial relationship to connected locations.
- Scenes and episodes that use the environment.
- Revision history.

| Environment ID | Environment | Relevant scenes |
|---|---|---:|
| `ENV_COTTAGE` | Lilo's cottage | 01–02, 42 |
| `ENV_COTTAGE_GARDEN` | Cottage garden and path | 02–05, 42 |
| `ENV_FOREST_GATE` | Wooden garden gate / forest entrance | 04–06 |
| `ENV_FOREST_PATH` | Enchanted forest path | 06, 10–12, 15–17, 35–36, 40–42 |
| `ENV_MAGICAL_STREAM` | Magical stream | 06–08 |
| `ENV_MUSHROOM_CLEARING` | Clearing with the giant red mushroom | 08–09 |
| `ENV_WOODEN_BRIDGE` | Wooden bridge | 13–14, 43 |
| `ENV_FLOWER_MEADOW` | Flower meadow | 15 |
| `ENV_ANCIENT_TREES` | Path between ancient trees | 16–17 |
| `ENV_WATERFALL` | Waterfall and turquoise pool | 18–21 |
| `ENV_HIDDEN_PASSAGE` | Sheltered space behind waterfall | 21–22 |
| `ENV_STONE_DOOR` | Ancient stone door and puzzle | 22–27 |
| `ENV_CRYSTAL_CHAMBER` | Hidden crystal chamber | 28–34 |
| `ENV_FOREST_RESTORED` | Enchanted forest after restoration | 35–45 |

The same location may have multiple lighting states. Store these as environment variants rather than creating unrelated locations when the physical place is unchanged.

## 8. Story objects and continuity

Track important objects as persistent assets with ownership and scene-state information.

| Object ID | Object | Story use |
|---|---|---|
| `OBJ_GOLDEN_STAR` | Golden magical star | Lost by the dragon; recovered in Act 4. |
| `OBJ_BLUE_STONE` | Blue magical stone | First stone inserted into the ancient door. |
| `OBJ_GREEN_STONE` | Green magical stone | Second stone inserted into the ancient door. |
| `OBJ_GOLD_STONE` | Golden magical stone | Final stone inserted into the ancient door. |
| `OBJ_LIGHT_CRYSTAL` | Transparent glowing crystal | Used to connect with and lower the star. |
| `OBJ_FLOWER_CROWN` | Magical flower crown | Gift from the dragon; remains on Lilo from Scene 39 to the end. |

### Object-state rules

- Record where each object is first seen, who holds it, and where it ends each scene.
- The three puzzle stones must be inserted in the specified order: blue, green, gold.
- The golden star is recovered by the dragon in Scene 33.
- The flower crown is created in Scene 38 and remains visible through Scene 45.
- Do not allow objects to appear, disappear, change color, or change ownership without a story event explaining the change.

## 9. Scene catalogue

The scene descriptions below preserve the supplied story structure. Dialogue is translated into English for this English-language production document.

### Act 1 — Discovery and first meeting

| Scene | Scene name | Action and dialogue |
|---:|---|---|
| 01 | Beautiful Morning | Establish the cottage. The door begins to open. |
| 02 | Lilo Comes Out | Lilo exits the cottage, walks onto the path, and notices a flower. |
| 03 | Golden Butterfly | A golden butterfly appears. Lilo says: “Wow! How beautiful!” |
| 04 | Follow the Butterfly | Lilo follows the butterfly to the wooden garden gate. |
| 05 | Forest Gate | Lilo opens the gate and sees the enchanted forest. |
| 06 | Entering Enchanted Forest | Lilo enters the forest path; a stream comes into view. |
| 07 | Magical Stream | Lilo kneels and touches the water. She says: “So many wonders!” |
| 08 | Strange Sound | Lilo hears crying behind a red mushroom. |
| 09 | Little Dragon | Reveal the sad golden baby dragon. Lilo says: “Why are you crying, little one?” The dragon points toward the forest. |

### Act 2 — Friendship begins

| Scene | Scene name | Action and dialogue |
|---:|---|---|
| 10 | Lost Star | The dragon projects a golden star hologram. Lilo asks: “Have you lost your star?” |
| 11 | Promise of Friendship | Lilo offers her hand; the dragon places its paw in her palm. Lilo says: “Don't worry! We'll find it together!” |
| 12 | Journey Begins | They walk together. The dragon stays on Lilo's left. |
| 13 | Wooden Bridge | They cross the bridge and pause in the middle. |
| 14 | Playful Moment | The dragon sees its funny reflection. Lilo says: “You are so funny!” |
| 15 | Flower Meadow | They leave the bridge. The golden butterfly guides them toward a path between ancient trees. |
| 16 | Path Between Trees | They move through the dense forest and hear a waterfall. |
| 17 | Hearing Waterfall | Lilo points and says: “Did you hear that? It's a waterfall!” |
| 18 | First View of Waterfall | Reveal the waterfall and turquoise pool. |

### Act 3 — The secret behind the waterfall

| Scene | Scene name | Action and dialogue |
|---:|---|---|
| 19 | Hidden Entrance | They notice an opening behind the waterfall. Lilo says: “Look! Something is hidden over there!” |
| 20 | Approaching Waterfall | They carefully walk over wet rocks. |
| 21 | Behind Water | They pass through the waterfall into a sheltered rocky space and see an ancient stone door. |
| 22 | Ancient Door | The star engraving glows. Lilo says: “This door is magical!” |
| 23 | Three Magical Stones | Show the blue, green, and gold stones. Lilo picks up the blue stone. |
| 24 | Solving Puzzle | Lilo inserts the blue stone into the left slot. |
| 25 | Second Stone | Lilo inserts the green stone into the center slot. |
| 26 | Final Stone | Lilo inserts the gold stone into the right slot. The star glows and the door begins to move. |
| 27 | Secret Door Opens | The door opens, revealing warm golden light. Lilo and the dragon enter the chamber. |

### Act 4 — The lost star

| Scene | Scene name | Action and dialogue |
|---:|---|---|
| 28 | Crystal Chamber | Reveal a chamber with blue, purple, and pink crystals and a pedestal. |
| 29 | Golden Star | The dragon recognizes the star. Lilo says: “There is your star!” |
| 30 | Too High to Reach | The dragon tries to jump but cannot reach the star. |
| 31 | Crystal of Light | Lilo picks up a transparent glowing crystal. |
| 32 | Magical Connection | A beam from the crystal connects to the star; the star descends. |
| 33 | Star Returns | The dragon receives the star. Lilo says: “We found it! We did it!” |
| 34 | Dragon's Magic | The dragon raises the star and golden energy expands. |
| 35 | Forest Awakens | The energy travels through the door, behind the waterfall, and toward the flowers. |
| 36 | World of Light | The forest transforms. The characters emerge; the dragon reaches toward Lilo. |

### Act 5 — Gift of friendship

| Scene | Scene name | Action and dialogue |
|---:|---|---|
| 37 | Thank You, My Friend | The dragon says: “Thank you, my friend!” Lilo replies: “You're welcome!” |
| 38 | Magical Gift | The dragon forms a flower crown above Lilo. |
| 39 | Flower Crown | The crown settles on Lilo. Lilo says: “What a beautiful gift!” The crown remains for the rest of the film. |
| 40 | Dance of Magic | The dragon flies around Lilo and lands on her left. |
| 41 | Sunset in Forest | It is late afternoon / sunset. Lilo turns toward home. |
| 42 | Journey Home | Lilo walks home. The dragon flies beside her left shoulder; the butterfly leads the way. |
| 43 | One Last Moment | On the wooden bridge, Lilo says: “I'll miss you, my friend!” The dragon begins to fly away. |
| 44 | Goodbye | The dragon flies away. Lilo waves and says: “Goodbye! We'll meet again!” |
| 45 | Magic Never Ends | The camera rises. The butterfly lands on Lilo's shoulder. Albanian narrator: “Because the greatest magic in the world is not a star or a hidden power... but the kind heart that inspires us to help one another.” Fade to black. No text, credits, logos, or watermarks. |

## 10. Scene data model

Every scene should be stored as a structured record. Suggested fields:

```json
{
  "scene_id": "EP001_SC001",
  "episode_id": "EP001",
  "act": 1,
  "scene_number": 1,
  "title": "Beautiful Morning",
  "duration_seconds": 8,
  "aspect_ratio": "16:9",
  "source_description": "Establish the cottage. The door begins to open.",
  "dialogue": [],
  "characters": ["CHAR_LILO"],
  "environment": "ENV_COTTAGE",
  "objects": [],
  "reference_assets": [],
  "camera_direction": "",
  "action_direction": "",
  "continuity_in": "",
  "continuity_out": "",
  "flow_prompt_version": 1,
  "status": "planned",
  "selected_generation_id": null,
  "approved_generation_id": null
}
```

The example is a schema illustration. Populate `camera_direction`, `action_direction`, and continuity fields from the production breakdown rather than inventing them silently.

## 11. Scene-to-scene continuity

For every scene, record a continuity handoff for the next scene.

### Continuity handoff fields

- Character positions and screen direction.
- Character pose, expression, and movement state.
- Character clothing and visible accessories.
- Object positions, ownership, and state.
- Environment location and orientation.
- Camera position, framing, and movement at the end.
- Lighting and time of day.
- The final visible frame or selected keyframe, if available.

### Practical workflow

1. Generate a scene in Google Flow.
2. Review the clip and select the preferred take.
3. Save its final frame or a representative continuity frame when useful.
4. Record the scene's ending state in the Studio Manager.
5. Include the continuity note and relevant frame in the next scene's Flow Scene Pack.
6. Review the next generated clip for continuity errors.

This improves continuity guidance but does not guarantee pixel-perfect continuity between independently generated clips.

## 12. Google Flow Scene Pack

The Studio Manager should generate a package for each scene containing:

1. Scene ID, title, and act.
2. Final assembled prompt: global template + scene-specific prompt.
3. Character reference images.
4. Environment reference images.
5. Relevant object reference images.
6. Previous-scene continuity frame, if available.
7. Continuity instructions.
8. Dialogue and audio notes.
9. Target format and duration.
10. A checklist for the user to complete after generation.

### Manual Flow procedure

1. Open the scene in Lilo Studio Manager.
2. Generate or copy its Flow Scene Pack.
3. Open Google Flow.
4. Upload the required reference images.
5. Paste the assembled prompt and set the available generation options.
6. Generate one or more takes.
7. Download the preferred result.
8. Import the clip into the matching scene in the Studio Manager.
9. Record the generation attempt and its prompt/reference versions.
10. Review and approve, reject, or request regeneration.

Do not build the workflow around unsupported direct Flow API calls or fragile browser automation.

## 13. Scene and generation statuses

### Scene status

Suggested lifecycle:

`planned` → `ready_for_flow` → `generated` → `in_review` → `approved`

Alternative outcomes:
- `rejected`
- `regenerate`
- `blocked`

### Generation version status

Each generation attempt should be independently recorded:

- `generated`
- `candidate`
- `selected`
- `approved`
- `rejected`
- `archived`

Never replace or delete a prior take merely because a newer take was generated.

## 14. Asset and version management

Store the following separately:

- Character reference images and revisions.
- Environment reference images and revisions.
- Object reference images and revisions.
- World Style Bible files.
- Global prompt template versions.
- Scene prompt versions.
- Generated video takes.
- Selected and approved scene clips.
- Voice recordings and generated narration.
- Music and sound effects.
- Final episode exports.
- Shorts exports and their source-scene links.

For each generation, retain:
- Generation ID.
- Scene ID.
- Date created.
- Prompt version.
- Reference asset IDs and versions.
- User notes.
- Original downloaded file.
- Review decision.
- Selected/approved state.

## 15. Suggested project folder structure

```text
LiloStudio/
├── studio-manager/
│   ├── frontend/
│   └── backend/
├── projects/
│   └── lilo-wonder-tales/
│       ├── universe/
│       │   ├── world-style-bible/
│       │   ├── characters/
│       │   │   ├── lilo/
│       │   │   ├── golden-dragon/
│       │   │   └── golden-butterfly/
│       │   ├── environments/
│       │   └── objects/
│       ├── episodes/
│       │   └── EP001/
│       │       ├── episode.json
│       │       ├── script/
│       │       ├── scenes/
│       │       │   ├── SC001/
│       │       │   │   ├── prompt/
│       │       │   │   ├── references/
│       │       │   │   ├── generations/
│       │       │   │   └── approved/
│       │       │   └── ...
│       │       ├── audio/
│       │       ├── editing/
│       │       ├── final/
│       │       └── shorts/
│       └── exports/
└── backups/
```

## 16. Recommended Studio Manager architecture

A practical first version can use:

- **Frontend:** React + TypeScript.
- **Backend:** Python + FastAPI.
- **Database:** SQLite for the first local version; keep the data model migration-friendly.
- **Media storage:** local filesystem with database records pointing to assets.
- **Video processing:** FFmpeg for assembly, trimming, audio mixing, and exports.
- **Optional 3D support:** Blender for supplementary 3D assets or controlled elements where useful.

### Main modules

| Module | Responsibility |
|---|---|
| Universe Manager | Canonical story-world information and global style rules. |
| Character Bible | Character descriptions, references, identity locks, and revisions. |
| Environment Library | Locations, reference images, lighting variants, and scene links. |
| Object Library | Important props and their story states. |
| Episode Manager | Episodes, acts, story timeline, and script versions. |
| Scene Manager | Scene details, prompts, references, continuity, and status. |
| Flow Pack Builder | Assemble prompts and references for manual Google Flow use. |
| Generation Manager | Record takes, files, prompt versions, and review outcomes. |
| Review Manager | Compare takes and approve/reject clips. |
| Post-production | Assemble approved clips, audio, transitions, and final exports. |
| Shorts Manager | Identify source moments and manage vertical edits. |

## 17. Database entities

Suggested first-pass entities:

- `projects`
- `episodes`
- `acts`
- `scenes`
- `characters`
- `character_revisions`
- `environments`
- `environment_revisions`
- `objects`
- `assets`
- `asset_revisions`
- `scene_references`
- `prompt_templates`
- `scene_prompt_versions`
- `generations`
- `generation_assets`
- `reviews`
- `continuity_notes`
- `exports`
- `shorts`

Use stable IDs rather than relying on display names as identifiers.

## 18. Long-form and Shorts strategy

The episode is the primary story asset. Shorts should be derived from the episode while preserving character and story continuity.

### Long-form

- Assemble the approved scenes in story order.
- Add dialogue, narration, music, ambience, and sound effects.
- Review transitions and continuity.
- Export the final 16:9 film.

### Shorts

- Select moments with a clear visual hook and self-contained action.
- Check whether the action remains readable in 9:16.
- Reframe or edit vertically only when the subject remains visible.
- If a scene cannot be reframed effectively, prepare a dedicated vertical generation using the same character and world references.
- Link every Short to its source episode and source scene(s).

## 19. Quality-control checklist

### Character consistency
- [ ] Lilo's face, hair, eyes, glasses, outfit, and proportions are consistent.
- [ ] Dragon design and proportions are consistent.
- [ ] Butterfly design is consistent.
- [ ] Flower crown appears only from Scene 38 onward, settling in Scene 39.

### Story continuity
- [ ] Scene order and story events match the script.
- [ ] Dialogue is preserved accurately in the approved English-language version.
- [ ] The dragon's position and movement state make sense between scenes.
- [ ] Puzzle stones are inserted blue, green, then gold.
- [ ] The star is recovered in Scene 33.
- [ ] The forest transformation follows the dragon's use of the star.
- [ ] The ending preserves the intended goodbye and final narration.

### Visual and technical quality
- [ ] No unwanted text, subtitles, logos, or watermarks.
- [ ] No unintended extra cast characters.
- [ ] No major visual defects or malformed anatomy.
- [ ] Lighting and color grading fit the surrounding scenes.
- [ ] The clip has usable framing and motion.
- [ ] The final frame can support the next scene where relevant.
- [ ] Audio is clear and correctly synchronized in the final edit.

## 20. Recommended implementation phases

### Phase 1 — Project foundation
- Create the Lilo Wonder Tales project.
- Create episode `EP001`.
- Store the global Flow prompt template.
- Add the 45 scenes and their act assignments.
- Preserve the supplied descriptions and dialogue.

### Phase 2 — Canonical asset library
- Create Lilo, Golden Dragon, and Golden Butterfly character records.
- Add approved reference images.
- Create the environment and object records.
- Add the flower-crown story-state rule.

### Phase 3 — Scene production manager
- Add scene status workflow.
- Add scene prompt editor and version history.
- Add reference selection.
- Add continuity notes and previous-scene frame support.
- Build the Flow Scene Pack export.

### Phase 4 — Generation and review
- Import downloaded Flow clips.
- Store multiple generation attempts.
- Compare takes.
- Select and approve clips.
- Track missing or rejected scenes.

### Phase 5 — Post-production
- Assemble approved scenes.
- Add dialogue, narration, music, and sound effects.
- Export the 16:9 episode.
- Create linked Shorts and vertical edits.

## 21. Definition of done for EP001

EP001 is ready for final publishing when:

- All 45 scenes have an approved clip or an explicitly accepted editorial substitute.
- Character and environment references are stored and versioned.
- The story and dialogue have been checked against the source script.
- Continuity issues have been reviewed.
- Audio, music, and sound effects are mixed.
- The final 16:9 video has been reviewed from beginning to end.
- Shorts are exported separately and linked to their source scenes.
- Project files, prompts, references, and final exports are backed up.

---

## Appendix A — Key production decisions

| Topic | Decision |
|---|---|
| Story format | Connected episodes in one ongoing story universe |
| Character development | New characters introduced gradually |
| Video generation | Google Flow |
| Flow operation | User-operated, supported by Studio-prepared scene packs |
| Automation | Semi-automated |
| Episode structure | Acts and scene-level production records |
| Content strategy | Long-form stories plus Shorts using the same characters and universe |
| EP001 planned scene count | 45 |
| EP001 estimated raw runtime | Approximately 6 minutes |

## Appendix B — Important implementation constraint

The Studio Manager is a production-management and preparation system. It can organize prompts, references, scene states, downloaded clips, and editing tasks. Unless a supported Google Flow integration becomes available and is verified, the user must perform generation and download operations in Flow manually.

This constraint should be reflected in the product design from the beginning.
