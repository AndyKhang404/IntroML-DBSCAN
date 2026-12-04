# Phase 0 Research — M5 Report Section, Visualization Video, and AI Disclosure

**Feature**: `specs/001-m5-report-video-plan`
**Date**: 2026-12-01

All items below were open questions in the Technical Context. Each is resolved with a decision, rationale, and the alternatives considered.

## R1 — Report subsection scope and notation

- **Decision**: Write the §1.1.2 core-method subsection directly in `Report/sections/01_theory.typ` under `== Core Method and Mathematical Formulation`, reusing the paper's notation: `N_ε(p) = {q ∈ D | dist(p,q) ≤ ε}`, `|N_ε(p)| ≥ MinPts`, and the three density relations. Cite `@ester1996dbscan` for every formal claim and cross-link the implementation notes in §1.2.2 where useful.
- **Rationale**: The Typst template and `refs.bib` already exist and the section placeholder names the exact required content. Reusing paper notation avoids conflicts with M2's code-analysis section and M3's setup section.
- **Alternatives considered**: A separate standalone document (rejected: report must compile as one PDF); informal prose without formulas (rejected: §1.1.2 explicitly requires formal definitions and variable explanations).

## R2 — Manim environment and render strategy

- **Decision**: Use the existing `dbscan-manim` package (`Manim >= 0.18`) with `uv`. Preview every scene at low quality (`-pql`) during development and render final at high quality (`-pqh`, 1080p60). Add a shared `Manim/scenes/theme.py` for colors, fonts, and citation helpers.
- **Rationale**: The package and README already pin Manim, and `-pql`/`-pqh` are the documented project commands. A shared theme keeps six scenes visually consistent and reduces per-scene code.
- **Alternatives considered**: A single monolithic scene (rejected: hard to re-render, hard to sync narration); editing in a video editor only (rejected: course requires Manim-authored visuals).

## R3 — Deterministic scene data without coupling Manim to `scipy`

- **Decision**: Export fixed CSV snapshots (`db1.csv`, `db2.csv`, `db3.csv`, `algorithm_points.csv`, `kdist_db2.csv`) from `Source` using seed 42, commit them under `Manim/assets/scene_data/`, and have scenes read only NumPy arrays from those files. `kdist_db2.csv` stores the already-computed sorted 4-dist curve so Manim does not need `scipy`.
- **Rationale**: Keeps `dbscan-manim` free of `dbscan-repro`/`scipy`, avoids re-running experiments during rendering, and makes every scene reproducible from a committed artifact. DB1–3 and the k-dist values already exist in `Source/results/` and `datasets.py`.
- **Alternatives considered**: Import `dbscan_repro` inside scenes (rejected: cross-package dependency and heavier environment); regenerate points at render time (rejected: hidden nondeterminism if seeds/versions drift).

## R4 — Narration and TTS engine

- **Decision**: Default to `edge-tts` with an English neural voice (e.g. `en-US-GuyNeural` or `en-US-AriaNeural`) because it is free, scriptable, produces MP3, and emits word-level subtitles (`--write-subtitles`). Keep manual recording and ElevenLabs as fallbacks. Store narration text in `Manim/script.md`, one block per scene.
- **Rationale**: The course allows AI voice, and `edge-tts` produces both audio and subtitle timing in one command, which removes most manual timing work. It also needs no paid key, which matters for a student deadline.
- **Alternatives considered**: ElevenLabs (better prosody but paid/limited quota); Google Cloud TTS (requires credentials/billing); recording a human voice (best quality but schedule risk). The chosen tool must be named in `Docs/ai-usage/M5.md` and `Report/sections/05_ai_use.typ`.

## R5 — Subtitle format, merge, and burn-in

- **Decision**: Produce one SRT per scene from TTS, shift each cue by the cumulative duration of preceding scenes, merge into a single full-runtime SRT, then deliver both a soft-subtitle MP4 and a burned-in MP4 via `ffmpeg`. Validate that cue coverage spans the full runtime.
- **Rationale**: Per-scene SRT is robust to re-rendering one scene, and a merged SRT satisfies the "subtitles throughout" requirement. Delivering both variants protects against platform subtitle support differences.
- **Alternatives considered**: Hand-written one-shot SRT (rejected: brittle when timings change); burning only (rejected: loses accessible subtitle track); soft only (rejected: some players hide it).

## R6 — Scene length, narration pacing, and assembly

- **Decision**: Fix target durations from `Manim/script.md` (≈1:00, 1:30, 1:30, 1:30, 1:00, 1:00), budget narration at ~140 words/minute (≈1,050 words total for ~7.5 minutes), render scenes separately, then concat video and audio with `ffmpeg` and mux the SRT. Record each scene's real duration in `Manim/scenes/manifest.json` for offset computation.
- **Rationale**: Independent scenes map cleanly to independent narration clips and SRT files, and a manifest removes manual offset guessing. This also lets a single scene be reworked near the deadline without re-rendering everything.
- **Alternatives considered**: One long Manim scene with narration inside (rejected: hard to iterate); video-editor timeline only (rejected: less reproducible, and the course values code-driven visuals).

## R7 — Citation and originality policy

- **Decision**: Every scene that references an external idea shows a short on-screen citation (author/year or author et al., venue) and the final scene lists full references. Rebuild every diagram in Manim; no cropped paper figures. Reuse the citation keys already in `Report/refs.bib` (`ester1996dbscan`, `pedregosa2011scikit`, and OPTICS/HDBSCAN references if used).
- **Rationale**: The course explicitly bans pasted paper images and requires on-screen sources plus a reference list. Keeping keys aligned with the report avoids duplicated citations.
- **Alternatives considered**: A single end-title reference list (rejected: requirement says cite at the point of use); citing only in the video description (rejected: not on screen).

## R8 — Report/video consistency with M3 and M4 results

- **Decision**: Any numeric claim in the video (runtime ratios, ARI/NMI, k-dist values) must quote the values already reported in `Report/sections/02_reproduction.typ` or `Source/results/*.csv`, and stay qualitative where results are substitute-data-dependent.
- **Rationale**: M3's report explicitly limits claims to the synthetic substitutes and a different machine; the video must not overstate reproduction fidelity.
- **Alternatives considered**: Re-run experiments for the video (rejected: out of scope and risks conflicting numbers); omit numbers entirely (rejected: weakens the explanation of why DBSCAN differs from CLARANS).

## R9 — AI usage logging workflow

- **Decision**: After every AI-assisted session, append one entry to `Docs/ai-usage/M5.md` with `Date`, `Tool`, and `Prompt`; update the TTS row in `Report/sections/05_ai_use.typ` so no `TBD` remains. Treat the log as a completion gate, not an afterthought.
- **Rationale**: `AGENTS.md` requires three-section entries and the course penalizes missing disclosure. Logging per session avoids reconstructing prompts later.
- **Alternatives considered**: One bulk entry at the end (rejected: loses exact prompts and dates).

## R10 — Verification gates for media without CI rendering

- **Decision**: Keep CI fast by not rendering Manim there. Instead: (a) `ruff` lints `Manim/`; (b) a pure-Python test validates `Manim/scenes/manifest.json` and the six scene files exist with the expected classes, without importing Manim; (c) local gates are Typst compile, one low-quality scene preview, and the manual video QA checklist in `quickstart.md`.
- **Rationale**: CI cannot install Manim system libraries reliably, but manifest and file consistency catch most integration mistakes for free. Rendering stays local where the codecs exist.
- **Alternatives considered**: Full render in CI (rejected: slow, needs Cairo/Pango/LaTeX); no automated coverage of Manim (rejected: typos in scene classes would only surface at render time).

## Resolved clarifications

There are no remaining `NEEDS CLARIFICATION` items. The only user-dependent choice is the exact TTS voice, which is a low-impact cosmetic setting with a documented default and fallbacks.
