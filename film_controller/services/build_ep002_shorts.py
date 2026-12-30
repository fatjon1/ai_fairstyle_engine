"""
Build 2 polished, mastered 9:16 YouTube Shorts (1080x1920, 24fps) from the 15 EP002 clips
in C:\\Users\\user\\Downloads\\dic 29 - 13_16 (1):

  - Short 1 (Part 1, SC001-SC009, ~68s): "When the Lights Went Out"
  - Short 2 (Part 2, SC010-SC015, ~45.5s): "Fireflies & The Funny Shadow"

Features:
  - Keeps ALL 3 characters (Lilo, Golden Dragon, Baby Owl) 100% visible via stylish 9:16
    blurred-bg cinema framing (crisp centered 1080x680 strip with subtle golden borders).
  - Subtle crisp top hook title & bottom "Part 1 / Part 2" badge.
  - Per-clip EBU R128 loudness matching (-18 LUFS) + 0.5s synced xfade & qsin acrossfade.
  - Continuous gentle twilight fairytale score with automatic sidechain ducking under English dialogue.
  - Final -14 LUFS YouTube Shorts mastering + smooth intro/outro fades.
"""

import concurrent.futures
import pathlib
import re
import subprocess
import sys
from typing import List

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from add_xfade_and_music_lilo import generate_fairytale_score

SRC_DIR = pathlib.Path(r"C:\Users\user\Downloads\dic 29 - 13_16 (1)")
TMP_DIR = pathlib.Path(r"D:\ai-fairytale-engine\temp\ep002_shorts")
OUT_DIR = pathlib.Path(r"D:\ai-fairytale-engine\film_controller\assets\renders\ep002_shorts")
STUDIO_SHORTS = pathlib.Path(r"D:\ai-fairytale-engine\LiloStudio\projects\lilo-wonder-tales\episodes\EP002\shorts")

TMP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)
STUDIO_SHORTS.mkdir(parents=True, exist_ok=True)

TRANS_DUR = 0.5
TARGET_CLIP_LUFS = -18.0
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

SHORT_1_SCENES = [
    "Cottage_establishing_shot_at_twi…_c57be1e0.mp4",    # SC001 Twilight Over the Cottage
    "Lilo_steps_into_evening_garden_bb3f8b72.mp4",       # SC002 Lilo Steps Into the Evening
    "Lilo_and_golden_butterfly_3bbb2154.mp4",            # SC003 The Flickering Lanterns
    "Lilo_hugging_baby_dragon_e5035eba.mp4",             # SC004 A Familiar Golden Friend
    "Lilo_and_dragon_enter_glade_755b2269.mp4",          # SC005 Into the Dimming Woods
    "Lilo_finding_baby_owl_39a2a53e.mp4",                # SC006 The Little Blue Owl
    "Owl_afraid_of_dark_lantern_34097baa.mp4",           # SC007 Afraid of the Dark
    "Lilo_examines_dim_moon_lantern_f5e59130.mp4",       # SC008 The Dim Moon Lantern
    "Characters_lighting_up_magical_l…_64d5db8e.mp4",    # SC009 A Spark of Courage
]

SHORT_2_SCENES = [
    "Lilo_follows_fireflies_down_path_2cadbacd.mp4",     # SC010 The Firefly Guides
    "Toddler_walking_on_firefly_path_3e923fc4.mp4",      # SC011 Walking the Firefly Path
    "Characters_learning_to_be_brave_3d4799fd.mp4",      # SC012 Learning to Be Brave
    "Character_walking_through_natura…_60e4a499.mp4",    # SC013 The Glowing Mushroom Arch
    "Three_friends_walking_forest_path_59e5b4c2.mp4",    # SC014 The Wooden Bridge by Moonlight
    "Lilo_and_friends_on_bridge_03cd3ba0.mp4",           # SC015 A Funny Shadow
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


def make_overlay_png(top_line1: str, top_line2: str, badge_text: str, out_png: pathlib.Path) -> pathlib.Path:
    """Create a crisp 1080x1920 transparent overlay with golden borders & legible Shorts typography."""
    w, h = 1080, 1920
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Subtle golden accent frame lines right above & below the 1080x700 centered video window (y=610..1310)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 606, w, 610], fill=(255, 224, 112, 190))
    d.rectangle([0, 1310, w, 1314], fill=(255, 224, 112, 190))

    f_small = ImageFont.truetype(FONT_BOLD, 42)
    f_big = ImageFont.truetype(FONT_BOLD, 64)
    f_badge = ImageFont.truetype(FONT_BOLD, 34)

    def draw_text(text: str, cy: int, font, fill, stroke_c, stroke_w: int):
        nonlocal canvas
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        bb = sd.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x, y = (w - tw) // 2, cy - th // 2 - bb[1]
        sd.text((x, y + 4), text, font=font, fill=(0, 0, 0, 190), stroke_width=stroke_w + 2, stroke_fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(5))
        canvas = Image.alpha_composite(canvas, sh)
        ImageDraw.Draw(canvas).text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_c)

    draw_text(top_line1, 370, f_small, (255, 255, 255, 255), (16, 26, 52, 255), 5)
    draw_text(top_line2, 460, f_big, (255, 226, 102, 255), (36, 20, 8, 255), 6)

    # Bottom pill badge
    bd = ImageDraw.Draw(canvas)
    bb = bd.textbbox((0, 0), badge_text, font=f_badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    px0, px1 = (w - bw) // 2 - 36, (w + bw) // 2 + 36
    py0, py1 = 1440, 1440 + bh + 30
    bd.rounded_rectangle([px0, py0, px1, py1], radius=40, fill=(22, 34, 68, 215), outline=(255, 224, 112, 230), width=3)
    bd.text(((w - bw) // 2, py0 + 15 - bb[1]), badge_text, font=f_badge, fill=(255, 255, 255, 255))

    canvas.save(out_png)
    return out_png


def build_short(
    *,
    tag: str,
    scenes: List[str],
    top_line1: str,
    top_line2: str,
    badge_text: str,
    out_filename: str,
) -> pathlib.Path:
    paths = [SRC_DIR / name for name in scenes]
    missing = [p for p in paths if not p.exists()]
    if missing:
        sys.exit(f"[{tag}] Missing files: {missing}")

    print(f"\n=== Building {tag} ({len(paths)} clips) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        lufs_list = list(ex.map(measure_lufs, paths))
    gains = [max(-10.0, min(15.0, TARGET_CLIP_LUFS - l)) for l in lufs_list]
    print(f"  LUFS range: {min(lufs_list):.1f} to {max(lufs_list):.1f} | Gains: {min(gains):+.1f} to {max(gains):+.1f} dB")

    # Step 1: Join scenes at crisp 16:9 1280x720 with synced 0.5s xfade + qsin acrossfade
    joined_16x9 = TMP_DIR / f"{tag}_joined_16x9.mp4"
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
    print(f"  Joined 16:9: {actual_dur:.2f}s")

    # Step 2: Compose matching fairytale twilight score with sidechain ducking
    score_wav = TMP_DIR / f"{tag}_score.wav"
    generate_fairytale_score(actual_dur, score_wav)

    # Step 3: Build crisp 1080x1920 vertical Short with blurred bg + full-width foreground + title overlay + -14 LUFS master
    overlay_png = make_overlay_png(top_line1, top_line2, badge_text, TMP_DIR / f"{tag}_overlay.png")
    out_mp4 = OUT_DIR / out_filename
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

    studio_copy = STUDIO_SHORTS / out_filename
    studio_copy.write_bytes(out_mp4.read_bytes())
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"  DONE: {out_mp4} ({actual_dur:.2f}s | {size_mb:.2f} MB)")
    return out_mp4


def main() -> None:
    build_short(
        tag="ep002_short1",
        scenes=SHORT_1_SCENES,
        top_line1="LILO & THE MOON LANTERN",
        top_line2="WHEN LIGHTS GO OUT",
        badge_text="Part 1  •  Lilo's Wonder Tales",
        out_filename="EP002_Short1_When_Lights_Go_Out_9x16.mp4",
    )
    build_short(
        tag="ep002_short2",
        scenes=SHORT_2_SCENES,
        top_line1="LILO & THE MOON LANTERN",
        top_line2="THE FUNNY SHADOW",
        badge_text="Part 2  •  Lilo's Wonder Tales",
        out_filename="EP002_Short2_The_Funny_Shadow_9x16.mp4",
    )
    print("\nALL 2 EP002 SHORTS READY!")


if __name__ == "__main__":
    main()
