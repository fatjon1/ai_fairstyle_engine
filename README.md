# AI Fairytale Production Engine

Open-Source pipeline for creating personalized & original animated kids' fairytale videos (local + Google Colab / Kaggle).

## Contents
- `assemble_fairytale.py` — Local pipeline: Voice AI (`edge-tts`) + FaceFusion (`directml` GPU) + FFmpeg automatic video assembly.
- `start_ui.bat` — One-click launcher for FaceFusion Web UI on Windows DirectML.
- `fairytale_kaggle_colab.ipynb` — Free Kaggle/Colab T4 notebook: Character AI (`SDXL + IP-Adapter Face`) + Video AI (`LTX-Video`) + English Voice AI + `MusicGen` + FFmpeg.
- `character_replacement_colab.ipynb` — Free Colab T4 notebook: Character Replacement on an existing clip (`rembg` + `Wan 2.1 VACE 1.3B` 8-bit low-RAM) preserving original audio.
- `recreate_scene_by_scene_colab.ipynb` — Free Colab/Kaggle T4 notebook: 100% original scene-by-scene recreation from a YouTube reference (`yt-dlp` + `Depth Anything V2` + `Wan 2.1 VACE 1.3B` + `MusicGen`).
- `SI_TE_KRIJOSH_VIRAL_3D_SHORTS.md` — Step-by-step guide (in Albanian) for creating viral 3D Pixar YouTube Shorts and connecting traffic to personalized fairytales.
