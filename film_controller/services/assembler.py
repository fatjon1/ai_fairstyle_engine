"""Local FFmpeg Post-Production Assembler (concat, camera motion, voiceover, music, subtitles, aspect ratio)."""

import asyncio
import subprocess
from pathlib import Path
from typing import List, Optional

from config import RENDERS_DIR
from database import get_db, utc_now


def render_static_image_camera_motion(
    *,
    image_path: str,
    output_path: str,
    duration_sec: int = 5,
    aspect_ratio: str = "16:9",
) -> str:
    """Create a smooth local Ken Burns zoom-in clip from a static image (or color canvas if missing)."""
    width, height = (1280, 720) if aspect_ratio == "16:9" else (720, 1280)
    fps = 24
    total_frames = duration_sec * fps

    if image_path and Path(image_path).exists():
        cmd = [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            image_path,
            "-f",
            "lavfi",
            "-i",
            f"anullsrc=r=44100:cl=stereo:d={duration_sec}",
            "-vf",
            (
                f"scale={width*2}:{height*2}:force_original_aspect_ratio=increase,"
                f"crop={width*2}:{height*2},"
                f"zoompan=z='min(zoom+0.0012,1.15)':d={total_frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={width}x{height}:fps={fps}"
            ),
            "-t",
            str(duration_sec),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-shortest",
            output_path,
        ]
    else:
        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x0f172a:s={width}x{height}:d={duration_sec}:r={fps}",
            "-f",
            "lavfi",
            "-i",
            f"anullsrc=r=44100:cl=stereo:d={duration_sec}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-shortest",
            output_path,
        ]

    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_path


async def _generate_voiceover_mp3(text: str, voice_name: str, out_mp3: Path) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice_name, rate="-4%")
    await comm.save(str(out_mp3))


async def assemble_film(
    *,
    film_id: str,
    voiceover_text: str = "",
    voice_name: str = "en-US-AvaNeural",
    music_path: str = "",
    music_volume: float = 0.20,
    subtitles_srt: str = "",
    target_aspect_ratio: str = "16:9",
    output_filename: str = "",
) -> str:
    """Concatenate all completed shots of a film, normalize aspect/color, mix voiceover & music, and burn subtitles."""
    with get_db() as conn:
        shots = conn.execute(
            """
            SELECT sh.output_path, s.scene_number, sh.shot_number
            FROM shots sh
            JOIN scenes s ON s.id = sh.scene_id
            WHERE sh.film_id = ? AND sh.status = 'completed' AND sh.output_path != ''
            ORDER BY s.scene_number ASC, sh.shot_number ASC
            """,
            (film_id,),
        ).fetchall()

    clip_paths: List[Path] = [Path(r["output_path"]) for r in shots if Path(r["output_path"]).exists()]
    if not clip_paths:
        raise ValueError(f"No completed shot video files found for film {film_id}.")

    work_dir = RENDERS_DIR / film_id
    work_dir.mkdir(parents=True, exist_ok=True)
    w, h = (1280, 720) if target_aspect_ratio == "16:9" else (720, 1280)

    # Normalize every clip to uniform codec/fps/size/audio before concat
    norm_paths: List[Path] = []
    for idx, cp in enumerate(clip_paths):
        np_out = work_dir / f"norm_{idx:03d}.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(cp),
                "-vf",
                f"fps=24,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},eq=contrast=1.03:saturation=1.05",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-ar",
                "44100",
                "-ac",
                "2",
                str(np_out),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        norm_paths.append(np_out)

    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_paths), encoding="utf-8")

    merged_mp4 = work_dir / "merged_base.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            str(merged_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    final_name = output_filename or f"{film_id}_final.mp4"
    final_mp4 = RENDERS_DIR / final_name

    # Optional voiceover + music mixing
    inputs = ["-i", str(merged_mp4)]
    audio_filters = ["[0:a]volume=0.8[a0]"]
    mix_labels = ["[a0]"]
    next_idx = 1

    if voiceover_text.strip():
        vo_mp3 = work_dir / "voiceover.mp3"
        await _generate_voiceover_mp3(voiceover_text.strip(), voice_name, vo_mp3)
        inputs.extend(["-i", str(vo_mp3)])
        audio_filters.append(f"[{next_idx}:a]volume=1.0[a{next_idx}]")
        mix_labels.append(f"[a{next_idx}]")
        next_idx += 1

    if music_path and Path(music_path).exists():
        inputs.extend(["-stream_loop", "-1", "-i", music_path])
        audio_filters.append(f"[{next_idx}:a]volume={music_volume}[a{next_idx}]")
        mix_labels.append(f"[a{next_idx}]")
        next_idx += 1

    vf_args = []
    if subtitles_srt and Path(subtitles_srt).exists():
        srt_escaped = Path(subtitles_srt).resolve().as_posix().replace(":", "\\:")
        vf_args = ["-vf", f"subtitles='{srt_escaped}'"]

    if len(mix_labels) > 1:
        fc = ";".join(audio_filters) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first[aout]"
        cmd = [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex",
            fc,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            *vf_args,
            "-c:v",
            "libx264" if vf_args else "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(final_mp4),
        ]
    else:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(merged_mp4),
            *vf_args,
            "-c:v",
            "libx264" if vf_args else "copy",
            "-c:a",
            "copy",
            str(final_mp4),
        ]

    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    with get_db() as conn:
        conn.execute(
            "UPDATE films SET final_render_path = ?, status = 'rendered', updated_at = ? WHERE id = ?",
            (str(final_mp4), utc_now(), film_id),
        )
    return str(final_mp4)
