# Quickstart — M5 Report Section, Visualization Video, and AI Disclosure

**Feature**: `specs/001-m5-report-video-plan`
**Purpose**: runnable validation scenarios that prove each user story works end to end.

The video production steps (scenes, TTS, assembly, upload) are implemented in a later session, as agreed. This guide fixes the commands and expected outcomes now so that session is mechanical.

## Prerequisites

- `uv` installed; run from the repository root.
- For source-only checks: `uv sync --package dbscan-repro --group dev`.
- For Manim work: install system libraries from `Manim/README.md`, then `uv run --no-sync poe sync`.
- For the report: `typst` CLI installed.
- For assembly: `ffmpeg` on `PATH`.
- For TTS: `edge-tts` installed in the environment that produces audio.

## 1. Report subsection (User Story 1)

```bash
# After filling Report/sections/01_theory.typ
uv run --no-sync poe report
```

**Expected**: `Report/Report.pdf` is produced with zero errors, and the PDF contains a "Core Method and Mathematical Formulation" section covering every concept in `data-model.md` E1.

Manual check:

- Every symbol (`ε`, `MinPts`, `N_ε(p)`, `D`) is explained in prose.
- Lemma 1 and Lemma 2 are stated and interpreted.
- Time and space complexity are both discussed and compared with CLARANS.
- Citations render as `[n]` and the bibliography includes Ester et al. (KDD-96).

## 2. Scene preview (User Story 2)

```bash
# Preview one scene at low quality while authoring
uv run --package dbscan-manim manim -pql Manim/scenes/definitions.py DefinitionsScene

# Final-quality render of one scene (1080p60)
uv run --package dbscan-manim manim -pqh Manim/scenes/definitions.py DefinitionsScene
```

**Expected**: the scene opens in the player (preview flags) and a 1920×1080 MP4 appears under `Manim/media/videos/`. The visuals are original Manim shapes, not paper images.

Repeat for `IntroScene`, `ReachabilityScene`, `AlgorithmScene`, `KDistScene`, `LimitationsScene`.

## 3. Manifest validation (User Story 2, CI-safe)

```bash
# Planned pure-Python check; must not import manim
uv run --no-sync pytest Source/tests/test_manim_manifest.py -q
```

**Expected**: exactly six scenes, existing files/classes, total target duration in `[300, 600]`, existing data assets, and resolvable citation keys (see `contracts/scene-manifest.md`).

If the test is not yet wired, validate manually:

```bash
python - <<'PY'
import json, pathlib
root = pathlib.Path("Manim/scenes")
m = json.loads((root / "manifest.json").read_text())
assert len(m["scenes"]) == 6
assert 300 <= sum(s["target_seconds"] for s in m["scenes"]) <= 600
for s in m["scenes"]:
    assert (root / s["file"]).is_file(), s["file"]
print("manifest ok")
PY
```

## 4. Narration and subtitles (User Story 2)

```bash
# One clip per scene; repeat for scene01..scene06
edge-tts --voice en-US-GuyNeural \
  --text "$(cat Manim/audio/scene02.txt)" \
  --write-media Manim/audio/scene02.mp3 \
  --write-subtitles Manim/audio/scene02.srt
```

**Expected**: an MP3 and an SRT per scene; the SRT text matches the narration block in `Manim/script.md`.

## 5. Assembly (User Story 2)

```bash
# Concatenate rendered scene clips and narration clips, then mux subtitles
# (paths shown illustratively; use the actual Manim render filenames)
ffmpeg -f concat -safe 0 -i Manim/media/concat_video.txt -c copy Manim/media/video.mp4
ffmpeg -f concat -safe 0 -i Manim/media/concat_audio.txt -c:a libmp3lame Manim/media/audio.mp3
ffmpeg -i Manim/media/video.mp4 -i Manim/media/audio.mp3 \
  -map 0:v -map 1:a -c:v copy -c:a aac -shortest Manim/media/narrated.mp4
ffmpeg -i Manim/media/narrated.mp4 -vf "subtitles=Manim/subtitles/full.srt" \
  -c:a copy Manim/media/final_burn.mp4
```

**Expected**: `final_burn.mp4` is 1920×1080, 16:9, 5–10 minutes, with audible narration and visible subtitles for the whole runtime.

## 6. Final QA checklist (User Story 2)

- [ ] Duration between 5 and 10 minutes (target 7–8).
- [ ] All six scenes present in order.
- [ ] No paper screenshots; every figure is Manim-drawn.
- [ ] On-screen citation at each referenced source; full reference list at the end.
- [ ] Subtitles cover ≥99% of the runtime and are readable.
- [ ] Narration is synchronized and free of mispronounced terms (Eps, MinPts, k-dist).
- [ ] Numeric claims match `Report/sections/02_reproduction.typ` / `Source/results/`.

## 7. Publication (User Story 2)

- Upload publicly with hashtags `#fithcmus #machinelearning #ai #ml`.
- Replace the placeholder in `url.txt` with the real URL (see `contracts/publication-record.md`).
- Tell M1 to update the report title block's "Video URL" field.

**Expected**: the URL opens in a private window and the four hashtags are present.

## 8. AI disclosure (User Story 3)

```bash
# After each session, append one entry to Docs/ai-usage/M5.md with Date/Tool/Prompt.
# Then update the TTS row in Report/sections/05_ai_use.typ.
uv run --no-sync poe lint
uv run --no-sync poe test
```

**Expected**: no entry has an empty section, the TTS tool is named, no `TBD` remains in the AI table, and lint/tests pass.
