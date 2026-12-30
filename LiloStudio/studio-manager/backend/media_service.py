"""FFmpeg media utilities for Lilo Studio Manager.

Handles video probing, EBU R128 loudness measurement, last-frame continuity
extraction, balanced 16:9 episode assembly, and 9:16 Shorts export.
"""

import concurrent.futures
import json
import pathlib
import re
import subprocess
from typing import Any

TARGET_CLIP_LUFS = -18.0
MAX_BOOST_DB = 15.0
MIN_CUT_DB = -10.0


def probe_video(path: pathlib.Path) -> dict[str, Any]:
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate",
        "-of", "json",
        str(path),
    ])
    info = json.loads(out)
    dur = float(info["format"].get("duration", 0.0))
    size = int(info["format"].get("size", 0))
    v = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    width = int(v[0].get("width", 1280)) if v else 1280
    height = int(v[0].get("height", 720)) if v else 720
    fps = 24.0
    if v and v[0].get("r_frame_rate"):
        num, den = v[0]["r_frame_rate"].split("/")
        if float(den) > 0:
            fps = round(float(num) / float(den), 2)
    return {
        "duration_seconds": round(dur, 3),
        "file_size_bytes": size,
        "width": width,
        "height": height,
        "fps": fps,
    }


def measure_lufs(path: pathlib.Path) -> float:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True,
    )
    matches = re.findall(r"I:\s+(-?\d+\.\d+)\s+LUFS", res.stderr)
    return float(matches[-1]) if matches else TARGET_CLIP_LUFS


def extract_last_frame(video_path: pathlib.Path, out_jpg: pathlib.Path) -> pathlib.Path:
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-sseof", "-0.12", "-i", str(video_path),
            "-update", "1", "-frames:v", "1", "-q:v", "2", str(out_jpg),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    return out_jpg


def _merge_batch(
    inputs: list[pathlib.Path],
    output: pathlib.Path,
    gains_db: list[float] | None,
    trans_dur: float,
    is_final: bool,
    vertical_9x16: bool = False,
) -> float:
    durations = [probe_video(p)["duration_seconds"] for p in inputs]
    cmd = ["ffmpeg", "-y"]
    for p in inputs:
        cmd.extend(["-i", str(p)])

    filters = []
    for i in range(len(inputs)):
        if vertical_9x16:
            v_chain = "settb=AVTB,fps=24,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p"
        else:
            v_chain = "settb=AVTB,fps=24,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p"
        filters.append(f"[{i}:v]{v_chain}[v{i}]")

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
        fade_in = min(1.0, cur_dur / 6.0)
        fade_out = min(1.5, cur_dur / 5.0)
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
        crf = "18"
        preset = "fast"
        a_bitrate = "192k"
    else:
        v_map, a_map = f"[{cur_v}]", f"[{cur_a}]"
        crf = "14"
        preset = "veryfast"
        a_bitrate = "256k"

    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", v_map,
        "-map", a_map,
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", crf,
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", a_bitrate,
        "-ar", "48000",
        "-ac", "2",
        "-movflags", "+faststart",
        str(output),
    ])
    subprocess.run(cmd, check=True)
    return cur_dur


def assemble_clips_balanced(
    clip_paths: list[pathlib.Path],
    output_path: pathlib.Path,
    tmp_dir: pathlib.Path,
    trans_dur: float = 0.6,
    vertical_9x16: bool = False,
) -> dict[str, Any]:
    if not clip_paths:
        raise ValueError("No clips provided for assembly.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        lufs_list = list(ex.map(measure_lufs, clip_paths))

    gains = [
        max(MIN_CUT_DB, min(MAX_BOOST_DB, TARGET_CLIP_LUFS - lufs))
        for lufs in lufs_list
    ]

    if len(clip_paths) <= 10:
        _merge_batch(clip_paths, output_path, gains, trans_dur, is_final=True, vertical_9x16=vertical_9x16)
    else:
        chunk_size = 9
        chunks = []
        for idx in range(0, len(clip_paths), chunk_size):
            group = clip_paths[idx:idx + chunk_size]
            group_gains = gains[idx:idx + chunk_size]
            chunk_file = tmp_dir / f"chunk_{idx // chunk_size + 1:02d}.mp4"
            _merge_batch(group, chunk_file, group_gains, trans_dur, is_final=False, vertical_9x16=vertical_9x16)
            chunks.append(chunk_file)
        _merge_batch(chunks, output_path, None, trans_dur, is_final=True, vertical_9x16=vertical_9x16)
        for c in chunks:
            c.unlink(missing_ok=True)

    meta = probe_video(output_path)
    meta["lufs"] = round(measure_lufs(output_path), 1)
    return meta
