#!/usr/bin/env python3
"""
AI Production Engine - Local MVP (Albanian Fairytale)
Pipeline:
  1. Story + Voice AI (edge-tts Albanian neural voice)
  2. Character Face-Swap (FaceFusion headless on GPU/DirectML)
  3. Automatic Video Assembly (FFmpeg: swapped video + Albanian narration + optional bg audio)
"""

import argparse
import asyncio
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FACEFUSION_DIR = BASE_DIR / "facefusion"
VENV_PYTHON = BASE_DIR / "venv" / "Scripts" / "python.exe"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"

DEFAULT_SCRIPT = (
    "Një herë e një kohë, në një mbretëri magjike plot dritë dhe aventura, "
    "jetonte një hero i veçantë me emrin {EMRI}. "
    "Sot, {EMRI} po nis një udhëtim të paharrueshëm që do të sjellë gëzim në gjithë botën!"
)


async def generate_voice(text: str, voice: str, out_mp3: Path) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate="-5%")
    await communicate.save(str(out_mp3))


def run_face_swap(face_path: Path, video_path: Path, swapped_out: Path, enhance: bool) -> None:
    processors = ["face_swapper", "face_enhancer"] if enhance else ["face_swapper"]
    cmd = [
        str(VENV_PYTHON),
        str(FACEFUSION_DIR / "facefusion.py"),
        "headless-run",
        "-s",
        str(face_path),
        "-t",
        str(video_path),
        "-o",
        str(swapped_out),
        "--processors",
        *processors,
        "--face-detector-model",
        "many",
        "--face-detector-score",
        "0.2",
        "--face-landmarker-score",
        "0.2",
        "--face-selector-mode",
        "many",
        "--execution-providers",
        "directml",
        "--video-memory-strategy",
        "strict",
    ]
    print("[2/3] Duke ekzekutuar FaceFusion (Face-Swap)...")
    res = subprocess.run(cmd, cwd=str(FACEFUSION_DIR))
    if res.returncode != 0:
        raise RuntimeError(f"FaceFusion deshtoi me kodin {res.returncode}")


def assemble_video(
    video_in: Path,
    narration_mp3: Path,
    final_out: Path,
    keep_original_audio: bool,
    original_volume: float,
) -> None:
    print("[3/3] Duke montuar videon perfundimtare me FFmpeg...")
    if keep_original_audio:
        # Mix original video audio (lowered) with Albanian narration
        filter_complex = (
            f"[0:a]volume={original_volume}[orig];"
            f"[1:a]volume=1.0[narr];"
            f"[orig][narr]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_in),
            "-i",
            str(narration_mp3),
            "-filter_complex",
            filter_complex,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(final_out),
        ]
    else:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_in),
            "-i",
            str(narration_mp3),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(final_out),
        ]

    res = subprocess.run(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg deshtoi me kodin {res.returncode}")


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Fairytale Local Production Engine")
    parser.add_argument("--video", required=True, help="Rruga e videos baze (.mp4)")
    parser.add_argument("--face", required=True, help="Rruga e fotos se femijes (.jpg/.png)")
    parser.add_argument("--name", required=True, help="Emri i femijes (p.sh. Era)")
    parser.add_argument("--script", default=DEFAULT_SCRIPT, help="Teksti i perralles me {EMRI}")
    parser.add_argument(
        "--voice",
        default="sq-AL-AnilaNeural",
        choices=["sq-AL-AnilaNeural", "sq-AL-IlirNeural"],
        help="Zeri ne shqip",
    )
    parser.add_argument("--enhance", action="store_true", help="Aktivizo face_enhancer (me cilesor, pak me i ngadalte)")
    parser.add_argument("--keep-orig-audio", action="store_true", help="Mbaj audion origjinale te videos ne sfond (15%%)")
    parser.add_argument("--skip-swap", action="store_true", help="Kalo face-swap (vetem test zeri + montim)")
    parser.add_argument("--output", default=None, help="Skedari perfundimtar .mp4")
    args = parser.parse_args()

    video_path = Path(args.video).resolve()
    face_path = Path(args.face).resolve()
    if not video_path.exists():
        sys.exit(f"Gabim: Videoja nuk u gjet: {video_path}")
    if not args.skip_swap and not face_path.exists():
        sys.exit(f"Gabim: Fotoja nuk u gjet: {face_path}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    safe_name = "".join(c for c in args.name if c.isalnum() or c in ("-", "_")) or "femija"
    narration_mp3 = TEMP_DIR / f"narration_{safe_name}.mp3"
    swapped_mp4 = TEMP_DIR / f"swapped_{safe_name}.mp4"
    final_mp4 = Path(args.output).resolve() if args.output else (OUTPUT_DIR / f"perralla_{safe_name}.mp4")

    # 1. Story + Voice AI
    story_text = args.script.replace("{EMRI}", args.name)
    print(f"[1/3] Duke gjeneruar zerin ne shqip ({args.voice}) per: {args.name}...")
    asyncio.run(generate_voice(story_text, args.voice, narration_mp3))

    # 2. Face-Swap
    if args.skip_swap:
        print("[2/3] Face-Swap u anashkalua (--skip-swap).")
        video_for_assembly = video_path
    else:
        run_face_swap(face_path, video_path, swapped_mp4, enhance=args.enhance)
        video_for_assembly = swapped_mp4

    # 3. Assembly
    assemble_video(
        video_in=video_for_assembly,
        narration_mp3=narration_mp3,
        final_out=final_mp4,
        keep_original_audio=args.keep_orig_audio,
        original_volume=0.15,
    )

    print(f"\nGATI! Videoja u ruajt ne: {final_mp4}")


if __name__ == "__main__":
    main()
