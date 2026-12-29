"""
Assemble 16:9 YouTube Kids Song Videos (Veo 3.1 clips + Clean Song MP3 + Natural SFX).

Usage:
  python services/assemble_music_video.py \
      --clips-dir assets/scenes/farm_ep1 \
      --song assets/scenes/farm_ep1/song.mp3 \
      --out assets/renders/Sunny_Farm_Song_16x9.mp4
"""

import argparse
import subprocess
from pathlib import Path
from typing import List


def assemble_kids_music_video(
    *,
    clips: List[Path],
    song_path: Path,
    output_mp4: Path,
    sfx_volume: float = 0.35,
    song_volume: float = 1.0,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    if not clips:
        raise ValueError("No video clips found to assemble.")
    if not song_path.exists():
        raise FileNotFoundError(f"Song file not found: {song_path}")

    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    inputs = []
    for c in clips:
        inputs.extend(["-i", str(c)])
    song_idx = len(clips)
    inputs.extend(["-i", str(song_path)])

    v_parts = []
    a_parts = []
    for i in range(len(clips)):
        v_parts.append(
            f"[{i}:v]fps=24,scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1[v{i}]"
        )
        a_parts.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo[a{i}]")

    if len(clips) == 1:
        v_join = "[v0]null[vout]"
        a_join = "[a0]anull[sfx_raw]"
    else:
        v_join = "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[vout]"
        a_chain = []
        prev = "[a0]"
        for i in range(1, len(clips)):
            lbl = f"[am{i}]" if i < len(clips) - 1 else "[sfx_raw]"
            a_chain.append(f"{prev}[a{i}]acrossfade=d=0.25:c1=tri:c2=tri{lbl}")
            prev = lbl
        a_join = ";".join(a_chain)

    a_mix = (
        f"[sfx_raw]volume={sfx_volume}[sfx];"
        f"[{song_idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={song_volume}[song];"
        f"[sfx][song]amix=inputs=2:duration=first:dropout_transition=2[aout]"
    )

    fc = ";".join([*v_parts, *a_parts, v_join, a_join, a_mix])
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex",
            fc,
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "17",
            "-preset",
            "medium",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(output_mp4),
            "-loglevel",
            "error",
        ],
        check=True,
    )
    print(f"GATI! Videoja 16:9 (1920x1080) u ruajt ne: {output_mp4}")
    return output_mp4


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--clips-dir", required=True, help="Folder containing shot1.mp4, shot2.mp4, ...")
    p.add_argument("--song", required=True, help="Clean kids song .mp3/.wav")
    p.add_argument("--out", required=True, help="Final 1920x1080 output .mp4")
    p.add_argument("--sfx-volume", type=float, default=0.35)
    args = p.parse_args()

    cdir = Path(args.clips_dir)
    clips = sorted(cdir.glob("shot*.mp4"))
    if not clips:
        clips = sorted(cdir.glob("*.mp4"))
    assemble_kids_music_video(
        clips=clips,
        song_path=Path(args.song),
        output_mp4=Path(args.out),
        sfx_volume=args.sfx_volume,
    )


if __name__ == "__main__":
    main()
