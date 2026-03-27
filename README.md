# 🇨🇳 Chinese Viral Videos Factory

[![Tests](https://github.com/ShahAmar-Official/china.github.io/actions/workflows/tests.yml/badge.svg)](https://github.com/ShahAmar-Official/china.github.io/actions/workflows/tests.yml)
[![Pipeline](https://github.com/ShahAmar-Official/china.github.io/actions/workflows/automation.yml/badge.svg)](https://github.com/ShahAmar-Official/china.github.io/actions/workflows/automation.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Fully automated pipeline that creates engaging YouTube Shorts explaining viral Chinese-platform videos for US audiences.**

---

## What It Does

1. 🔍 **Finds viral Chinese content** — scans Douyin, Bilibili, Weibo, Xiaohongshu, and trending news to discover the day's top viral Chinese video topic
2. ✍️ **AI script writing in English** — generates a hook-first, step-by-step explanation script in polished American English (150–220 words)
3. 🎙️ **Professional US narration** — converts the script to high-quality audio using rotating US English neural voices via edge-tts
4. 🎬 **Video assembly** — downloads Pexels stock footage, adds bold hook-first captions, mixes background music, outputs 1080×1920 YouTube Shorts-ready MP4
5. 🚀 **Uploads & goes viral** — publishes directly to YouTube with optimised title, description, and 20–30 tiered SEO tags

---

## Quick Start

### Prerequisites

- Python 3.11+
- A GitHub account
- A Google Cloud project with YouTube Data API v3 enabled

### Step 1 — Fork this repository

Click **Fork** at the top of this page, then clone your fork:

```bash
git clone https://github.com/YOUR_USERNAME/china.github.io.git
cd china.github.io
pip install -r requirements.txt
```

### Step 2 — Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable **YouTube Data API v3**
4. Create **OAuth 2.0 Client ID** credentials (Desktop application type)
5. Download the client secrets JSON

### Step 3 — Authorize YouTube

Run the OAuth flow locally to get your refresh token:

```bash
python -c "
from google_auth_oauthlib.flow import InstalledAppFlow
flow = InstalledAppFlow.from_client_secrets_file(
    'client_secrets.json',
    scopes=['https://www.googleapis.com/auth/youtube.upload']
)
creds = flow.run_local_server(port=0)
print('REFRESH TOKEN:', creds.refresh_token)
"
```

### Step 4 — Add GitHub Secrets

In your forked repository go to **Settings → Secrets and variables → Actions** and add:

| Secret | Description |
|--------|-------------|
| `YOUTUBE_CLIENT_ID` | OAuth2 Client ID |
| `YOUTUBE_CLIENT_SECRET` | OAuth2 Client Secret |
| `YOUTUBE_REFRESH_TOKEN` | Refresh token from Step 3 |
| `PEXELS_API_KEY` | Free at [pexels.com/api](https://www.pexels.com/api/) |
| `NEWSAPI_KEY` | Free at [newsapi.org](https://newsapi.org/) |
| `OPENROUTER_API_KEY` | At [openrouter.ai](https://openrouter.ai/) — optional, improves scripts |
| `PIXABAY_API_KEY` | Free at [pixabay.com/api/docs](https://pixabay.com/api/docs/) — optional, music |

### Step 5 — Enable GitHub Actions

Go to **Actions** tab → click **"I understand my workflows, go ahead and enable them"**.

The pipeline runs 3× daily automatically at 09:00 ET, 13:00 ET, and 19:00 ET.

---

## Content Categories

### 📚 Informative
Chinese technology breakthroughs, science experiments, educational moments, cultural traditions, and innovation that surprises Western audiences.

### 😂 Funny
Viral Chinese memes, comedy skits, accidental hilarious moments, and crowd reactions that transcend language barriers.

### 🎭 Entertainment
Street performers, talent show clips, viral challenges, martial arts masters, and impressive skill demonstrations.

---

## Eye-Catching Subtitle Guidance

### Hook-First Opening Captions
- The **first caption burst is always the HOOK** — the most dramatic, attention-grabbing sentence
- Larger font size and China-red highlight color (`#E8001A`) for the hook burst
- Subsequent bursts follow speech timing at normal size

### Readability-Safe Styles
- **Pill background** (55% opacity black) ensures text is readable over any footage
- **Drop shadow** (4px offset) adds depth
- **Stroke outline** (3px black) for maximum contrast

### Pacing and Emphasis Strategy
- **ALL-CAPS** for key emphasis words
- **Maximum 4 words per caption burst** for optimal mobile readability
- Sync delay calibrated to narration word count and audio duration

---

## Enhanced Quality Workflow

### Resolution / Bitrate / Export Presets
- **Output**: 1080×1920 (native YouTube Shorts)
- **Production bitrate**: 16 Mbps
- **Fast/CI bitrate**: 8 Mbps
- **Codec**: H.264 (`libx264`) + AAC audio @ 192kbps, 30 FPS

### Audio Cleanup + Loudness Normalization
- Peak normalisation to 0 dBFS via pydub
- Background music reduced −18 dB before overlay
- Fade-in (1s) and fade-out (2s) on music track

### Sharpening / Upscaling
```bash
ffmpeg -i input.mp4 -vf "unsharp=5:5:0.8" output_sharp.mp4
```

---

## Multiple Tool Options Per Stage

| Stage | Primary | Alternatives |
|-------|---------|--------------|
| **Source acquisition** | Pexels API | Pixabay, Coverr, Videvo |
| **Clip editing** | MoviePy (auto) | FFmpeg, CapCut, DaVinci Resolve |
| **Subtitles** | Auto-generated | Whisper, CapCut, Premiere |
| **Enhancement** | FFmpeg unsharp | Topaz Video AI, Real-ESRGAN |
| **Voiceover** | edge-tts (auto) | ElevenLabs, Murf.ai, gTTS |

---

## Voice Rotation

10 US English neural voices rotate per run: `en-US-GuyNeural`, `en-US-JennyNeural`, `en-US-AriaNeural`, `en-US-DavisNeural`, `en-US-AmberNeural`, `en-US-AndrewNeural`, `en-US-AvaNeural`, `en-US-BrianNeural`, `en-US-EmmaNeural`, `en-US-AnaNeural`.

---

## Viral Optimization

- **Hook strategy** — 15 curated hook templates that stop US scrollers cold
- **CTA placement** — Sandwich (hook + end) or Triple (hook + mid + end) strategy
- **Tags** — 30 tags across 3 tiers: broad reach, niche relevance, trending hashtags

---

## Project Structure

```
china.github.io/
├── config.py                        # Central configuration
├── requirements.txt
├── src/
│   ├── pipeline.py                  # 9-stage orchestrator
│   ├── trending.py                  # Viral topic discovery
│   ├── scriptwriter.py              # AI script generation
│   ├── enhanced_scriptwriter.py     # Step-by-step explanation scripts
│   ├── cta_engine.py                # Hook & CTA injection
│   ├── style_packs.py               # Visual style definitions (5 packs)
│   ├── video_creator.py             # 1080×1920 video assembly
│   ├── tts.py                       # US English TTS narration
│   ├── audio_mixer.py               # Narration + music mixing
│   ├── music_selector.py            # Background music selection
│   ├── viral_tags_generator.py      # Tiered SEO tag generation
│   ├── virality_optimizer.py        # 8-factor virality scoring
│   ├── trend_scorer.py              # Topic relevance scoring
│   ├── qa_validator.py              # Content QA validation
│   ├── run_summary.py               # Run logging & artifacts
│   └── uploader.py                  # YouTube Data API v3 upload
└── tests/                           # Full test suite (no network calls)
```

---

## Architecture — 9-Stage Pipeline

```
1. Trend Discovery  →  2. Script Generation  →  3. Enhanced Script
4. QA Validation    →  5. Virality Scoring   →  6. TTS Narration
7. Music Selection  →  8. Video Assembly     →  9. YouTube Upload
```

---

## Content Engine Upgrades

- **Trend Intelligence** — 50+ Chinese viral keyword filters, multi-source API scanning
- **CTA Engine** — 15 hook templates, A/B variants, 3 strategy tiers
- **Style Packs** — 5 visual presets: `viral_reaction`, `cultural_documentary`, `street_energy`, `challenge_hype`, `cozy_everyday`
- **QA Validation** — forbidden term filter, length enforcement, misinformation prevention

---

## Troubleshooting

**TTS fails** — Install `edge-tts>=7.0.0`; gTTS is the automatic fallback.

**No footage** — Check `PEXELS_API_KEY` in GitHub Secrets; pipeline continues with placeholder.

**Upload fails** — Re-run OAuth flow (Step 3) if refresh token has expired.

**Tests fail** — Run `python -m pytest tests/ -v --tb=long` for full stack traces.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, guidelines, and the PR checklist.

---

## License

MIT — see [LICENSE](LICENSE).
