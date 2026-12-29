"""
Personalized 6-Minute Fairytale Order Assembler + Printable QR Gift Card Generator.

Combines:
  - 30 fixed TEMPLATE clips (templates/princesha_akullit_6min/template_clips/tpl_XX.mp4)
  - 15 PERSONALIZED child clips (orders/<order_id>/child_clips/child_XX.mp4)
  - Albanian narration per shot (replacing {EMRI} with child's name via edge-tts)
  - Optional continuous magical fairy-tale background music
  - Printable HTML/QR Gift Card for Cash-on-Delivery envelopes!
"""

import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from services.gemini_tts import synthesize_gemini_tts


async def _tts(text: str, voice: str, out_mp3: Path, engine: str = "gemini") -> None:
    if engine == "gemini":
        synthesize_gemini_tts(text=text, out_mp3=out_mp3, voice_name=voice)
        return
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice, rate="-6%")
    await comm.save(str(out_mp3))


def create_qr_gift_card_html(child_name: str, movie_title: str, video_url: str, out_html: Path) -> None:
    """Create a clean printable A6 gift card HTML with an embedded QR code."""
    qr_img_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={video_url}"
    html = f"""<!DOCTYPE html>
<html lang="sq"><head><meta charset="UTF-8"><title>Dhuratë për {child_name}</title>
<style>
  body {{ font-family: Georgia, serif; background: #0f172a; display: flex; justify-content: center; padding: 30px; }}
  .card {{ width: 420px; background: linear-gradient(135deg, #1e3a8a, #0f172a); color: #f8fafc;
           border: 3px solid #fbbf24; border-radius: 18px; padding: 32px; text-align: center; }}
  h1 {{ color: #fde68a; margin: 0 0 8px; font-size: 1.6rem; }}
  p {{ color: #cbd5e1; font-size: 0.95rem; line-height: 1.5; }}
  .qr {{ background: #fff; padding: 12px; border-radius: 12px; display: inline-block; margin: 18px 0; }}
  .small {{ font-size: 0.78rem; color: #94a3b8; }}
</style></head>
<body><div class="card">
  <h1>✨ {movie_title} ✨</h1>
  <p>Një përrallë magjike e krijuar posaçërisht për<br><strong style="color:#fff;font-size:1.25rem;">{child_name}</strong></p>
  <div class="qr"><img src="{qr_img_url}" width="200" height="200" alt="QR Code"/></div>
  <p>Skano kodin QR me kamerën e telefonit për ta parë dhe shkarkuar filmin!</p>
  <div class="small">{video_url}</div>
</div></body></html>"""
    out_html.write_text(html, encoding="utf-8")


async def assemble_order(
    *,
    master_json: Path,
    template_dir: Path,
    child_dir: Path,
    child_name: str,
    out_dir: Path,
    voice: str = "Aoede",
    tts_engine: str = "gemini",
    bg_music: Optional[Path] = None,
    video_share_url: str = "https://example.com/watch/demo",
) -> Path:
    data = json.loads(master_json.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = out_dir / "work"
    work_dir.mkdir(exist_ok=True)

    ready_segments = []
    for sh in data["shots"]:
        num = sh["shot_number"]
        fname = sh["clip_filename"]
        clip_path = (template_dir / fname) if sh["slot_type"] == "TEMPLATE" else (child_dir / fname)
        if not clip_path.exists():
            raise FileNotFoundError(f"Mungon klipi per Shot {num:02d} ({sh['slot_type']}): {clip_path}")

        narr_text = sh["narration_sq"].replace("{EMRI}", child_name)
        narr_mp3 = work_dir / f"narr_{num:02d}.mp3"
        await _tts(narr_text, voice, narr_mp3, engine=tts_engine)

        seg_out = work_dir / f"seg_{num:02d}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(clip_path),
                "-i", str(narr_mp3),
                "-filter_complex",
                "[0:v]fps=24,scale=1920:1080:flags=lanczos:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1[v];"
                "[0:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.20[orig];"
                "[1:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=1.0[vo];"
                "[orig][vo]amix=inputs=2:duration=first:dropout_transition=2[a]",
                "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
                "-c:a", "aac", "-b:a", "192k",
                str(seg_out), "-loglevel", "error",
            ],
            check=True,
        )
        ready_segments.append(seg_out)

    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in ready_segments), encoding="utf-8")

    merged = work_dir / "merged_6min.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(merged), "-loglevel", "error"],
        check=True,
    )

    safe_name = "".join(c for c in child_name if c.isalnum()) or "Femija"
    final_mp4 = out_dir / f"Princesha_e_Akullit_{safe_name}_6min.mp4"

    if bg_music and bg_music.exists():
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(merged),
                "-stream_loop", "-1", "-i", str(bg_music),
                "-filter_complex", "[0:a]volume=1.0[a0];[1:a]volume=0.14[m];[a0][m]amix=inputs=2:duration=first[aout]",
                "-map", "0:v:0", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(final_mp4), "-loglevel", "error",
            ],
            check=True,
        )
    else:
        merged.replace(final_mp4)

    create_qr_gift_card_html(child_name, data["title"], video_share_url, out_dir / f"Kartolina_QR_{safe_name}.html")
    print(f"GATI! Filmi 6-minutesh: {final_mp4}")
    print(f"GATI! Kartolina QR per zarf: {out_dir / f'Kartolina_QR_{safe_name}.html'}")
    return final_mp4


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--master-json", default=r"D:\ai-fairytale-engine\film_controller\templates\princesha_akullit_6min\master_script.json")
    p.add_argument("--template-dir", default=r"D:\ai-fairytale-engine\film_controller\templates\princesha_akullit_6min\template_clips")
    p.add_argument("--child-dir", required=True)
    p.add_argument("--child-name", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--voice", default="Aoede")
    p.add_argument("--tts-engine", default="gemini", choices=["gemini", "edge"])
    p.add_argument("--music", default=None)
    p.add_argument("--share-url", default="https://example.com/watch/demo")
    args = p.parse_args()
    asyncio.run(
        assemble_order(
            master_json=Path(args.master_json),
            template_dir=Path(args.template_dir),
            child_dir=Path(args.child_dir),
            child_name=args.child_name,
            out_dir=Path(args.out_dir),
            voice=args.voice,
            tts_engine=args.tts_engine,
            bg_music=Path(args.music) if args.music else None,
            video_share_url=args.share_url,
        )
    )


if __name__ == "__main__":
    main()
