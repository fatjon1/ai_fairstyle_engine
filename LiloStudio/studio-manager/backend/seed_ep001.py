#!/usr/bin/env python3
"""Seed Lilo Studio Manager with Universe Bible + complete EP001 import."""

import concurrent.futures
import json
import pathlib
import re
import shutil

from config import (
    DEFAULT_PROJECT_SLUG,
    ensure_episode_dirs,
    ensure_scene_dirs,
    episode_dir,
    to_rel_path,
)
from database import db_session, init_db, utcnow
from media_service import extract_last_frame, measure_lufs, probe_video

WORKSPACE = pathlib.Path("/home/fatjon/ai_fairstyle_engine")
GUID_MD = WORKSPACE / "guid.md"
BLUEPRINT_MD = WORKSPACE / "Lilo_Studio_EP001_Production_Blueprint(1).md"
CLIPS_DIR = pathlib.Path("/home/fatjon/Downloads/dic 29 - 13_16")
EXISTING_FINAL = WORKSPACE / "output" / "Lilo_and_the_Secret_of_the_Enchanted_Forest.mp4"

GLOBAL_FLOW_TEMPLATE = """Create an 8-second, 16:9 cinematic 3D animated feature-film clip at the highest available quality, 24 fps if supported.
Use the uploaded World Style Bible images as permanent visual references. Use the uploaded Lilo character reference as the exact identity reference whenever Lilo appears.
Maintain the same storybook fantasy world, detailed vegetation, warm golden sunlight where appropriate, volumetric lighting, realistic shadows, expressive animation, smooth cinematic camera movement, and consistent color grading.
Maintain character designs, proportions, clothing, colors, and facial features consistently.
No subtitles, captions, visible text, logos, or watermarks. Do not introduce additional cast characters."""

CHARACTERS = [
    (
        "CHAR_LILO",
        "Lilo",
        "Main protagonist",
        "Toddler with round toddler face, rosy cheeks, short tousled wavy dark-brown hair, large brown eyes, round green glasses, rust-red short-sleeve T-shirt, medium-blue denim overalls with metal buckles and rolled cuffs, tan lace-up ankle boots, embroidered smiling orange-yellow sun on front pocket.",
        "Must remain recognizably the same toddler in every scene. Do not change facial structure, eye shape/color, hairstyle, glasses, clothing, or body proportions.",
        "Scenes 01-37: no flower crown. Scene 38: crown forms above Lilo. Scenes 39-45: wears the golden flower crown.",
    ),
    (
        "CHAR_GOLDEN_DRAGON",
        "Golden Baby Dragon",
        "Deuteragonist / magical companion",
        "Tiny golden baby dragon with rounded body, soft golden-yellow scales, large expressive blue eyes, two tiny horns, small rounded wings, short tail, friendly face, cute childlike proportions.",
        "Maintain exact face, body proportions, scale color, eye color, horns, wings, and tail in every scene.",
        "Track walking, standing, jumping, flying, or holding the golden star (recovered in Scene 33).",
    ),
    (
        "CHAR_GOLDEN_BUTTERFLY",
        "Golden Butterfly",
        "Recurring magical guide",
        "Tiny magical golden butterfly with delicate transparent shimmering wings emitting warm golden light.",
        "Maintain consistent glowing golden butterfly appearance whenever guiding Lilo.",
        "Appears in Acts 1, 2, and 5 to guide Lilo into the forest and back home.",
    ),
]

ENVIRONMENTS = [
    ("ENV_COTTAGE", "Lilo's Cottage", "Cozy stone cottage nestled in a lush enchanted forest with charming wooden front door.", "Warm morning golden sunlight"),
    ("ENV_COTTAGE_GARDEN", "Cottage Garden & Path", "Small colorful flower garden and winding stone pathway outside the cottage.", "Bright storybook morning"),
    ("ENV_FOREST_GATE", "Wooden Forest Gate", "Small wooden garden gate separating the cottage garden from the enchanted forest.", "Warm golden sunbeams"),
    ("ENV_FOREST_PATH", "Enchanted Forest Path", "Winding woodland path framed by ancient trees, glowing mushrooms, and flowers.", "Volumetric golden canopy light"),
    ("ENV_MAGICAL_STREAM", "Magical Stream", "Clear sparkling forest stream with smooth stones and colorful little fish.", "Sparkling sunlit water reflections"),
    ("ENV_MUSHROOM_CLEARING", "Giant Red Mushroom Clearing", "Cozy forest clearing with giant red mushrooms and colorful wildflowers.", "Soft dappled forest light"),
    ("ENV_WOODEN_BRIDGE", "Wooden Bridge", "Charming old wooden plank and rope bridge spanning the forest stream.", "Warm daylight / late-afternoon sunset variant"),
    ("ENV_FLOWER_MEADOW", "Flower Meadow", "Magnificent open meadow filled with tall pink, yellow, purple, blue, and orange flowers.", "Sunlit open meadow"),
    ("ENV_ANCIENT_TREES", "Path Between Ancient Trees", "Narrow mystical pathway between enormous ancient trees with massive roots.", "Dappled emerald & gold light"),
    ("ENV_WATERFALL", "Waterfall & Turquoise Pool", "Magnificent waterfall cascading down a tall natural rock wall into a turquoise pool.", "Misty turquoise & sunlit rainbow"),
    ("ENV_HIDDEN_PASSAGE", "Behind the Waterfall", "Sheltered rocky space behind the translucent falling water curtain.", "Cool mist with warm torch/magic glow"),
    ("ENV_STONE_DOOR", "Ancient Stone Door", "Enormous weathered stone doorway engraved with a circular star symbol and 3 stone slots.", "Mysterious cavern glow"),
    ("ENV_CRYSTAL_CHAMBER", "Hidden Crystal Chamber", "Enormous underground cave filled with glowing blue, purple, and pink crystals and central pedestal.", "Warm golden starlight + crystal reflections"),
    ("ENV_FOREST_RESTORED", "Restored Enchanted Forest", "Awakened glowing enchanted forest illuminated by restored magic and sunset hues.", "Golden magical luminescence / sunset"),
]

OBJECTS = [
    ("OBJ_GOLDEN_STAR", "Golden Magical Star", "Lost by the dragon; recovered in Act 4 to restore the forest.", "Recovered by dragon in Scene 33; used in Scenes 34 and 38."),
    ("OBJ_BLUE_STONE", "Blue Magical Stone", "First puzzle stone inserted into the left slot of the ancient door.", "Picked up in Scene 23, inserted in Scene 24."),
    ("OBJ_GREEN_STONE", "Green Magical Stone", "Second puzzle stone inserted into the center slot of the ancient door.", "Inserted in Scene 25."),
    ("OBJ_GOLD_STONE", "Golden Magical Stone", "Final puzzle stone inserted into the right slot of the ancient door.", "Inserted in Scene 26."),
    ("OBJ_LIGHT_CRYSTAL", "Crystal of Light", "Transparent glowing crystal used to connect with and lower the floating star.", "Picked up in Scene 31, beamed in Scene 32."),
    ("OBJ_FLOWER_CROWN", "Magical Flower Crown", "Gift of friendship formed by the dragon for Lilo.", "Created in Scene 38, lands in Scene 39, worn through Scene 45."),
]

ACTS = [
    (1, "Discovery and First Meeting", "Lilo discovers the enchanted forest and meets the dragon.", 1, 9),
    (2, "Friendship Begins", "Lilo promises to help; the friends begin their journey.", 10, 18),
    (3, "The Secret Behind the Waterfall", "They find the hidden entrance and solve the ancient door puzzle.", 19, 27),
    (4, "The Lost Star", "They recover the lost star and restore the forest's magic.", 28, 36),
    (5, "Gift of Friendship", "The dragon thanks Lilo, gives a flower crown, and they say goodbye.", 37, 45),
]

EP001_CLIPS = [
    "Stone_cottage_in_forest_8eebd646.mp4",
    "klip2_Toddler_walking_outside_cottage_…_dca2a86d.mp4",
    "Child_watching_golden_butterfly_2b783d4f.mp4",
    "Toddler_following_butterfly_in_g…_cca949f9.mp4",
    "Toddler_opening_garden_gate_2faf00d5.mp4",
    "Toddler_walking_in_enchanted_forest_0d2a4ebd.mp4",
    "Toddler_touching_stream_water_18ca3a5a.mp4",
    "Toddler_investigates_crying_behi…_672fa62f.mp4",
    "Lilo_comforting_crying_baby_dragon_e503f0a2.mp4",
    "Toddler_and_dragon_summon_star_eae3a4e4.mp4",
    "Toddler_befriending_tiny_golden_…_ac186686.mp4",
    "Lilo_and_dragon_walking_path_44fe6413.mp4",
    "Child_and_dragon_crossing_bridge_82d5bae0.mp4",
    "Lilo_and_dragon_laughing_together_2d39119a.mp4",
    "Lilo_and_dragon_enter_meadow_48995d53.mp4",
    "Toddler_and_dragon_walking_throu…_ab8cf23f.mp4",
    "Toddler_and_dragon_discovering_w…_93dfec5b.mp4",
    "Lilo_and_dragon_viewing_waterfall_41d69732.mp4",
    "Lilo_and_dragon_discovering_cave_d1f2ed86.mp4",
    "Toddler_and_dragon_approaching_w…_5ad40fc2.mp4",
    "Child_and_dragon_finding_doorway_5d5b3a70.mp4",
    "Toddler_touching_magical_stone_door_89c69ac4.mp4",
    "Toddler_and_dragon_inspecting_st…_d93f9c9c.mp4",
    "Boy_placing_stone_in_doorway_f17cfcef.mp4",
    "Toddler_places_stone_in_door_7c637683.mp4",
    "Toddler_places_stone_in_doorway_fce5602f.mp4",
    "Toddler_and_dragon_entering_chamber_e3e1f62a.mp4",
    "Characters_enter_crystal_cave_1c44cc09.mp4",
    "Lilo_finds_the_golden_star_077194b6.mp4",
    "Golden_dragon_jumping_for_star_89fa88f4.mp4",
    "Lilo_picks_up_crystal_884e7c4b.mp4",
    "Toddler_holding_crystal_toward_star_5c1289ba.mp4",
    "Dragon_holds_golden_star_7a98f757.mp4",
    "Dragon_raises_golden_star_8ddc370d.mp4",
    "Golden_energy_travels_past_water…_bd4adf43.mp4",
    "Toddler_and_dragon_watch_forest_938609a6.mp4",
    "Dragon_thanks_toddler_in_clearing_6d39bb2a.mp4",
    "Dragon_raising_star_for_toddler_ca4e8c41.mp4",
    "Flower_crown_lands_on_Lilo_97b9bf06.mp4",
    "Golden_dragon_flying_around_toddler_2eb95598.mp4",
    "Lilo_and_dragon_standing_together_c7807c4b.mp4",
    "Toddler_and_companions_walking_home_a2061baa.mp4",
    "Toddler_and_dragon_parting_ways_1278e3b3.mp4",
    "Dragon_flying_away_from_toddler_28a0f36b.mp4",
    "Lilo_standing_on_wooden_bridge_bd7274c9.mp4",
]


def parse_guid_scenes() -> dict[int, dict[str, str]]:
    text = GUID_MD.read_text(encoding="utf-8")
    blocks = re.split(r"(?=^### SCENE \d+)", text, flags=re.M)
    parsed: dict[int, dict[str, str]] = {}
    for b in blocks:
        m = re.match(r"^### SCENE (\d+)\s*[–-]\s*(.+)$", b.strip(), flags=re.M)
        if not m:
            continue
        num = int(m.group(1))
        title = m.group(2).strip().title()

        def grab(label: str) -> str:
            pat = rf"\*\*{label}[^*]*\*\*\s*(.+?)(?=\n\*\*[A-Z]|\n---|\Z)"
            mm = re.search(pat, b, flags=re.S)
            return mm.group(1).strip() if mm else ""

        video_prompt = grab("VIDEO PROMPT")
        camera = grab("CAMERA:")
        audio = grab("AUDIO:")
        ending = grab("ENDING FRAME:")
        # Dialogue lines may appear inside video prompt or as **DIALOGUE...**
        dial_matches = re.findall(r"\*\*DIALOGUE[^*]*\*\*\s*([^\n]+)", b)
        dial_clean = " | ".join(d.strip() for d in dial_matches if d.strip().lower() != "none.")
        parsed[num] = {
            "title": title,
            "video_prompt": video_prompt,
            "camera_direction": camera,
            "audio_direction": audio,
            "ending_frame_note": ending,
            "dialogue_albanian": dial_clean,
        }
    return parsed


def scene_env(num: int) -> str:
    if num in (1, 2): return "ENV_COTTAGE"
    if num in (3, 4): return "ENV_COTTAGE_GARDEN"
    if num == 5: return "ENV_FOREST_GATE"
    if num in (6, 10, 11, 12): return "ENV_FOREST_PATH"
    if num == 7: return "ENV_MAGICAL_STREAM"
    if num in (8, 9): return "ENV_MUSHROOM_CLEARING"
    if num in (13, 14, 43, 44, 45): return "ENV_WOODEN_BRIDGE"
    if num == 15: return "ENV_FLOWER_MEADOW"
    if num in (16, 17): return "ENV_ANCIENT_TREES"
    if num in (18, 19, 20): return "ENV_WATERFALL"
    if num == 21: return "ENV_HIDDEN_PASSAGE"
    if 22 <= num <= 27: return "ENV_STONE_DOOR"
    if 28 <= num <= 34: return "ENV_CRYSTAL_CHAMBER"
    return "ENV_FOREST_RESTORED"


def scene_chars(num: int) -> list[str]:
    chars = ["CHAR_LILO"]
    if num >= 9:
        chars.append("CHAR_GOLDEN_DRAGON")
    if num in (3, 4, 5, 6, 7, 15, 16, 42, 43, 45):
        chars.append("CHAR_GOLDEN_BUTTERFLY")
    return chars


def scene_objs(num: int) -> list[str]:
    objs = []
    if num == 23: objs.extend(["OBJ_BLUE_STONE", "OBJ_GREEN_STONE", "OBJ_GOLD_STONE"])
    elif num == 24: objs.append("OBJ_BLUE_STONE")
    elif num == 25: objs.append("OBJ_GREEN_STONE")
    elif num == 26: objs.append("OBJ_GOLD_STONE")
    if num in (29, 30, 32, 33, 34, 38): objs.append("OBJ_GOLDEN_STAR")
    if num in (31, 32): objs.append("OBJ_LIGHT_CRYSTAL")
    if num >= 38: objs.append("OBJ_FLOWER_CROWN")
    return objs


def import_one_clip(item: tuple[int, str]):
    num, fname = item
    src = CLIPS_DIR / fname
    sc_dir = ensure_scene_dirs("EP001", num, DEFAULT_PROJECT_SLUG)
    gen_file = sc_dir / "generations" / f"take_01_{fname}"
    app_file = sc_dir / "approved" / f"EP001_SC{num:03d}_APPROVED.mp4"
    frame_file = sc_dir / "continuity" / "last_frame.jpg"

    if not gen_file.exists():
        shutil.copy2(src, gen_file)
    if not app_file.exists():
        shutil.copy2(src, app_file)
    if not frame_file.exists():
        extract_last_frame(app_file, frame_file)

    meta = probe_video(gen_file)
    lufs = round(measure_lufs(gen_file), 1)
    return num, fname, gen_file, app_file, frame_file, meta, lufs


def main() -> None:
    init_db()
    now = utcnow()
    ep_path = ensure_episode_dirs("EP001", DEFAULT_PROJECT_SLUG)

    # Archive source scripts inside EP001/script/
    for doc in (GUID_MD, BLUEPRINT_MD):
        if doc.exists():
            shutil.copy2(doc, ep_path / "script" / doc.name)

    parsed_scenes = parse_guid_scenes()
    print(f"Parsed {len(parsed_scenes)} scenes from guid.md")

    with db_session() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO projects (id, slug, name, description, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            ("PRJ_LILO_WONDER_TALES", DEFAULT_PROJECT_SLUG, "Lilo Wonder Tales", "Connected 3D animated fairytale episodes in the Enchanted Forest universe.", now, now),
        )
        conn.execute(
            "INSERT OR IGNORE INTO prompt_templates (id, project_id, name, version, content, is_active, created_at) VALUES (?, ?, ?, 1, ?, 1, ?)",
            ("TMPL_FLOW_GLOBAL_V1", "PRJ_LILO_WONDER_TALES", "Google Flow Global Settings", GLOBAL_FLOW_TEMPLATE, now),
        )
        for cid, name, role, app_txt, id_rules, st_rules in CHARACTERS:
            conn.execute(
                """INSERT OR IGNORE INTO characters (id, project_id, name, role, canonical_appearance, identity_rules, story_state_rules, version, status, created_at, updated_at)
                   VALUES (?, 'PRJ_LILO_WONDER_TALES', ?, ?, ?, ?, ?, 1, 'approved', ?, ?)""",
                (cid, name, role, app_txt, id_rules, st_rules, now, now),
            )
        for eid, name, desc, light in ENVIRONMENTS:
            conn.execute(
                """INSERT OR IGNORE INTO environments (id, project_id, name, description, lighting_palette, version, status, created_at, updated_at)
                   VALUES (?, 'PRJ_LILO_WONDER_TALES', ?, ?, ?, 1, 'approved', ?, ?)""",
                (eid, name, desc, light, now, now),
            )
        for oid, name, use, rules in OBJECTS:
            conn.execute(
                """INSERT OR IGNORE INTO objects (id, project_id, name, story_use, state_rules, version, status, created_at, updated_at)
                   VALUES (?, 'PRJ_LILO_WONDER_TALES', ?, ?, ?, 1, 'approved', ?, ?)""",
                (oid, name, use, rules, now, now),
            )
        conn.execute(
            """INSERT OR IGNORE INTO episodes (id, project_id, episode_number, title, premise, aspect_ratio, target_clip_seconds, planned_scene_count, status, created_at, updated_at)
               VALUES ('EP001', 'PRJ_LILO_WONDER_TALES', 1, 'Lilo and the Secret of the Enchanted Forest',
               'Lilo discovers an enchanted forest and meets a sad little golden dragon that has lost its magical star. Together they solve a magical stone puzzle, recover the star, and restore light to the forest.',
               '16:9', 8.0, 45, 'completed', ?, ?)""",
            (now, now),
        )
        for act_num, title, fn, s_start, s_end in ACTS:
            conn.execute(
                "INSERT OR IGNORE INTO acts (id, episode_id, act_number, title, story_function, start_scene, end_scene) VALUES (?, 'EP001', ?, ?, ?, ?, ?)",
                (f"EP001_ACT{act_num}", act_num, title, fn, s_start, s_end),
            )

    print("Importing 45 clips, extracting last frames & measuring LUFS in parallel...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        imported = list(ex.map(import_one_clip, enumerate(EP001_CLIPS, 1)))

    with db_session() as conn:
        for num, fname, gen_file, app_file, frame_file, meta, lufs in imported:
            scene_id = f"EP001_SC{num:03d}"
            gen_id = f"{scene_id}_T01_SEED"
            act_num = next(a[0] for a in ACTS if a[3] <= num <= a[4])
            info = parsed_scenes.get(num, {})
            title = info.get("title", f"Scene {num:02d}")
            vprompt = info.get("video_prompt", "")
            cam = info.get("camera_direction", "")
            aud = info.get("audio_direction", "")
            endf = info.get("ending_frame_note", "")
            dial = info.get("dialogue_albanian", "")

            conn.execute(
                """INSERT OR REPLACE INTO scenes (
                       id, episode_id, act_number, scene_number, title, duration_seconds, aspect_ratio,
                       source_description, video_prompt, camera_direction, audio_direction, ending_frame_note,
                       dialogue_albanian, characters_json, environment_id, objects_json,
                       continuity_out, continuity_frame_path, flow_prompt_version, status,
                       selected_generation_id, approved_generation_id, created_at, updated_at
                   ) VALUES (?, 'EP001', ?, ?, ?, ?, '16:9', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'approved', ?, ?, ?, ?)""",
                (
                    scene_id, act_num, num, title, meta["duration_seconds"],
                    vprompt[:200], vprompt, cam, aud, endf, dial,
                    json.dumps(scene_chars(num)), scene_env(num), json.dumps(scene_objs(num)),
                    endf, to_rel_path(frame_file), gen_id, gen_id, now, now,
                ),
            )
            conn.execute(
                """INSERT OR IGNORE INTO scene_prompt_versions (scene_id, version, video_prompt, camera_direction, audio_direction, ending_frame_note, dialogue_albanian, notes, created_at)
                   VALUES (?, 1, ?, ?, ?, ?, ?, 'Imported from guid.md', ?)""",
                (scene_id, vprompt, cam, aud, endf, dial, now),
            )
            conn.execute(
                """INSERT OR IGNORE INTO generations (id, scene_id, take_number, file_path, original_filename, prompt_version, duration_seconds, width, height, fps, lufs, status, notes, created_at)
                   VALUES (?, ?, 1, ?, ?, 1, ?, ?, ?, ?, ?, 'approved', 'Imported from EP001 downloads', ?)""",
                (gen_id, scene_id, to_rel_path(gen_file), fname, meta["duration_seconds"], meta["width"], meta["height"], meta["fps"], lufs, now),
            )

        # Register existing balanced final export
        if EXISTING_FINAL.exists():
            final_dest = ep_path / "final" / "EP001_Lilo_and_the_Secret_of_the_Enchanted_Forest_v1_mastered.mp4"
            if not final_dest.exists():
                shutil.copy2(EXISTING_FINAL, final_dest)
            fmeta = probe_video(final_dest)
            conn.execute(
                """INSERT OR IGNORE INTO exports (id, episode_id, export_type, file_path, duration_seconds, file_size_bytes, lufs, transition_seconds, scene_count, status, notes, created_at)
                   VALUES ('EXP_EP001_V1', 'EP001', 'episode_16x9', ?, ?, ?, -16.1, 0.6, 45, 'completed', 'Per-clip EBU R128 balanced + 0.6s equal-power crossfade + Scene 19 updated', ?)""",
                (to_rel_path(final_dest), fmeta["duration_seconds"], fmeta["file_size_bytes"], now),
            )

    (ep_path / "episode.json").write_text(
        json.dumps({"id": "EP001", "title": "Lilo and the Secret of the Enchanted Forest", "scenes": 45, "imported_at": now}, indent=2),
        encoding="utf-8",
    )
    print("EP001 seed & import COMPLETE!")


if __name__ == "__main__":
    main()
