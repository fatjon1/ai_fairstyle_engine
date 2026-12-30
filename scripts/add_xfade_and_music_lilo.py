"""
Build Lilo & the Secret of the Enchanted Forest (1080p, 24fps) with:
  1. Soft 0.35s video xfade dissolves + matching 0.35s audio acrossfades (100% lip-sync locked).
  2. Custom 5-Act stereo fairytale orchestral score (harp, celesta, warm string pads, soft reverb).
  3. Automatic sidechain ducking so the score gently dips whenever dialogue/SFX plays.
"""

import subprocess
from pathlib import Path
from typing import List

import numpy as np
import scipy.io.wavfile as wavfile
from scipy.signal import butter, filtfilt

WORK_DIR = Path(r"D:\ai-fairytale-engine\temp\lilo_assembly")
OUT_DIR = Path(r"D:\ai-fairytale-engine\film_controller\assets\renders")
OUT_DIR.mkdir(parents=True, exist_ok=True)

XFADE_DUR = 0.35
XFADE_DIR = WORK_DIR / "xfade_acts"
XFADE_DIR.mkdir(parents=True, exist_ok=True)

SCORE_WAV = WORK_DIR / "lilo_fairytale_score.wav"
FINAL_MP4 = OUT_DIR / "Lilo_and_the_Secret_of_the_Enchanted_Forest_1080p_xfade_music.mp4"


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def xfade_batch(clips: List[Path], out_path: Path, fade_dur: float = XFADE_DUR) -> Path:
    """Join a batch of video+audio clips with identical video xfade and audio acrossfade."""
    durs = [probe_duration(c) for c in clips]
    inputs = []
    for c in clips:
        inputs.extend(["-i", str(c)])

    # Ensure uniform fps/timebase before xfade so timestamps never drift
    v_prep = [f"[{i}:v]settb=AVTB,fps=24,format=yuv420p[vp{i}]" for i in range(len(clips))]
    a_prep = [f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[ap{i}]" for i in range(len(clips))]

    v_chain = []
    a_chain = []
    prev_v = "[vp0]"
    prev_a = "[ap0]"
    running_dur = durs[0]

    for i in range(1, len(clips)):
        offset = max(0.05, running_dur - fade_dur)
        v_out = f"[vx{i}]" if i < len(clips) - 1 else "[vout]"
        a_out = f"[ax{i}]" if i < len(clips) - 1 else "[aout]"
        v_chain.append(f"{prev_v}[vp{i}]xfade=transition=fade:duration={fade_dur:.3f}:offset={offset:.3f}{v_out}")
        a_chain.append(f"{prev_a}[ap{i}]acrossfade=d={fade_dur:.3f}:c1=qsin:c2=qsin{a_out}")
        prev_v = v_out
        prev_a = a_out
        running_dur = offset + durs[i]

    fc = ";".join([*v_prep, *a_prep, *v_chain, *a_chain])
    subprocess.run(
        [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "fast",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            str(out_path),
            "-loglevel", "error",
        ],
        check=True,
    )
    return out_path


def _note_freq(name: str) -> float:
    semis = {
        "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4,
        "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
        "A#": 10, "Bb": 10, "B": 11,
    }
    octave = int(name[-1])
    pitch = name[:-1]
    midi = 12 * (octave + 1) + semis[pitch]
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _soft_pad_chord(freqs: List[float], dur: float, sr: int, amp: float = 0.08) -> np.ndarray:
    """Lush detuned stereo string-like pad with slow attack/release."""
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float32) / sr
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)

    att = min(1.8, dur * 0.30)
    rel = min(2.0, dur * 0.35)
    env = np.ones(n, dtype=np.float32)
    na, nr = max(1, int(sr * att)), max(1, int(sr * rel))
    env[:na] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0, 1, na, dtype=np.float32)))
    env[-nr:] *= 0.5 * (1.0 + np.cos(np.pi * np.linspace(0, 1, nr, dtype=np.float32)))

    for idx, f in enumerate(freqs):
        # Gentle stereo detune + warm 2nd harmonic
        dl = 1.0 - 0.0022 * ((idx % 2) * 2 - 1)
        dr = 1.0 + 0.0022 * ((idx % 2) * 2 - 1)
        vib = 0.0012 * np.sin(2.0 * np.pi * (0.28 + 0.05 * idx) * t)
        wl = (
            0.72 * np.sin(2.0 * np.pi * f * dl * (1.0 + vib) * t)
            + 0.22 * np.sin(4.0 * np.pi * f * dl * t)
            + 0.06 * np.sin(6.0 * np.pi * f * dl * t)
        )
        wr = (
            0.72 * np.sin(2.0 * np.pi * f * dr * (1.0 + vib) * t)
            + 0.22 * np.sin(4.0 * np.pi * f * dr * t)
            + 0.06 * np.sin(6.0 * np.pi * f * dr * t)
        )
        left += wl
        right += wr

    scale = amp / max(1, len(freqs))
    return np.stack([left * env * scale, right * env * scale], axis=1)


def _harp_note(freq: float, dur: float, sr: int, amp: float = 0.09, pan: float = 0.0) -> np.ndarray:
    """Warm plucked harp / celesta note with soft harmonic decay."""
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float32) / sr
    env = np.exp(-2.6 * t) * (1.0 - np.exp(-90.0 * t))
    sig = (
        0.66 * np.sin(2.0 * np.pi * freq * t)
        + 0.22 * np.sin(4.0 * np.pi * freq * t) * np.exp(-4.5 * t)
        + 0.12 * np.sin(6.0 * np.pi * freq * t) * np.exp(-7.0 * t)
    ) * env * amp
    lg = np.sqrt(0.5 * (1.0 - pan))
    rg = np.sqrt(0.5 * (1.0 + pan))
    return np.stack([sig * lg, sig * rg], axis=1)


def _simple_reverb(audio: np.ndarray, sr: int) -> np.ndarray:
    """Lush, fast stereo multitap shimmer reverb."""
    out = audio.copy()
    taps = [
        (0.085, 0.24, True),
        (0.145, 0.19, False),
        (0.230, 0.15, True),
        (0.360, 0.11, False),
        (0.520, 0.08, True),
    ]
    n = len(audio)
    for delay_s, gain, swap in taps:
        d = int(sr * delay_s)
        if d >= n:
            continue
        delayed = audio[:-d]
        if swap:
            delayed = delayed[:, ::-1]
        out[d:] += delayed * gain
    return out


def generate_fairytale_score(total_sec: float, out_wav: Path, sr: int = 48000) -> Path:
    """Compose a continuous 5-Act magical fairytale score matching the exact movie length."""
    n_total = int(sr * (total_sec + 1.0))
    buf = np.zeros((n_total, 2), dtype=np.float32)

    # Chord progressions per Act (4 chords each, 4.0s per bar with lush overlapping tails)
    acts = [
        # Act 1: Morning & Enchanted Forest (peaceful wonder, C maj / Am / F maj / G)
        (0.00, 0.20, 0.085, [
            ["C3", "G3", "C4", "E4", "G4"],
            ["A2", "E3", "A3", "C4", "E4"],
            ["F2", "C3", "F3", "A3", "C4"],
            ["G2", "D3", "G3", "B3", "D4"],
        ], 0.55),
        # Act 2: Friendship & Meadow (warm playful G maj / Em / C / D)
        (0.20, 0.40, 0.090, [
            ["G2", "D3", "G3", "B3", "D4"],
            ["E2", "B2", "E3", "G3", "B3"],
            ["C3", "G3", "C4", "E4", "G4"],
            ["D3", "A3", "D4", "F#4", "A4"],
        ], 0.42),
        # Act 3: Waterfall & Ancient Door (mysterious gentle Dm / Bb / F / C)
        (0.40, 0.60, 0.082, [
            ["D3", "A3", "D4", "F4", "A4"],
            ["Bb2", "F3", "Bb3", "D4", "F4"],
            ["F2", "C3", "F3", "A3", "C4"],
            ["A2", "E3", "A3", "C4", "E4"],
        ], 0.62),
        # Act 4: Crystal Chamber & Lost Star (rising magical F / C / G / Am -> C)
        (0.60, 0.80, 0.105, [
            ["F2", "C3", "F3", "A3", "C4", "E4"],
            ["C3", "G3", "C4", "E4", "G4"],
            ["G2", "D3", "G3", "B3", "D4", "F#4"],
            ["A2", "E3", "A3", "C4", "E4", "G4"],
        ], 0.38),
        # Act 5: Flower Crown & Sunset Farewell (warm tender C / F / Am / G -> C)
        (0.80, 1.00, 0.092, [
            ["C3", "G3", "C4", "E4", "G4"],
            ["F2", "C3", "F3", "A3", "C4"],
            ["A2", "E3", "A3", "C4", "E4"],
            ["G2", "D3", "G3", "B3", "D4"],
        ], 0.58),
    ]

    bar_len = 4.2
    rng = np.random.default_rng(42)

    for start_frac, end_frac, amp, chords, arp_step in acts:
        t = start_frac * total_sec
        t_end = end_frac * total_sec
        c_idx = 0
        while t < t_end:
            chord = chords[c_idx % len(chords)]
            freqs = [_note_freq(n) for n in chord]
            pad_dur = min(bar_len + 1.6, total_sec + 0.5 - t)
            if pad_dur <= 0.5:
                break
            pad = _soft_pad_chord(freqs, pad_dur, sr, amp=amp)
            i0 = int(t * sr)
            i1 = min(n_total, i0 + len(pad))
            buf[i0:i1] += pad[: i1 - i0]

            # Add gentle harp / celesta arpeggio notes across the bar
            at = 0.0
            n_idx = 0
            while at < bar_len - 0.15 and (t + at) < total_sec - 1.2:
                note_name = chord[n_idx % len(chord)]
                nf = _note_freq(note_name) * (2.0 if n_idx % 5 in (2, 4) else 1.0)
                pan = float(np.sin(n_idx * 1.1) * 0.45)
                note_amp = 0.042 + 0.015 * float(rng.random())
                if start_frac >= 0.60 and start_frac < 0.80:
                    note_amp *= 1.15  # subtle sparkle in Crystal Chamber
                h = _harp_note(nf, 2.2, sr, amp=note_amp, pan=pan)
                hi0 = int((t + at) * sr)
                hi1 = min(n_total, hi0 + len(h))
                buf[hi0:hi1] += h[: hi1 - hi0]
                at += arp_step
                n_idx += 1

            t += bar_len
            c_idx += 1

    # Final sparkling C-major ending bell chime ~2.5s before end
    end_chime_t = max(0.0, total_sec - 2.6)
    for k, note_name in enumerate(["C5", "E5", "G5", "C6"]):
        ch = _harp_note(_note_freq(note_name), 2.8, sr, amp=0.055, pan=-0.3 + 0.2 * k)
        ci0 = int((end_chime_t + k * 0.09) * sr)
        ci1 = min(n_total, ci0 + len(ch))
        buf[ci0:ci1] += ch[: ci1 - ci0]

    # Gentle warm low-pass filter so the score sits silky smooth underneath English dialogue
    b, a = butter(3, 3600.0 / (sr * 0.5), btype="low")
    buf[:, 0] = filtfilt(b, a, buf[:, 0])
    buf[:, 1] = filtfilt(b, a, buf[:, 1])

    # Lush stereo shimmer reverb
    buf = _simple_reverb(buf, sr)

    # Trim to exact movie duration and apply smooth 2.0s fade-in and 2.5s fade-out
    exact_n = int(sr * total_sec)
    buf = buf[:exact_n]
    fi = min(exact_n, int(sr * 2.0))
    fo = min(exact_n, int(sr * 2.5))
    buf[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    peak = float(np.max(np.abs(buf)))
    if peak > 1e-6:
        buf = buf * (0.65 / peak)

    wavfile.write(str(out_wav), sr, (np.clip(buf, -0.98, 0.98) * 32767.0).astype(np.int16))
    print(f"[OK] Fairytale score composed: {out_wav} ({total_sec/60:.2f} min)")
    return out_wav


def main():
    clips = [WORK_DIR / f"scene_{i:02d}.mp4" for i in range(1, 46)]
    for c in clips:
        assert c.exists(), f"Missing normalized clip: {c}"

    # Stage 1: Crossfade each of the 5 Acts (9 clips per Act) to keep FFmpeg memory low
    act_files = []
    for act_i in range(5):
        batch = clips[act_i * 9 : (act_i + 1) * 9]
        act_out = XFADE_DIR / f"act_{act_i + 1}.mp4"
        print(f"[1/3] Crossfading Act {act_i + 1}/5 (scenes {act_i*9+1:02d}–{(act_i+1)*9:02d}, xfade={XFADE_DUR}s)...")
        xfade_batch(batch, act_out, fade_dur=XFADE_DUR)
        act_files.append(act_out)

    # Stage 2: Crossfade the 5 Acts together into one seamless movie
    xfaded_only = XFADE_DIR / "lilo_xfade_no_score.mp4"
    print("[2/3] Crossfading all 5 Acts into seamless master...")
    xfade_batch(act_files, xfaded_only, fade_dur=XFADE_DUR)
    total_dur = probe_duration(xfaded_only)
    print(f"  -> Seamless xfade duration: {total_dur/60:.2f} min ({total_dur:.2f}s)")

    # Stage 3: Compose custom 5-Act fairytale score + mix with automatic sidechain ducking
    generate_fairytale_score(total_dur, SCORE_WAV)
    print("[3/3] Mixing continuous fairytale score with sidechain ducking under dialogue...")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(xfaded_only),
            "-i", str(SCORE_WAV),
            "-filter_complex",
            (
                "[0:a]asplit=2[orig_sc][orig_mix];"
                "[1:a]volume=0.22[music_raw];"
                "[music_raw][orig_sc]sidechaincompress=threshold=0.05:ratio=4:attack=80:release=450[music_duck];"
                "[orig_mix][music_duck]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
                "alimiter=limit=0.95[aout]"
            ),
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            str(FINAL_MP4),
            "-loglevel", "error",
        ],
        check=True,
    )

    size_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"\nDONE! Final 1080p movie with xfade + continuous score:")
    print(f"  {FINAL_MP4}")
    print(f"  Duration: {total_dur/60:.2f} min ({total_dur:.2f}s) | Size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
