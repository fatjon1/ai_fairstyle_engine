"""Generate a timestamped sung kids' nursery rhyme MP3 (vocals + music, Open-Source) via DiffRhythm."""

import argparse
import shutil
from pathlib import Path

from gradio_client import Client

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUT = BASE_DIR / "assets" / "scenes" / "farm_ep1" / "sunny_farm_song.mp3"

DEFAULT_PROMPT = (
    "cheerful kids nursery rhyme, playful ukulele, bright xylophone, happy hand claps, "
    "warm friendly female children's singer, joyful upbeat farm song"
)

# Timestamped LRC aligned cleanly to 8-second Veo 3.1 video clips!
DEFAULT_LRC = """[00:03.00] Little Sunny has a farm, E I E I O
[00:07.00] And on his farm he meets a pig, E I E I O
[00:11.00] With a crunch crunch carrot and an oink oink here
[00:15.00] Sunny giggles loudly with a happy cheer
[00:20.00] Little Sunny has a farm, E I E I O
[00:24.00] And on his farm he meets a cow, E I E I O
[00:28.00] With a sweet red apple and a moo moo there
[00:32.00] Moo moo everywhere in the sunny air
[00:37.00] Little Sunny has a farm, E I E I O
[00:41.00] And on his farm he meets a duck, E I E I O
[00:45.00] With a splash splash puddle and a quack quack here
[00:49.00] Happy little ducklings swimming very near
[00:54.00] Oink oink, moo moo, quack quack quack
[00:58.00] All the farmyard friends are clapping right back
[01:02.00] Little Sunny has a farm, E I E I O
"""


def generate_song(
    *,
    prompt: str = DEFAULT_PROMPT,
    lrc: str = DEFAULT_LRC,
    duration_sec: float = 70.0,
    out_mp3: Path = DEFAULT_OUT,
) -> Path:
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    print(f"[DiffRhythm] Duke gjeneruar kengen ({duration_sec:.0f}s) me vokal + muzike...")
    client = Client("ASLP-lab/DiffRhythm")
    audio_path = client.predict(
        lrc,
        None,
        prompt,
        42,
        False,
        32,
        4.0,
        "mp3",
        "euler",
        "quality first",
        duration_sec,
        api_name="/infer_music",
    )
    src = Path(audio_path)
    shutil.copy2(src, out_mp3)
    print(f"GATI! Kenga u ruajt ne: {out_mp3} ({out_mp3.stat().st_size / 1024:.1f} KB)")
    return out_mp3


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--duration", type=float, default=70.0)
    p.add_argument("--out", default=str(DEFAULT_OUT))
    args = p.parse_args()
    generate_song(duration_sec=args.duration, out_mp3=Path(args.out))
