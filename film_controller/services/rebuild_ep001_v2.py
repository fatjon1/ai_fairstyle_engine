"""
Build updated EP001 ('Lilo and the Secret of the Enchanted Forest') from the new download folder
using the exact build_lilo_movie.py mastering pipeline (EBU R128 per-clip loudness matching,
0.6s synced xfade + equal-power qsin acrossfade, glue compression, -16 LUFS final master,
1080p Lanczos upscale), AND link the final MP4 + last_frame.jpg thumbnails into LiloStudio!
"""

import concurrent.futures
import pathlib
import re
import shutil
import subprocess
import sys

SRC_DIR = pathlib.Path(r"C:\Users\user\Downloads\dic 29 - 13_16 (1)")
TMP_DIR = pathlib.Path(r"D:\ai-fairytale-engine\temp\lilo_ep001_v2_chunks")
OUT_DIR = pathlib.Path(r"D:\ai-fairytale-engine\film_controller\assets\renders")
FINAL_OUT = OUT_DIR / "Lilo_EP001_v2_MASTERED_1080p.mp4"

STUDIO_EP1 = pathlib.Path(r"D:\ai-fairytale-engine\LiloStudio\projects\lilo-wonder-tales\episodes\EP001")
STUDIO_FINAL = STUDIO_EP1 / "final" / "EP001_Lilo_and_the_Secret_of_the_Enchanted_Forest_v1_mastered.mp4"

TRANSITION_DUR = 0.6
TARGET_CLIP_LUFS = -18.0
MAX_BOOST_DB = 15.0
MIN_CUT_DB = -10.0

# Exact 45/45 verified order matching both build_lilo_movie.py and lilo_studio.db
SCENES = [
    "Stone_cottage_in_forest_8eebd646.mp4",                     # 01 - A Beautiful Morning
    "klip2_Toddler_walking_outside_cottage_…_dca2a86d.mp4",     # 02 - Lilo Comes Out (UPDATED)
    "Child_watching_golden_butterfly_2b783d4f.mp4",             # 03 - The Golden Butterfly
    "Toddler_following_butterfly_in_g…_cca949f9.mp4",           # 04 - Follow the Butterfly
    "Toddler_opening_garden_gate_2faf00d5.mp4",                 # 05 - The Forest Gate
    "Toddler_walking_in_enchanted_forest_0d2a4ebd.mp4",         # 06 - Entering the Enchanted Forest
    "Toddler_touching_stream_water_18ca3a5a.mp4",               # 07 - The Magical Stream
    "Toddler_investigates_crying_behi…_672fa62f.mp4",           # 08 - A Strange Sound (UPDATED)
    "Lilo_comforting_crying_baby_dragon_e503f0a2.mp4",          # 09 - The Little Dragon
    "Toddler_and_dragon_summon_star_eae3a4e4.mp4",              # 10 - The Lost Star (UPDATED)
    "Toddler_befriending_tiny_golden_…_ac186686.mp4",           # 11 - A Promise of Friendship
    "Lilo_and_dragon_walking_path_44fe6413.mp4",                # 12 - The Journey Begins
    "Child_and_dragon_crossing_bridge_82d5bae0.mp4",            # 13 - The Wooden Bridge
    "Lilo_and_dragon_laughing_together_2d39119a.mp4",           # 14 - A Playful Moment
    "Lilo_and_dragon_enter_meadow_48995d53.mp4",                # 15 - The Flower Meadow
    "Toddler_and_dragon_walking_throu…_ab8cf23f.mp4",           # 16 - The Path Between the Trees
    "Toddler_and_dragon_discovering_w…_93dfec5b.mp4",           # 17 - Hearing the Waterfall
    "Lilo_and_dragon_viewing_waterfall_41d69732.mp4",           # 18 - The First View of the Waterfall
    "Lilo_and_dragon_discovering_cave_d1f2ed86.mp4",            # 19 - The Hidden Entrance (UPDATED)
    "Toddler_and_dragon_approaching_w…_5ad40fc2.mp4",           # 20 - Approaching the Waterfall
    "Child_and_dragon_finding_doorway_5d5b3a70.mp4",            # 21 - Behind the Water
    "Toddler_touching_magical_stone_door_89c69ac4.mp4",         # 22 - The Ancient Door
    "Toddler_and_dragon_inspecting_st…_d93f9c9c.mp4",           # 23 - Three Magical Stones
    "Boy_placing_stone_in_doorway_f17cfcef.mp4",                # 24 - Solving the Puzzle (Blue)
    "Toddler_places_stone_in_door_7c637683.mp4",                # 25 - The Second Stone (Green)
    "Toddler_places_stone_in_doorway_fce5602f.mp4",             # 26 - The Final Stone (Gold)
    "Toddler_and_dragon_entering_chamber_e3e1f62a.mp4",         # 27 - The Secret Door Opens
    "Characters_enter_crystal_cave_1c44cc09.mp4",               # 28 - The Crystal Chamber
    "Lilo_finds_the_golden_star_077194b6.mp4",                  # 29 - The Golden Star
    "Golden_dragon_jumping_for_star_89fa88f4.mp4",              # 30 - Too High to Reach
    "Lilo_picks_up_crystal_884e7c4b.mp4",                       # 31 - The Crystal of Light
    "Toddler_holding_crystal_toward_star_5c1289ba.mp4",         # 32 - The Magical Connection
    "Dragon_holds_golden_star_7a98f757.mp4",                    # 33 - The Star Returns
    "Dragon_raises_golden_star_8ddc370d.mp4",                   # 34 - The Dragon's Magic
    "Golden_energy_travels_past_water…_bd4adf43.mp4",           # 35 - The Forest Awakens
    "Toddler_and_dragon_watch_forest_938609a6.mp4",             # 36 - A World of Light
    "Dragon_thanks_toddler_in_clearing_6d39bb2a.mp4",           # 37 - Thank You, My Friend
    "Dragon_raising_star_for_toddler_ca4e8c41.mp4",             # 38 - A Magical Gift
    "Flower_crown_lands_on_Lilo_97b9bf06.mp4",                  # 39 - The Flower Crown
    "Golden_dragon_flying_around_toddler_2eb95598.mp4",         # 40 - The Dance of Magic (UPDATED)
    "Lilo_and_dragon_standing_together_c7807c4b.mp4",           # 41 - Sunset in the Forest
    "Toddler_and_companions_walking_home_a2061baa.mp4",         # 42 - The Journey Home
    "Toddler_and_dragon_parting_ways_1278e3b3.mp4",             # 43 - One Last Moment Together
    "Dragon_flying_away_from_toddler_28a0f36b.mp4",             # 44 - Goodbye, My Friend
    "Lilo_standing_on_wooden_bridge_bd7274c9.mp4",              # 45 - The Magic Never Ends
]


def get_duration(path: pathlib.Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ])
    return float(out.decode().strip())


def measure_lufs(path: pathlib.Path) -> float:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True,
    )
    matches = re.findall(r"I:\s+(-?\d+\.\d+)\s+LUFS", res.stderr)
    return float(matches[-1]) if matches else TARGET_CLIP_LUFS


def merge_with_transitions(
    inputs: list[pathlib.Path],
    output: pathlib.Path,
    gains_db: list[float] | None = None,
    trans_dur: float = TRANSITION_DUR,
    is_final: bool = False,
) -> float:
    durations = [get_duration(p) for p in inputs]
    cmd = ["ffmpeg", "-y"]
    for p in inputs:
        cmd.extend(["-i", str(p)])

    filters = []
    for i in range(len(inputs)):
        filters.append(
            f"[{i}:v]settb=AVTB,fps=24,scale=1920:1080:flags=lanczos:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,setsar=1,format=yuv420p[v{i}]"
        )
        a_chain = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS"
        if gains_db is not None:
            g = gains_db[i]
            a_chain += f",highpass=f=35,volume={g:+.2f}dB,alimiter=limit=-1.5dB:attack=5:release=50"
        filters.append(f"[{i}:a]{a_chain}[a{i}]")

    cur_v = "v0"
    cur_a = "a0"
    cur_dur = durations[0]

    for i in range(1, len(inputs)):
        offset = max(0.0, cur_dur - trans_dur)
        next_v = f"vx{i}"
        next_a = f"ax{i}"
        filters.append(
            f"[{cur_v}][v{i}]xfade=transition=fade:duration={trans_dur:.3f}:offset={offset:.3f}[{next_v}]"
        )
        filters.append(
            f"[{cur_a}][a{i}]acrossfade=d={trans_dur:.3f}:c1=qsin:c2=qsin[{next_a}]"
        )
        cur_v = next_v
        cur_a = next_a
        cur_dur = cur_dur + durations[i] - trans_dur

    if is_final:
        fade_in = 1.0
        fade_out = 1.5
        fade_out_start = max(0.0, cur_dur - fade_out)
        filters.append(
            f"[{cur_v}]fade=t=in:st=0:d={fade_in:.2f},fade=t=out:st={fade_out_start:.3f}:d={fade_out:.2f}[vout]"
        )
        filters.append(
            f"[{cur_a}]acompressor=threshold=-20dB:ratio=2.2:attack=15:release=180:makeup=1.0dB,"
            f"afade=t=in:st=0:d={fade_in:.2f},afade=t=out:st={fade_out_start:.3f}:d={fade_out:.2f},"
            f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]"
        )
        v_map, a_map = "[vout]", "[aout]"
        crf, preset, a_bitrate = "18", "fast", "192k"
    else:
        v_map, a_map = f"[{cur_v}]", f"[{cur_a}]"
        crf, preset, a_bitrate = "15", "veryfast", "256k"

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", v_map,
        "-map", a_map,
        "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", a_bitrate, "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(output),
        "-loglevel", "error",
    ])

    subprocess.run(cmd, check=True)
    return cur_dur


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    paths = [SRC_DIR / name for name in SCENES]
    missing = [p for p in paths if not p.exists()]
    if missing:
        sys.exit(f"Missing files: {missing}")

    print("[1/4] Measuring per-clip loudness (EBU R128) in parallel...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        lufs_list = list(ex.map(measure_lufs, paths))
    gains = [max(MIN_CUT_DB, min(MAX_BOOST_DB, TARGET_CLIP_LUFS - lufs)) for lufs in lufs_list]
    print(f"  LUFS range: {min(lufs_list):.1f} to {max(lufs_list):.1f} | Gains: {min(gains):+.1f} to {max(gains):+.1f} dB")

    print("[2/4] Merging 5 chunks (9 scenes each, 0.6s synced xfade + qsin acrossfade)...")
    chunks = []
    for idx in range(0, len(paths), 9):
        group = paths[idx:idx + 9]
        group_gains = gains[idx:idx + 9]
        ci = idx // 9 + 1
        cp = TMP_DIR / f"chunk_{ci:02d}.mp4"
        dur = merge_with_transitions(group, cp, gains_db=group_gains, trans_dur=TRANSITION_DUR, is_final=False)
        print(f"  Chunk {ci}/5 done ({dur:.2f}s)")
        chunks.append(cp)

    print("[3/4] Mastering final 1080p movie (-16 LUFS, glue compressor, intro/outro fades)...")
    final_dur = merge_with_transitions(chunks, FINAL_OUT, gains_db=None, trans_dur=TRANSITION_DUR, is_final=True)

    # Also populate Lilo Studio Manager thumbnails & final export so the UI shows zero 404s
    print("[4/4] Linking final MP4 & extracting 45 last_frame.jpg thumbnails into LiloStudio...")
    STUDIO_FINAL.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(FINAL_OUT, STUDIO_FINAL)
    for sn, p in enumerate(paths, 1):
        cont_dir = STUDIO_EP1 / "scenes" / f"SC{sn:03d}" / "continuity"
        cont_dir.mkdir(parents=True, exist_ok=True)
        lf = cont_dir / "last_frame.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-sseof", "-0.1", "-i", str(p), "-update", "1", "-frames:v", "1", "-q:v", "3", str(lf), "-loglevel", "error"],
            check=True,
        )

    size_mb = FINAL_OUT.stat().st_size / (1024 * 1024)
    print(f"\nCOMPLETE! {FINAL_OUT}")
    print(f"Duration: {final_dur/60:.2f} min ({final_dur:.2f}s) | Size: {size_mb:.2f} MB")
    print(f"LiloStudio synced: {STUDIO_FINAL}")


if __name__ == "__main__":
    main()
