# Lilo's Wonder Tales — Production Workspace

Simple, clean file-and-folder workflow for producing 3D animated fairytale episodes with Google Flow + FFmpeg.

## Media Folder Structure (External Drive: `Lilo_Wonder_Tales/`)
```text
Lilo_Wonder_Tales/
├── 00_Referenca_dhe_Branding/
│   ├── Channel_Branding/        # YouTube Banner, Profile, Watermarks
│   ├── Karakteret/              # Character reference sheets (Lilo, Dragon, Baby Owl...)
│   └── Global_Flow_Prompt.txt   # Global Google Flow visual settings & identity locks
├── EP001_Enchanted_Forest/
│   ├── 01_Skenari_dhe_Promptet/ # Skenari_EP001.md + Promptet_EP001.md (all 45 prompts in one file)
│   ├── 02_Klipet_45/            # 45 raw Google Flow clips (SC001..SC045)
│   ├── 03_Video_e_Plote/        # Final 1080p mastered movie
│   ├── 04_Shorts_9x16/          # 5 vertical YouTube Shorts
│   └── 05_Thumbnails/           # Clean + Titled 1280x720 thumbnails
├── EP002_Moon_Lantern/
│   ├── 01_Skenari_dhe_Promptet/ # Skenari_EP002.md + Promptet_EP002.md (all 45 prompts in one file)
│   ├── 02_Klipet_45/            # 45 raw Google Flow clips (SC001..SC045)
│   ├── 03_Video_e_Plote/        # Final 1080p mastered movie
│   ├── 04_Shorts_9x16/          # 5 vertical YouTube Shorts
│   └── 05_Thumbnails/           # Clean + Titled 1280x720 thumbnails
└── _TEMPLATE_EP_I_RI/           # Copy for EP003, EP004, ...
```

## Repo Contents (`ai_fairstyle_engine/`)
- `skenaret/` — Lightweight text-only mirror of all scripts & scene prompts (`EP001`, `EP002`, `Global_Flow_Prompt.txt`).
- `scripts/` — FFmpeg assembly, music score, and 9:16 YouTube Shorts builder scripts.
