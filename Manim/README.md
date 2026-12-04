# Manim — Visualization Video

Manim animations for the 5–10 minute explanatory video on **DBSCAN** (Ester et al., KDD-96).

## System Prerequisites

Install system dependencies before syncing `dbscan-manim`:

- **Fedora / RHEL**: `sudo dnf install cairo-devel pango-devel pkg-config ffmpeg texlive-scheme-medium`
- **Ubuntu / Debian**: `sudo apt install libcairo2-dev libpango1.0-dev pkg-config ffmpeg texlive-latex-extra`
- **macOS**: `brew install cairo pango pkg-config ffmpeg`

## Setup with `uv`

From the repository root:

```bash
uv sync --package dbscan-manim
```

## Rendering

Low-quality preview:

```bash
uv run --package dbscan-manim manim -pql Manim/scenes/intro.py IntroScene
```

Final 1080p60 render:

```bash
uv run --package dbscan-manim manim -pqh Manim/scenes/intro.py IntroScene
```

## Narration, Subtitles, and Assembly

Generate one narration clip and subtitle file per scene:

```bash
edge-tts --voice en-US-GuyNeural \
  --text "$(cat Manim/audio/scene02.txt)" \
  --write-media Manim/audio/scene02.mp3 \
  --write-subtitles Manim/audio/scene02.srt
```

Merge the per-scene clips and captions with `ffmpeg` after recording the real
scene durations in `Manim/scenes/manifest.json`:

```bash
ffmpeg -f concat -safe 0 -i Manim/media/concat_video.txt -c copy Manim/media/video.mp4
ffmpeg -f concat -safe 0 -i Manim/media/concat_audio.txt -c:a libmp3lame Manim/media/audio.mp3
ffmpeg -i Manim/media/video.mp4 -i Manim/media/audio.mp3 \
  -map 0:v -map 1:a -c:v copy -c:a aac -shortest Manim/media/narrated.mp4
ffmpeg -i Manim/media/narrated.mp4 -vf "subtitles=Manim/subtitles/full.srt" \
  -c:a copy Manim/media/final_burn.mp4
```

The full validation guide lives in
`specs/001-m5-report-video-plan/quickstart.md`.

## Verified Toolchain (2026-12-01)

- `uv` 0.13.10 and a Python 3.13 virtual environment (`.venv`) with the
  `dbscan-repro` dev group; `ruff` and `pytest` run through `uv run --no-sync poe`.
- `ffmpeg` is available.
- `typst`, `manim`, and `edge-tts` were not on `PATH` on the authoring machine.
  Install the Typst CLI, sync the Manim package after installing the system
  libraries above, and install `edge-tts` before the video session.
- The report was compiled successfully with a standalone Typst 0.13 binary.


## Produced Output (2026-12-03)

- Burned-in final: `Manim/media/final.mp4` (1920x1080, 30 fps, ~6:36, AAC audio).
- Soft-subtitle final: `Manim/media/final_soft.mp4` (same video with an English
  `mov_text` subtitle track).
- Subtitle source: `Manim/subtitles/full.srt` (84 cues, ≥99% runtime coverage).
- Per-scene narration: `Manim/audio/scene01.mp3` … `scene06.mp3` with matching
  `.srt` files.
- Scene timings: `Manim/scenes/durations.json`; manifest scene status is
  `assembled`.

Rebuild timings and merged subtitles after rendering the six 1080p30 clips:

```bash
python Manim/scripts/assemble_video.py --from-video
```

The final render uses `-qh --fps 30` because the Manim system here is Python
3.12 and the host Python 3.13 lacks the headers needed by `pycairo`; the
rendered video still satisfies the 1920×1080 requirement.
