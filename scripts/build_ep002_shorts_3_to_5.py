#!/usr/bin/env python3
"""
Build EP002 YouTube Shorts Parts 3, 4, and 5 (9:16, 1080x1920, 24fps, -14 LUFS)
matching the exact cinema framing, golden borders, typography, and fairytale score
of Short 1 & Short 2.
"""

import concurrent.futures
import pathlib
import re
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from add_xfade_and_music_lilo import generate_fairytale_score

CLIPS_DIR = pathlib.Path("/media/fatjon/0A326C2B326C1E47/Lilo_Wonder_Tales/EP002_Moon_Lantern/Clips_45")
OUT_DRIVE = pathlib.Path("/media/fatjon/0A326C2B326C1E47/Lilo_Wonder_Tales/EP002_Moon_Lantern/Shorts")
STUDIO_SHORTS = pathlib.Path("/home/fatjon/ai_fairstyle_engine/LiloStudio/projects/lilo-wonder-tales/episodes/EP002/shorts")
TMP_DIR = pathlib.Path("/home/fatjon/ai_fairstyle_engine/temp/ep002_shorts_3_5")

OUT_DRIVE.mkdir(parents=True, exist_ok=True)
STUDIO_SHORTS.mkdir(parents=True, exist_ok=True)
TMP_DIR.mkdir(parents=True, exist_ok=True)

TRANS_DUR = 0.5
TARGET_CLIP_LUFS = -18.0
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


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
    w, h = 1080, 1920
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 606, w, 610], fill=(255, 224, 112, 190))
    d.rectangle([0, 1310, w, 1314], fill=(255, 224, 112, 190))

    f_small = ImageFont.truetype(FONT_BOLD, 42)
    f_big = ImageFont.truetype(FONT_BOLD, 62)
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

    bd = ImageDraw.Draw(canvas)
    bb = bd.textbbox((0, 0), badge_text, font=f_badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    px0, px1 = (w - bw) // 2 - 36, (w + bw) // 2 + 36
    py0, py1 = 1440, 1440 + bh + 30
    bd.rounded_rectangle([px0, py0, px1, py1], radius=40, fill=(22, 34, 68, 215), outline=(255, 224, 112, 230), width=3)
    bd.text(((w - bw) // 2, py0 + 15 - bb[1]), badge_text, font=f_badge, fill=(255, 255, 255, 255))

    canvas.save(out_png)
    return out_png


def resolve_range(start_sc: int, end_sc: int) -> list[pathlib.Path]:
    paths = []
    for n in range(start_sc, end_sc + 1):
        hits = sorted(CLIPS_DIR.glob(f"SC{n:03d}_*.mp4"))
        if not hits:
            sys.exit(f"Missing clip SC{n:03d} in {CLIPS_DIR}")
        paths.append(hits[0])
    return paths


def build_short(tag: str, start_sc: int, end_sc: int, top_line2: str, part_label: str, out_filename: str) -> pathlib.Path:
    paths = resolve_range(start_sc, end_sc)
    print(f"\n=== Building {tag} (SC{start_sc:03d}-SC{end_sc:03d}, {len(paths)} clips) ===", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        lufs_list = list(ex.map(measure_lufs, paths))
    gains = [max(-10.0, min(15.0, TARGET_CLIP_LUFS - l)) for l in lufs_list]
    print(f"  LUFS: {min(lufs_list):.1f}..{max(lufs_list):.1f} | Gains: {min(gains):+.1f}..{max(gains):+.1f} dB", flush=True)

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
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            str(joined_16x9), "-loglevel", "error",
        ],
        check=True,
    )
    actual_dur = get_duration(joined_16x9)
    print(f"  Joined 16:9: {actual_dur:.2f}s", flush=True)

    score_wav = TMP_DIR / f"{tag}_score.wav"
    generate_fairytale_score(actual_dur, score_wav)

    overlay_png = make_overlay_png("LILO & THE MOON LANTERN", top_line2, f"{part_label}  •  Lilo's Wonder Tales", TMP_DIR / f"{tag}_overlay.png")
    out_mp4 = OUT_DRIVE / out_filename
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
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            str(out_mp4), "-loglevel", "error",
        ],
        check=True,
    )
    shutil.copy2(out_mp4, STUDIO_SHORTS / out_filename)
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"  DONE: {out_mp4} ({actual_dur:.2f}s | {size_mb:.2f} MB)", flush=True)
    return out_mp4


def main() -> None:
    build_short("ep002_short3", 19, 27, "THREE DROPS OF LIGHT", "Part 3", "EP002_Short3_Three_Drops_Of_Light_9x16.mp4")
    build_short("ep002_short4", 28, 36, "THE ANCIENT MOON TREE", "Part 4", "EP002_Short4_The_Ancient_Moon_Tree_9x16.mp4")
    build_short("ep002_short5", 37, 45, "A GENTLE GOODNIGHT", "Part 5", "EP002_Short5_A_Gentle_Goodnight_9x16.mp4")
    shutil.rmtree(TMP_DIR, ignore_errors=True)
    print("\nALL 3 EP002 SHORTS (PARTS 3, 4, 5) COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
