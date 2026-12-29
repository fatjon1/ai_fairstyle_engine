"""Google Gemini 2.5 Flash TTS — warm, emotional fairytale narration in Albanian (or any language)."""

import argparse
import base64
import os
import subprocess
import tempfile
from pathlib import Path

import httpx
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_STYLE = (
    "Read warmly, gently, and expressively like a magical fairy-tale storyteller "
    "narrating a cinematic children's movie in natural Albanian, with gentle emotional pauses:"
)


def synthesize_gemini_tts(
    *,
    text: str,
    out_mp3: Path,
    voice_name: str = "Aoede",
    style_instructions: str = DEFAULT_STYLE,
    model: str = "gemini-2.5-flash-preview-tts",
) -> Path:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing in film_controller/.env")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{style_instructions}\n\n{text}"}
                ]
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice_name
                    }
                }
            },
        },
    }

    resp = httpx.post(url, params={"key": api_key}, json=payload, timeout=90.0)
    if resp.status_code != 200:
        raise RuntimeError(f"Gemini TTS HTTP {resp.status_code}: {resp.text[:400]}")

    data = resp.json()
    part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
    audio_bytes = base64.b64decode(part["data"])
    mime = part.get("mimeType", "audio/L16;rate=24000")

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pcm") as tmp:
        tmp.write(audio_bytes)
        tmp_path = Path(tmp.name)

    try:
        if "L16" in mime or "pcm" in mime.lower():
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-f", "s16le", "-ar", "24000", "-ac", "1",
                    "-i", str(tmp_path),
                    "-c:a", "libmp3lame", "-b:a", "192k",
                    str(out_mp3), "-loglevel", "error",
                ],
                check=True,
            )
        else:
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(tmp_path), "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3), "-loglevel", "error"],
                check=True,
            )
    finally:
        tmp_path.unlink(missing_ok=True)

    print(f"GATI! Gemini TTS ({voice_name}) u ruajt ne: {out_mp3}")
    return out_mp3


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--text", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--voice", default="Aoede")
    args = p.parse_args()
    synthesize_gemini_tts(text=args.text, out_mp3=Path(args.out), voice_name=args.voice)
