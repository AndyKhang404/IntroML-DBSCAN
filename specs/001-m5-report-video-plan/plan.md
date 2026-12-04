# Implementation Plan: M5 Report Section, Visualization Video, and AI Disclosure

**Branch**: `feat/m5-report-video-plan` | **Date**: 2026-12-01 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-m5-report-video-plan/spec.md`

## Summary

M5 (Văn Phú Đức) must deliver three independent artifacts: the §1.1.2 core-method
report subsection, a 5–10 minute Manim visualization video, and complete AI-usage
records. The report subsection is written directly in Typst text with citations.
The video is planned as six self-contained Manim scenes fed by deterministic
scene-data exports from the existing `dbscan-repro` package, narrated per scene
with an offline-capable TTS tool, assembled with `ffmpeg`, captioned throughout,
and published with on-screen citations. Video rendering, voice generation, and
upload are deliberately deferred to a later implementation session; this plan
only fixes the architecture, artifacts, and validation gates so that work can
start immediately. The AI-usage records are appended as each session completes.

## Technical Context

**Language/Version**: Python 3.12 (uv workspace, `--no-sync` checks) and Typst for the report; Manim `>=0.18` per `Manim/pyproject.toml`.

**Primary Dependencies**: Manim (scene rendering), Typst CLI (report build), `ffmpeg` (mux, burn-in, verify), a TTS engine (default `edge-tts`, alternatives below), NumPy (scene math), and the existing `dbscan-repro` package only as a data-export source.

**Storage**: Files only — CSV scene-data snapshots, MP3 narration, SRT subtitles, MP4 renders, JSON scene manifest, Markdown/Typst sources, and `url.txt`. No database.

**Testing**: `ruff` lint over `Source Manim scripts`; existing `pytest` suite; Typst compilation; a pure-Python manifest validation test that does not import Manim; manual video QA checklist. Full Manim render is a local gate, not a CI gate.

**Target Platform**: Authoring on Linux/macOS/Windows; final video 1080p60, 16:9, published on YouTube/Facebook.

**Project Type**: Course deliverable combining a written report, a Manim media pipeline, and compliance records — not a deployed service.

**Performance Goals**: Final video 5–10 minutes (target 7–8), 1080p60; each scene renders in low-quality preview in under a few minutes on a laptop.

**Constraints**: English narration; no raw paper screenshots; on-screen citations; subtitles for 100% of runtime; required hashtags `#fithcmus #machinelearning #ai #ml`; freeze 2026-12-12, deadline 2026-12-13 23:59; no changes to M2/M3/M4 owned artifacts.

**Scale/Scope**: Six scenes, one report subsection, one AI log per member session, one public video publication record. Word budget ≈1,050 narration words at ~140 wpm for ≈7.5 minutes.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` is still the unmodified Spec Kit template with placeholder principles, so it ratifies no enforceable gates and reports no violations. The de facto project gates come from `AGENTS.md` and are adopted for this feature:

- **G1 — Lint**: `uv run --no-sync poe lint` passes with zero errors (covers `Manim/`).
- **G2 — Tests**: `uv run --no-sync poe test` passes; new behavior needs a test.
- **G3 — Report build**: `typst compile Report/main.typ Report/Report.pdf` succeeds when `Report/` changes.
- **G4 — Requirements sync**: regenerate `Source/requirements.txt` only if `Source/pyproject.toml` changes (not expected).
- **G5 — Asset originality and disclosure**: all video visuals are original Manim; citations on screen; AI sessions logged with Date/Tool/Prompt.

Status: **PASS** — no violations, no complexity tracking required.

**Post-design re-check (after Phase 1)**: **PASS**. The design introduces no new dependencies beyond course-mandated Manim, Typst, `ffmpeg`, and a TTS tool; it does not modify M2/M3/M4 artifacts; and every requirement in `spec.md` maps to a checkable artifact in `data-model.md` or a validation step in `quickstart.md`.

## Project Structure

### Documentation (this feature)

```text
specs/001-m5-report-video-plan/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   ├── scene-manifest.md
│   ├── ai-usage-entry.md
│   └── publication-record.md
├── checklists/
│   └── requirements.md
└── spec.md
```

### Source Code (repository root)

```text
Report/
└── sections/
    └── 01_theory.typ            # M5 fills "Core Method and Mathematical Formulation"

Manim/
├── script.md                    # Storyboard + narration script (source of truth)
├── README.md                    # Render and assembly commands
├── pyproject.toml               # dbscan-manim package (Manim >= 0.18)
├── scenes/
│   ├── __init__.py
│   ├── theme.py                 # Shared colors, fonts, citation/annotation helpers
│   ├── manifest.json            # Machine-readable scene list (id, file, class, timing, citations, data)
│   ├── intro.py                 # Scene 01 — motivation
│   ├── definitions.py           # Scene 02 — Eps-neighborhood, core/border/noise
│   ├── reachability.py          # Scene 03 — density relations
│   ├── algorithm.py             # Scene 04 — RegionQuery expansion
│   ├── kdist.py                 # Scene 05 — sorted k-dist Eps selection
│   └── limitations.py           # Scene 06 — limitations + references
├── assets/
│   └── scene_data/              # Deterministic CSV snapshots exported from Source (seed 42)
│       ├── db1.csv
│       ├── db2.csv
│       ├── db3.csv
│       ├── algorithm_points.csv
│       └── kdist_db2.csv
├── audio/                       # Per-scene TTS MP3 + SRT (generated, not hand-edited)
├── subtitles/                   # Merged full-runtime SRT (generated)
└── media/                       # Manim render output (gitignored)

Docs/ai-usage/
└── M5.md                        # Append Date/Tool/Prompt entries

url.txt                          # Final public video URL
```

**Structure Decision**: Keep the existing workspace split. Manim consumes committed CSV snapshots instead of importing `dbscan-repro`, which avoids adding `scipy` to the Manim package and keeps renders reproducible without running experiments. Report text stays in the existing M1-owned Typst template; M5 edits only the core-method subsection. A single `Manim/scenes/manifest.json` is the contract shared by scene code, the assembler, and manifest validation.

## Phase 0 — Research

See [research.md](./research.md). All unknowns resolved: TTS engine, scene-data strategy, subtitle/assembly pipeline, citation policy, and verification gates.

## Phase 1 — Design

- [data-model.md](./data-model.md): entities, fields, validation rules, and state transitions for the report subsection, scenes, narration/subtitles, AI entries, and publication record.
- [contracts/](./contracts/): artifact contracts for the scene manifest, AI-usage entry, and publication record.
- [quickstart.md](./quickstart.md): runnable validation scenarios (lint, report build, scene preview, TTS, assembly, QA).

## Complexity Tracking

No constitution violations. Complexity tracking is not required.
