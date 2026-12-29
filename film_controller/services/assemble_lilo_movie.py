"""Assemble all 45 clips of 'Lilo and the Secret of the Enchanted Forest' in exact guid.md order."""

import json
import subprocess
from pathlib import Path

SRC_DIR = Path(r"C:\Users\user\Downloads\dic 29 - 13_16")
OUT_DIR = Path(r"D:\ai-fairytale-engine\film_controller\assets\renders")
WORK_DIR = Path(r"D:\ai-fairytale-engine\temp\lilo_assembly")
OUT_DIR.mkdir(parents=True, exist_ok=True)
WORK_DIR.mkdir(parents=True, exist_ok=True)

FINAL_MP4 = OUT_DIR / "Lilo_and_the_Secret_of_the_Enchanted_Forest_6min_1080p.mp4"
FINAL_MANIFEST = OUT_DIR / "Lilo_scene_order.json"

# Verified 1-to-1 mapping (contact sheet index 01..45 -> Scene 01..45 from guid.md)
SCENE_ORDER = [
    (1,  "Stone_cottage_in_forest_8eebd646.mp4",               "A Beautiful Morning"),
    (2,  "Toddler_walks_out_cottage_door_c783fea3.mp4",        "Lilo Comes Out"),
    (3,  "Child_watching_golden_butterfly_2b783d4f.mp4",       "The Golden Butterfly"),
    (4,  "Toddler_following_butterfly_in_g…_cca949f9.mp4",     "Follow the Butterfly"),
    (5,  "Toddler_opening_garden_gate_2faf00d5.mp4",           "The Forest Gate"),
    (6,  "Toddler_walking_in_enchanted_forest_0d2a4ebd.mp4",   "Entering the Enchanted Forest"),
    (7,  "Toddler_touching_stream_water_18ca3a5a.mp4",         "The Magical Stream"),
    (8,  "Toddler_investigates_crying_near…_3fad29ad.mp4",     "A Strange Sound"),
    (9,  "Lilo_comforting_crying_baby_dragon_e503f0a2.mp4",    "The Little Dragon"),
    (10, "Dragon_showing_glowing_star_proj…_d4534d1f.mp4",     "The Lost Star"),
    (11, "Toddler_befriending_tiny_golden_…_ac186686.mp4",     "A Promise of Friendship"),
    (12, "Lilo_and_dragon_walking_path_44fe6413.mp4",          "The Journey Begins"),
    (13, "Child_and_dragon_crossing_bridge_82d5bae0.mp4",      "The Wooden Bridge"),
    (14, "Lilo_and_dragon_laughing_together_2d39119a.mp4",     "A Playful Moment"),
    (15, "Lilo_and_dragon_enter_meadow_48995d53.mp4",          "The Flower Meadow"),
    (16, "Toddler_and_dragon_walking_throu…_ab8cf23f.mp4",     "The Path Between the Trees"),
    (17, "Toddler_and_dragon_discovering_w…_93dfec5b.mp4",     "Hearing the Waterfall"),
    (18, "Lilo_and_dragon_viewing_waterfall_41d69732.mp4",     "The First View of the Waterfall"),
    (19, "Toddler_and_dragon_finding_cave_49a51f09.mp4",       "The Hidden Entrance"),
    (20, "Toddler_and_dragon_approaching_w…_5ad40fc2.mp4",     "Approaching the Waterfall"),
    (21, "Child_and_dragon_finding_doorway_5d5b3a70.mp4",      "Behind the Water"),
    (22, "Toddler_touching_magical_stone_door_89c69ac4.mp4",   "The Ancient Door"),
    (23, "Toddler_and_dragon_inspecting_st…_d93f9c9c.mp4",     "Three Magical Stones"),
    (24, "Boy_placing_stone_in_doorway_f17cfcef.mp4",          "Solving the Puzzle (Blue)"),
    (25, "Toddler_places_stone_in_door_7c637683.mp4",          "The Second Stone (Green)"),
    (26, "Toddler_places_stone_in_doorway_fce5602f.mp4",       "The Final Stone (Golden)"),
    (27, "Toddler_and_dragon_entering_chamber_e3e1f62a.mp4",   "The Secret Door Opens"),
    (28, "Characters_enter_crystal_cave_1c44cc09.mp4",         "The Crystal Chamber"),
    (29, "Lilo_finds_the_golden_star_077194b6.mp4",            "The Golden Star"),
    (30, "Golden_dragon_jumping_for_star_89fa88f4.mp4",        "Too High to Reach"),
    (31, "Lilo_picks_up_crystal_884e7c4b.mp4",                 "The Crystal of Light"),
    (32, "Toddler_holding_crystal_toward_star_5c1289ba.mp4",   "The Magical Connection"),
    (33, "Dragon_holds_golden_star_7a98f757.mp4",              "The Star Returns"),
    (34, "Dragon_raises_golden_star_8ddc370d.mp4",             "The Dragon's Magic"),
    (35, "Golden_energy_travels_past_water…_bd4adf43.mp4",     "The Forest Awakens"),
    (36, "Toddler_and_dragon_watch_forest_938609a6.mp4",       "A World of Light"),
    (37, "Dragon_thanks_toddler_in_clearing_6d39bb2a.mp4",     "Thank You, My Friend"),
    (38, "Dragon_raising_star_for_toddler_ca4e8c41.mp4",       "A Magical Gift"),
    (39, "Flower_crown_lands_on_Lilo_97b9bf06.mp4",            "The Flower Crown"),
    (40, "Toddler_and_dragon_playing_833b911e.mp4",            "The Dance of Magic"),
    (41, "Lilo_and_dragon_standing_together_c7807c4b.mp4",     "Sunset in the Forest"),
    (42, "Toddler_and_companions_walking_home_a2061baa.mp4",   "The Journey Home"),
    (43, "Toddler_and_dragon_parting_ways_1278e3b3.mp4",       "One Last Moment Together"),
    (44, "Dragon_flying_away_from_toddler_28a0f36b.mp4",       "Goodbye, My Friend"),
    (45, "Lilo_standing_on_wooden_bridge_bd7274c9.mp4",        "The Magic Never Ends"),
]


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def has_audio(path: Path) -> bool:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "a:0",
            "-show_entries", "stream=codec_type",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return bool(out)


def main():
    # Strict verification: all 45 files on disk, unique, matching folder contents 100%
    all_disk = {p.name for p in SRC_DIR.glob("*.mp4")}
    mapped = {fname for _, fname, _ in SCENE_ORDER}
    assert len(SCENE_ORDER) == 45, f"Expected 45 scenes, got {len(SCENE_ORDER)}"
    assert len(mapped) == 45, "Duplicate filenames detected in SCENE_ORDER!"
    missing = mapped - all_disk
    extra = all_disk - mapped
    assert not missing, f"Missing files: {missing}"
    assert not extra, f"Unmapped files: {extra}"
    print("[OK] Verified exact 1-to-1 match for all 45 clips!")

    norm_files = []
    manifest = []

    for scene_num, fname, title in SCENE_ORDER:
        src = SRC_DIR / fname
        dur = probe_duration(src)
        aud = has_audio(src)
        out_seg = WORK_DIR / f"scene_{scene_num:02d}.mp4"

        vf = "fps=24,scale=1920:1080:flags=lanczos:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1"
        if scene_num == 45:
            # Smooth cinematic fade-to-black ending on Scene 45
            fade_start = max(0.0, dur - 1.5)
            vf += f",fade=t=out:st={fade_start:.2f}:d=1.5"

        fade_out_a = max(0.0, dur - (1.5 if scene_num == 45 else 0.06))
        fade_d_a = 1.5 if scene_num == 45 else 0.06

        if aud:
            af = (
                f"aformat=sample_rates=48000:channel_layouts=stereo,"
                f"loudnorm=I=-16:TP=-1.5:LRA=11,"
                f"afade=t=in:st=0:d=0.06,afade=t=out:st={fade_out_a:.2f}:d={fade_d_a}"
            )
            cmd = [
                "ffmpeg", "-y", "-i", str(src),
                "-vf", vf, "-af", af,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", str(out_seg), "-loglevel", "error",
            ]
        else:
            cmd = [
                "ffmpeg", "-y", "-i", str(src),
                "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={dur:.2f}",
                "-vf", vf,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", str(out_seg), "-loglevel", "error",
            ]

        subprocess.run(cmd, check=True)
        norm_files.append(out_seg)
        manifest.append({
            "scene_number": scene_num,
            "title": title,
            "source_file": fname,
            "duration_sec": round(dur, 2),
            "has_audio": aud,
        })
        if scene_num % 5 == 0 or scene_num == 1 or scene_num == 45:
            print(f"  Normalized scene {scene_num:02d}/45: {title} ({dur:.2f}s)")

    concat_txt = WORK_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_files), encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            "-movflags", "+faststart",
            str(FINAL_MP4),
            "-loglevel", "error",
        ],
        check=True,
    )

    FINAL_MANIFEST.write_text(json.dumps({"title": "Lilo and the Secret of the Enchanted Forest", "scenes": manifest}, indent=2, ensure_ascii=False), encoding="utf-8")

    total_dur = probe_duration(FINAL_MP4)
    size_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"\nDONE! Final 1080p movie: {FINAL_MP4}")
    print(f"Duration: {total_dur/60:.2f} min ({total_dur:.2f}s) | Size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
