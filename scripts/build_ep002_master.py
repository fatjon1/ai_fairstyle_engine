"""
Build EP002 ('Lilo and the Moon Lantern') Full Movie (1080p, 24fps) from all 45 verified
Google Flow Veo 3.1 clips (`SC001`-`SC045`) across:
  - C:\\Users\\user\\Downloads\\dic 29 - 13_16 (1)   (SC001-SC014)
  - C:\\Users\\user\\Downloads                      (SC015-SC045)

Pipeline (identical to EP001 v2 mastered + music):
  1. EBU R128 per-clip loudness measurement & matching (-18 LUFS + highpass 35Hz + alimiter)
  2. 5 chunks x 9 scenes with 0.6s synced video xfade + equal-power qsin audio acrossfade
  3. Final 1080p Lanczos master (-16 LUFS, glue compressor, intro/outro fades)
  4. Continuous 5-Act fairytale orchestral score with automatic sidechaincompress ducking
  5. Sync final MP4 + all 45 last_frame.jpg thumbnails into LiloStudio EP002 folder
"""

import concurrent.futures
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from add_xfade_and_music_lilo import generate_fairytale_score

SRC_DIR_1 = pathlib.Path(r"C:\Users\user\Downloads\dic 29 - 13_16 (1)")
SRC_DIR_2 = pathlib.Path(r"C:\Users\user\Downloads")
TMP_DIR = pathlib.Path(r"D:\ai-fairytale-engine\temp\lilo_ep002_chunks")
OUT_DIR = pathlib.Path(r"D:\ai-fairytale-engine\film_controller\assets\renders")
FINAL_CLEAN = OUT_DIR / "Lilo_EP002_MASTERED_1080p.mp4"
FINAL_MUSIC = OUT_DIR / "Lilo_EP002_MASTERED_1080p_music.mp4"
SCORE_WAV = TMP_DIR / "lilo_ep002_fairytale_score.wav"

STUDIO_EP2 = pathlib.Path(r"D:\ai-fairytale-engine\LiloStudio\projects\lilo-wonder-tales\episodes\EP002")
STUDIO_FINAL = STUDIO_EP2 / "final" / "EP002_Lilo_and_the_Moon_Lantern_v1_mastered.mp4"

TRANSITION_DUR = 0.6
TARGET_CLIP_LUFS = -18.0
MAX_BOOST_DB = 15.0
MIN_CUT_DB = -10.0

# Exact 45/45 verified keepers (glob patterns matched across SRC_DIR_1 & SRC_DIR_2)
SCENE_PATTERNS = [
    # ACT 1: WHEN THE LIGHTS GO OUT (SC001-SC009)
    ("SC001", "Cottage_establishing_shot_at_twi*c57be1e0.mp4"),
    ("SC002", "Lilo_steps_into_evening_garden_bb3f8b72.mp4"),
    ("SC003", "Lilo_and_golden_butterfly_3bbb2154.mp4"),
    ("SC004", "Lilo_hugging_baby_dragon_e5035eba.mp4"),
    ("SC005", "Lilo_and_dragon_enter_glade_755b2269.mp4"),
    ("SC006", "Lilo_finding_baby_owl_39a2a53e.mp4"),
    ("SC007", "Owl_afraid_of_dark_lantern_34097baa.mp4"),
    ("SC008", "Lilo_examines_dim_moon_lantern_f5e59130.mp4"),
    ("SC009", "Characters_lighting_up_magical_l*64d5db8e.mp4"),
    # ACT 2: THE LANTERN QUEST BEGINS (SC010-SC018)
    ("SC010", "Lilo_follows_fireflies_down_path_2cadbacd.mp4"),
    ("SC011", "Toddler_walking_on_firefly_path_3e923fc4.mp4"),
    ("SC012", "Characters_learning_to_be_brave_3d4799fd.mp4"),
    ("SC013", "Character_walking_through_natura*60e4a499.mp4"),
    ("SC014", "Three_friends_walking_forest_path_59e5b4c2.mp4"),
    ("SC015", "Characters_laughing_on_bridge_a6cb6110.mp4"),
    ("SC016", "Characters_walking_through_fores*c452317e.mp4"),
    ("SC017", "Characters_discovering_starlight*c148d594.mp4"),
    ("SC018", "Lilo_and_friends_examine_lantern_082fac59.mp4"),
    # ACT 3: THREE DEWDROPS OF LIGHT (SC019-SC027)
    ("SC019", "Lilo_reaching_for_silver_drop_b986cc68.mp4"),
    ("SC020", "Golden_dragon_lighting_stepping*99142e8f.mp4"),
    ("SC021", "Child_reaching_for_glowing_dewdrop_c5bb6064.mp4"),
    ("SC022", "Lilo_guides_dewdrop_into_lantern_9fe1b5d1.mp4"),
    ("SC023", "Characters_approach_glowing_weep*5d1d7239.mp4"),
    ("SC024", "Baby_owl_flying_upward_ec034dc9.mp4"),
    ("SC025", "Owl_drops_dewdrop_into_lantern_999eb228.mp4"),
    ("SC026", "Three_friends_approach_glowing_d*96270328.mp4"),
    ("SC027", "Lilo_illuminates_lantern_with_fi*b2deb5e1.mp4"),
    # ACT 4: THE ANCIENT MOON TREE (SC028-SC036)
    ("SC028", "Child_viewing_Ancient_Moon_Tree_997bc7ee.mp4"),
    ("SC029", "Lilo_climbing_Moon_Tree_steps_8e42d32a.mp4"),
    ("SC030", "Character_lifting_lantern_together_de66af3b.mp4"),
    ("SC031", "Ancient_Moon_Tree_lights_up_08e0be15.mp4"),
    ("SC032", "Golden_butterfly_gliding_through*deb95d60.mp4"),
    ("SC033", "Golden_butterfly_gliding_over_lake_df77e2e3.mp4"),
    ("SC034", "Characters_celebrating_in_glowin*999960cb.mp4"),
    ("SC035", "Child_and_animals_in_clearing_2065d186.mp4"),
    ("SC036", "Three_friends_hugging_in_clearing_fa121a5a.mp4"),
    # ACT 5: A GENTLE GOODNIGHT (SC037-SC045)
    ("SC037", "Toddler_and_baby_animals_celebra*.mp4"),
    ("SC038", "Characters_walking_on_forest_path*.mp4"),
    ("SC039", "Three_friends_crossing_wooden_br*233725ea.mp4"),
    ("SC040", "Child_and_animals_in_forest_7ccb95de.mp4"),
    ("SC041", "Characters_walking_down_forest_path_613507c3.mp4"),
    ("SC042", "Child_hugging_baby_dragon*.mp4"),
    ("SC043", "Toddler_waving_at_departing_dragon_22e42289.mp4"),
    ("SC044", "Child_walking_to_cottage_door_d758369a.mp4"),
    ("SC045", "Fairy_butterfly_drifts_upward_13bdb0ec.mp4"),
]


def resolve_scenes() -> list[tuple[str, pathlib.Path]]:
    all_mp4 = list(SRC_DIR_1.glob("*.mp4")) + list(SRC_DIR_2.glob("*.mp4"))
    resolved = []
    missing = []
    for sc, pat in SCENE_PATTERNS:
        hits = sorted([p for p in all_mp4 if p.match(pat)], key=lambda p: p.stat().st_mtime, reverse=True)
        if not hits:
            missing.append((sc, pat))
        else:
            resolved.append((sc, hits[0]))
    if missing:
        sys.exit(f"Missing {len(missing)} scenes: {missing}")
    return resolved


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

    resolved = resolve_scenes()
    paths = [p for _, p in resolved]
    print(f"[OK] Resolved all {len(paths)}/45 EP002 scenes!")

    print("[1/5] Measuring per-clip loudness (EBU R128) in parallel...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        lufs_list = list(ex.map(measure_lufs, paths))
    gains = [max(MIN_CUT_DB, min(MAX_BOOST_DB, TARGET_CLIP_LUFS - lufs)) for lufs in lufs_list]
    print(f"  LUFS range: {min(lufs_list):.1f} to {max(lufs_list):.1f} | Gains: {min(gains):+.1f} to {max(gains):+.1f} dB")

    print("[2/5] Merging 5 chunks (9 scenes each, 0.6s synced xfade + qsin acrossfade)...")
    chunks = []
    for idx in range(0, len(paths), 9):
        group = paths[idx:idx + 9]
        group_gains = gains[idx:idx + 9]
        ci = idx // 9 + 1
        cp = TMP_DIR / f"chunk_{ci:02d}.mp4"
        dur = merge_with_transitions(group, cp, gains_db=group_gains, trans_dur=TRANSITION_DUR, is_final=False)
        print(f"  Chunk {ci}/5 done ({dur:.2f}s)")
        chunks.append(cp)

    print("[3/5] Mastering clean 1080p movie (-16 LUFS, glue compressor, intro/outro fades)...")
    final_dur = merge_with_transitions(chunks, FINAL_CLEAN, gains_db=None, trans_dur=TRANSITION_DUR, is_final=True)
    exact_dur = get_duration(FINAL_CLEAN)

    print("[4/5] Composing 5-Act fairytale score & mixing with sidechain ducking...")
    generate_fairytale_score(exact_dur, SCORE_WAV)
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(FINAL_CLEAN),
            "-i", str(SCORE_WAV),
            "-filter_complex",
            (
                "[0:a]asplit=2[orig_sc][orig_mix];"
                "[1:a]volume=0.22[music_raw];"
                "[music_raw][orig_sc]sidechaincompress=threshold=0.05:ratio=4:attack=80:release=450[music_duck];"
                "[orig_mix][music_duck]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
                "alimiter=limit=0.95[aout]"
            ),
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            str(FINAL_MUSIC),
            "-loglevel", "error",
        ],
        check=True,
    )

    print("[5/5] Syncing final MP4 & extracting 45 last_frame.jpg thumbnails into LiloStudio...")
    STUDIO_FINAL.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(FINAL_MUSIC, STUDIO_FINAL)
    for sc, p in resolved:
        cont_dir = STUDIO_EP2 / "scenes" / sc / "continuity"
        cont_dir.mkdir(parents=True, exist_ok=True)
        lf = cont_dir / "last_frame.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-sseof", "-0.1", "-i", str(p), "-update", "1", "-frames:v", "1", "-q:v", "3", str(lf), "-loglevel", "error"],
            check=True,
        )

    size_clean = FINAL_CLEAN.stat().st_size / (1024 * 1024)
    size_music = FINAL_MUSIC.stat().st_size / (1024 * 1024)
    print(f"\nCOMPLETE!")
    print(f"  Clean master: {FINAL_CLEAN} ({exact_dur/60:.2f} min, {size_clean:.2f} MB)")
    print(f"  Music master: {FINAL_MUSIC} ({exact_dur/60:.2f} min, {size_music:.2f} MB)")
    print(f"  LiloStudio synced: {STUDIO_FINAL}")


if __name__ == "__main__":
    main()
