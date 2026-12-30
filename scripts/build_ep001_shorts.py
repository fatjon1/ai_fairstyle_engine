"""
Build 5 polished, high-retention 9:16 YouTube Shorts (1080x1920, 24fps, -14 LUFS)
from the updated EP001 ('Lilo and the Secret of the Enchanted Forest') clips!

One cohesive mini-story Short per Act (~45-53s each) — ideal for driving viewers
to the full 5:34 movie (https://youtu.be/zHPJwB-UdlQ).
"""

import concurrent.futures
import pathlib
import re
import subprocess
import sys
from typing import List

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from add_xfade_and_music_lilo import generate_fairytale_score
from build_ep002_shorts import (
    SRC_DIR,
    TRANS_DUR,
    TARGET_CLIP_LUFS,
    get_duration,
    make_overlay_png,
    measure_lufs,
)

# Import the exact updated 45-scene EP001 list from rebuild_ep001_v2.py
from rebuild_ep001_v2 import SCENES as EP001_SCENES

TMP_DIR = pathlib.Path(r"D:\ai-fairytale-engine\temp\ep001_shorts")
OUT_DIR = pathlib.Path(r"D:\ai-fairytale-engine\film_controller\assets\renders\ep001_shorts")
STUDIO_SHORTS = pathlib.Path(r"D:\ai-fairytale-engine\LiloStudio\projects\lilo-wonder-tales\episodes\EP001\shorts")

TMP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)
STUDIO_SHORTS.mkdir(parents=True, exist_ok=True)

SHORTS_PLAN = [
    {
        "tag": "ep001_short1",
        "scene_nums": [3, 4, 7, 8, 9, 10],
        "top_line1": "LILO & THE ENCHANTED FOREST",
        "top_line2": "MEETING A BABY DRAGON",
        "badge_text": "Part 1/5  •  Full Movie on Channel",
        "out_filename": "EP001_Short1_Meeting_Baby_Dragon_9x16.mp4",
    },
    {
        "tag": "ep001_short2",
        "scene_nums": [11, 12, 13, 14, 15, 18],
        "top_line1": "LILO & THE ENCHANTED FOREST",
        "top_line2": "THE MAGIC BRIDGE",
        "badge_text": "Part 2/5  •  Full Movie on Channel",
        "out_filename": "EP001_Short2_The_Magic_Bridge_9x16.mp4",
    },
    {
        "tag": "ep001_short3",
        "scene_nums": [19, 21, 23, 24, 25, 26, 27],
        "top_line1": "LILO & THE ENCHANTED FOREST",
        "top_line2": "THE SECRET DOOR PUZZLE",
        "badge_text": "Part 3/5  •  Full Movie on Channel",
        "out_filename": "EP001_Short3_Secret_Door_Puzzle_9x16.mp4",
    },
    {
        "tag": "ep001_short4",
        "scene_nums": [28, 29, 30, 31, 32, 33, 34],
        "top_line1": "LILO & THE ENCHANTED FOREST",
        "top_line2": "THE LOST GOLDEN STAR",
        "badge_text": "Part 4/5  •  Full Movie on Channel",
        "out_filename": "EP001_Short4_Lost_Golden_Star_9x16.mp4",
    },
    {
        "tag": "ep001_short5",
        "scene_nums": [37, 38, 39, 40, 43, 44, 45],
        "top_line1": "LILO & THE ENCHANTED FOREST",
        "top_line2": "THE FLOWER CROWN",
        "badge_text": "Part 5/5  •  Full Movie on Channel",
        "out_filename": "EP001_Short5_The_Flower_Crown_9x16.mp4",
    },
]


def render_short(plan: dict) -> pathlib.Path:
    tag = plan["tag"]
    paths: List[pathlib.Path] = [SRC_DIR / EP001_SCENES[n - 1] for n in plan["scene_nums"]]
    for p in paths:
        if not p.exists():
            sys.exit(f"[{tag}] Missing clip: {p}")

    print(f"\n=== Building {tag} (scenes {plan['scene_nums']}) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        lufs_list = list(ex.map(measure_lufs, paths))
    gains = [max(-10.0, min(15.0, TARGET_CLIP_LUFS - l)) for l in lufs_list]

    joined_16x9 = TMP_DIR / f"{tag}_joined.mp4"
    durs = [get_duration(p) for p in paths]
    inputs = []
    for p in paths:
        inputs.extend(["-i", str(p)])

    filters = []
    for i in range(len(paths)):
        filters.append(f"[{i}:v]settb=AVTB,fps=24,scale=1280:720:flags=lanczos,format=yuv420p[v{i}]")
        filters.append(
            f"[{i}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS,"
            f"highpass=f=35,volume={gains[i]:+.2f}dB,alimiter=limit=-1.5dB:attack=5:release=50[a{i}]"
        )

    cur_v, cur_a, cur_dur = "v0", "a0", durs[0]
    for i in range(1, len(paths)):
        offset = max(0.0, cur_dur - TRANS_DUR)
        nv, na = f"vx{i}", f"ax{i}"
        filters.append(f"[{cur_v}][v{i}]xfade=transition=fade:duration={TRANS_DUR:.3f}:offset={offset:.3f}[{nv}]")
        filters.append(f"[{cur_a}][a{i}]acrossfade=d={TRANS_DUR:.3f}:c1=qsin:c2=qsin[{na}]")
        cur_v, cur_a = nv, na
        cur_dur = cur_dur + durs[i] - TRANS_DUR

    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", ";".join(filters),
            "-map", f"[{cur_v}]", "-map", f"[{cur_a}]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            str(joined_16x9),
            "-loglevel", "error",
        ],
        check=True,
    )
    actual_dur = get_duration(joined_16x9)

    score_wav = TMP_DIR / f"{tag}_score.wav"
    generate_fairytale_score(actual_dur, score_wav)

    overlay_png = make_overlay_png(
        plan["top_line1"], plan["top_line2"], plan["badge_text"], TMP_DIR / f"{tag}_overlay.png"
    )
    out_mp4 = OUT_DIR / plan["out_filename"]
    fade_out_st = max(0.0, actual_dur - 1.0)

    fc = (
        f"[0:v]split=2[bgsrc][fgsrc];"
        f"[bgsrc]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"gblur=sigma=28,eq=brightness=-0.16:saturation=1.12[bg];"
        f"[fgsrc]scale=1244:700:flags=lanczos,crop=1080:700:(iw-1080)/2:0[fg];"
        f"[bg][fg]overlay=0:610[comp];"
        f"[comp][2:v]overlay=0:0,fade=t=in:st=0:d=0.5,fade=t=out:st={fade_out_st:.2f}:d=1.0[vout];"
        f"[0:a]asplit=2[orig_sc][orig_mix];"
        f"[1:a]volume=0.22[mraw];"
        f"[mraw][orig_sc]sidechaincompress=threshold=0.05:ratio=4:attack=80:release=420[mduck];"
        f"[orig_mix][mduck]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_st:.2f}:d=1.0,"
        f"loudnorm=I=-14:TP=-1.2:LRA=9[aout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(joined_16x9),
            "-i", str(score_wav),
            "-i", str(overlay_png),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            str(out_mp4),
            "-loglevel", "error",
        ],
        check=True,
    )

    (STUDIO_SHORTS / plan["out_filename"]).write_bytes(out_mp4.read_bytes())
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"  DONE: {out_mp4.name} ({actual_dur:.2f}s | {size_mb:.2f} MB)")
    return out_mp4


def main() -> None:
    for plan in SHORTS_PLAN:
        render_short(plan)
    print("\nALL 5 EP001 SHORTS READY!")


if __name__ == "__main__":
    main()
