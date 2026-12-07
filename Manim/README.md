# Manim — Visualization Video

3Blue1Brown-inspired Manim animations for the 5–10 minute explanatory video on **DBSCAN** (Ester et al., KDD-96).

## System Prerequisites

Install system dependencies before syncing `dbscan-manim`:

- **Fedora / RHEL**: `sudo dnf install cairo-devel pango-devel pkg-config ffmpeg texlive-scheme-medium`
- **Ubuntu / Debian**: `sudo apt install libcairo2-dev libpango1.0-dev pkg-config ffmpeg texlive-latex-extra`
- **macOS**: `brew install cairo pango pkg-config ffmpeg`

## Setup with `uv`

From the repository root:

```bash
uv sync --all-packages --group dev
```

## Full Beat-Synchronized Build Pipeline

1. **Generate beat-synchronized neural voiceover & subtitles** (`en-US-AndrewMultilingualNeural`, rate `+7%`, with pronunciation normalization for `DBSCAN`, `HDBSCAN`, `k-dist`, `4-dist`, `k-th`, and `MinPts`):

```bash
uv run --no-sync python Manim/scripts/generate_voiceover.py
```

2. **Render all 6 scenes at 1080p30, synthesize original copyright-free ambient BGM, and assemble final deliverables**:

```bash
uv run --no-sync python Manim/scripts/render_all.py --quality h --workers 1
```

For a fast 480p15 preview of all scenes:

```bash
uv run --no-sync python Manim/scripts/render_all.py --quality l --workers 1
```

To preview a single scene directly:

```bash
uv run --no-sync python -m manim -pql --media_dir Manim/media Manim/scenes/intro.py IntroScene
```

## Produced Output (2026-12-06)

- **Burned-in final**: `Manim/media/final.mp4` (`1920×1080`, 30 fps, `8:22` / `502.26s`, H.264 + AAC 48 kHz, bottom-safe dark-pill subtitles + copyright-free procedural ambient BGM).
- **Soft-subtitle final**: `Manim/media/final_soft.mp4` (same 1080p30 video + audio with an English `mov_text` subtitle track).
- **Subtitle source**: `Manim/subtitles/full.srt` (115 cues across 39 beat-synchronized segments).
- **Per-scene narration**: `Manim/audio/scene01.mp3` … `scene06.mp3` with matching `.srt`/`.txt` files and `Manim/audio/beats.json`.
- **Scene timings & manifest**: `Manim/scenes/durations.json` and `Manim/scenes/manifest.json` (`status: "assembled"`).
