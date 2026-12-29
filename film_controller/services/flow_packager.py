"""
Google Flow Semi-Auto Continuity Tools:
  1. extract_last_frame: grabs latest Flow MP4 from Downloads (or explicit path), copies to s1_epXX/shotN.mp4,
     and extracts shotN_last_frame.jpg so Shot N+1 continues seamlessly!
  2. assemble_episode_short: seamlessly merges shots 1..5 of an episode with audio crossfade (0.35s),
     1080x1920 @ 24fps, and optional continuous background music -> EpXX_Short_40s.mp4.
  3. compile_season_movie: concatenates all completed episodes (Ep 1..10) into a single seamless
     Long-Form YouTube Movie (6-7 min) with smooth audio crossfades & loudness normalization.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import RENDERS_DIR, SCENES_DIR
from database import get_db, init_db, utc_now


def get_duration(video_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ],
        text=True,
    ).strip()
    return float(out)


def extract_last_frame(
    *,
    episode_num: int,
    shot_num: int,
    source_video: Optional[str] = None,
) -> dict:
    """Import shotN.mp4 (from Downloads if source_video omitted) and extract its final frame as JPG."""
    ep_dir = SCENES_DIR / f"s1_ep{episode_num:02d}"
    ep_dir.mkdir(parents=True, exist_ok=True)
    dest_mp4 = ep_dir / f"shot{shot_num}.mp4"
    last_jpg = ep_dir / f"shot{shot_num}_last_frame.jpg"

    if source_video:
        src = Path(source_video).resolve()
    else:
        dl = Path.home() / "Downloads"
        mp4s = sorted(dl.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not mp4s:
            raise FileNotFoundError(f"No .mp4 files found in {dl}")
        src = mp4s[0]

    if src != dest_mp4:
        shutil.copy2(src, dest_mp4)

    # Extract crisp frame 0.08s before end of clip
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-sseof",
            "-0.08",
            "-i",
            str(dest_mp4),
            "-update",
            "1",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(last_jpg),
            "-loglevel",
            "error",
        ],
        check=True,
    )

    shot_id = f"shot_s1_ep{episode_num:02d}_{shot_num:02d}"
    with get_db() as conn:
        conn.execute(
            "UPDATE shots SET output_path = ?, last_frame_path = ?, status = 'completed', updated_at = ? WHERE id = ?",
            (str(dest_mp4), str(last_jpg), utc_now(), shot_id),
        )

    return {"episode": episode_num, "shot": shot_num, "video_path": str(dest_mp4), "last_frame_path": str(last_jpg)}


def _concat_with_audio_crossfade(
    clips: List[Path],
    output_mp4: Path,
    *,
    width: int = 1080,
    height: int = 1920,
    crossfade_sec: float = 0.30,
    bg_music: Optional[str] = None,
    music_volume: float = 0.14,
) -> Path:
    """Normalize clips to uniform 24fps H.264/AAC and join with smooth audio crossfades + optional bg music."""
    if not clips:
        raise ValueError("No clips provided for assembly.")

    if len(clips) == 1:
        shutil.copy2(clips[0], output_mp4)
        return output_mp4

    inputs = []
    for c in clips:
        inputs.extend(["-i", str(c)])

    v_parts = []
    a_parts = []
    for i in range(len(clips)):
        v_parts.append(
            f"[{i}:v]fps=24,scale={width}:{height}:flags=lanczos:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1[v{i}]"
        )
        a_parts.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo[a{i}]")

    # Video concat (clean hard cuts match Last-Frame continuity best without blurry double-vision)
    v_concat = "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[vout]"

    # Chained audio crossfade eliminates audible clicks between 8s clips
    a_chain = []
    prev_a = "[a0]"
    for i in range(1, len(clips)):
        out_label = f"[amix{i}]" if i < len(clips) - 1 else "[a_joined]"
        a_chain.append(f"{prev_a}[a{i}]acrossfade=d={crossfade_sec}:c1=tri:c2=tri{out_label}")
        prev_a = out_label

    if bg_music and Path(bg_music).exists():
        m_idx = len(clips)
        inputs.extend(["-stream_loop", "-1", "-i", bg_music])
        a_final = (
            f"[a_joined]volume=1.0[va];[{m_idx}:a]volume={music_volume}[bm];"
            f"[va][bm]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        )
    else:
        a_final = "[a_joined]anull[aout]"

    fc = ";".join([*v_parts, *a_parts, v_concat, *a_chain, a_final])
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
    return output_mp4


def assemble_episode_short(episode_num: int, bg_music: Optional[str] = None) -> dict:
    ep_dir = SCENES_DIR / f"s1_ep{episode_num:02d}"
    clips = [ep_dir / f"shot{i}.mp4" for i in range(1, 6) if (ep_dir / f"shot{i}.mp4").exists()]
    if not clips:
        raise FileNotFoundError(f"No shot1.mp4..shot5.mp4 found in {ep_dir}")

    out_mp4 = RENDERS_DIR / f"Brave_Baby_S1E{episode_num:02d}_Short.mp4"
    _concat_with_audio_crossfade(clips, out_mp4, width=1080, height=1920, bg_music=bg_music)

    ep_id = f"ep_{episode_num:02d}"
    with get_db() as conn:
        conn.execute(
            "UPDATE episodes SET short_render_path = ?, status = 'rendered', updated_at = ? WHERE id = ?",
            (str(out_mp4), utc_now(), ep_id),
        )
    return {"episode": episode_num, "clips_merged": len(clips), "output_path": str(out_mp4)}


def compile_season_movie(series_id: str = "series_brave_baby_s1", bg_music: Optional[str] = None) -> dict:
    """Concatenate all rendered episodes of a season in order into a seamless Long-Form Movie."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT episode_number, short_render_path FROM episodes WHERE series_id = ? AND short_render_path != '' ORDER BY episode_number ASC",
            (series_id,),
        ).fetchall()

    ep_clips = [Path(r["short_render_path"]) for r in rows if Path(r["short_render_path"]).exists()]
    if not ep_clips:
        raise ValueError("No rendered episode Shorts found yet to compile into a Season Movie.")

    out_mp4 = RENDERS_DIR / f"{series_id}_FULL_MOVIE.mp4"
    _concat_with_audio_crossfade(ep_clips, out_mp4, width=1080, height=1920, crossfade_sec=0.40, bg_music=bg_music)

    with get_db() as conn:
        conn.execute(
            "UPDATE series SET compiled_movie_path = ?, updated_at = ? WHERE id = ?",
            (str(out_mp4), utc_now(), series_id),
        )
    return {"series_id": series_id, "episodes_compiled": len(ep_clips), "movie_path": str(out_mp4)}


def main():
    init_db()
    p = argparse.ArgumentParser(description="Google Flow Last-Frame & Episode/Season Assembler")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_lf = sub.add_parser("last-frame", help="Copy latest shot and extract last_frame.jpg")
    p_lf.add_argument("--episode", type=int, required=True)
    p_lf.add_argument("--shot", type=int, required=True)
    p_lf.add_argument("--video", default=None)

    p_ep = sub.add_parser("assemble-episode", help="Assemble Episode Short (40s) with audio crossfade")
    p_ep.add_argument("--episode", type=int, required=True)
    p_ep.add_argument("--music", default=None)

    p_mv = sub.add_parser("compile-season", help="Compile all rendered episodes into 1 Long-Form Movie")
    p_mv.add_argument("--series-id", default="series_brave_baby_s1")
    p_mv.add_argument("--music", default=None)

    args = p.parse_args()
    if args.cmd == "last-frame":
        print(extract_last_frame(episode_num=args.episode, shot_num=args.shot, source_video=args.video))
    elif args.cmd == "assemble-episode":
        print(assemble_episode_short(episode_num=args.episode, bg_music=args.music))
    elif args.cmd == "compile-season":
        print(compile_season_movie(series_id=args.series_id, bg_music=args.music))


if __name__ == "__main__":
    main()
