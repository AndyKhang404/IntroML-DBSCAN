# Phase 1 Data Model — M5 Report Section, Visualization Video, and AI Disclosure

**Feature**: `specs/001-m5-report-video-plan`
**Date**: 2026-12-01

This feature produces documents and media files rather than database records. The "entities" below define the artifact shapes, the fields that must be present, and the validation rules that make the deliverables checkable.

## E1 — ReportSubsection

The M5-owned theory block inside the report.

| Field | Type | Rules |
|---|---|---|
| `id` | string | Fixed as `report.core-method`. |
| `file` | path | `Report/sections/01_theory.typ`. |
| `heading` | string | `== Core Method and Mathematical Formulation`. |
| `owner` | string | `M5`. |
| `required_concepts` | string[] | Must include neighborhood, core condition, direct/indirect density-reachability, density-connectivity, cluster, noise, Lemma 1, Lemma 2, time complexity, space complexity, CLARANS comparison. |
| `citation_keys` | string[] | Every key must resolve in `Report/refs.bib`; at minimum `ester1996dbscan`. |
| `status` | enum | `todo` → `drafted` → `reviewed` → `compiled`. |

**Validation**
- All `required_concepts` named explicitly (not implied).
- Every formal claim carries a citation key that the bibliography resolves.
- The report compiles with zero errors after the section is filled.

## E2 — Scene

One of six Manim segments, described by `Manim/scenes/manifest.json`.

| Field | Type | Rules |
|---|---|---|
| `id` | string | `01`–`06`, unique, stable. |
| `file` | path | Exists under `Manim/scenes/`. |
| `class` | string | Python class name in that file; must match exactly. |
| `title` | string | Short human-readable topic. |
| `target_seconds` | integer | > 0; sum across scenes in `[300, 600]`. |
| `actual_seconds` | number | Filled after render; used for subtitle offsets. |
| `data_assets` | path[] | Referenced CSVs exist under `Manim/assets/scene_data/`. |
| `citations` | string[] | Keys resolvable in `Report/refs.bib` or in the video reference list. |
| `narration` | string | Non-empty block in `Manim/script.md`. |
| `status` | enum | `planned` → `scripted` → `coded` → `previewed` → `rendered` → `narrated` → `assembled`. |

**Required scenes**

| id | file | class | topic |
|---|---|---|---|
| 01 | `intro.py` | `IntroScene` | Motivation: why k-means/CLARANS fail on arbitrary shapes and noise |
| 02 | `definitions.py` | `DefinitionsScene` | Eps-neighborhood, core / border / noise |
| 03 | `reachability.py` | `ReachabilityScene` | Direct reachability, reachability, connectivity |
| 04 | `algorithm.py` | `AlgorithmScene` | RegionQuery expansion and cluster growth |
| 05 | `kdist.py` | `KDistScene` | Sorted k-dist graph for Eps selection |
| 06 | `limitations.py` | `LimitationsScene` | Varying density, high dimensions, wrap-up, references |

**Validation**
- Manifest has exactly six unique ids and six existing files/classes.
- Sum of `target_seconds` is between 300 and 600.
- No scene references a paper image file.
- Every scene with an external idea has at least one citation string.

## E3 — SceneDataAsset

Deterministic input data committed for rendering.

| Field | Type | Rules |
|---|---|---|
| `path` | path | Under `Manim/assets/scene_data/`. |
| `kind` | enum | `points` or `curve`. |
| `columns` | string[] | For `points`: `x,y,label`; for `curve`: `rank,kdist`. |
| `source` | string | Generator/function used in `Source` and seed (42). |
| `rows` | integer | Matches the committed file. |

**Validation**
- Regenerating from the recorded source and seed reproduces the file.
- A `points` file has finite numeric `x`, `y`; `label` is an integer (`-1` = noise).
- A `curve` file is sorted descending by `kdist`.

## E4 — NarrationClip

Audio narration for one scene.

| Field | Type | Rules |
|---|---|---|
| `scene_id` | string | Must match an existing scene. |
| `audio_path` | path | `Manim/audio/sceneNN.mp3`, non-empty. |
| `srt_path` | path | `Manim/audio/sceneNN.srt`, non-empty. |
| `text` | string | Matches the scene narration block in `Manim/script.md`. |
| `engine` | string | TTS tool and voice; must be declared in the AI log. |
| `seconds` | number | Audio duration > 0. |

**Validation**
- Audio and SRT exist for every scene before assembly.
- Spoken text matches the storyboard narration (no drift after edits).
- SRT cue count > 0 and covers the clip duration.

## E5 — SubtitleTrack

The merged full-runtime captions.

| Field | Type | Rules |
|---|---|---|
| `path` | path | `Manim/subtitles/full.srt`. |
| `cues` | list | Each cue has `index`, `start`, `end`, `text`. |
| `coverage_seconds` | number | `end_last - start_first`. |
| `video_seconds` | number | Final video duration. |

**Validation**
- Cues are monotonic and non-overlapping.
- `coverage_seconds / video_seconds ≥ 0.99` (target 1.0, with small gap tolerance).
- Every scene contributes at least one cue.

## E6 — AIUsageEntry

One row per AI-assisted session in `Docs/ai-usage/M5.md`.

| Field | Type | Rules |
|---|---|---|
| `date` | ISO date | `YYYY-MM-DD`, not in the future. |
| `tool` | string | Product plus model, e.g. "OpenCode — DeepSeek V4.1 Flash". |
| `prompt` | string | Concise but specific summary of the request and purpose. |
| `session_kind` | enum | `coding`, `tts`, `media`, `other`. |

**Validation**
- All three sections (`Date`, `Tool`, `Prompt`) non-empty.
- Every TTS generation session is logged.
- The report AI table lists each distinct tool and its purpose.

## E7 — PublicationRecord

The public upload and its traceability.

| Field | Type | Rules |
|---|---|---|
| `url` | string | Public, opens without login; stored in `url.txt`. |
| `platform` | string | YouTube or Facebook (or other public platform). |
| `visibility` | enum | `public`. |
| `hashtags` | string[] | Must include `#fithcmus`, `#machinelearning`, `#ai`, `#ml`. |
| `duration_seconds` | number | Between 300 and 600. |
| `references_listed` | boolean | True; references on screen or in the description. |

**Validation**
- URL is not the placeholder in the repository template.
- Hashtags present in the publication text.
- Duration and visibility match the approved final render.

## Relationships

```text
ReportSubsection ── cites ──▶ CitationKey (Report/refs.bib)
Scene ── consumes ──▶ SceneDataAsset
Scene ── has ──▶ NarrationClip ── contributes ──▶ SubtitleTrack
Scene ── cites ──▶ CitationKey / video reference list
PublicationRecord ── points to ──▶ assembled final video
AIUsageEntry ── documents ──▶ every coding/TTS/media session
```

## State Transitions

- **Scene**: `planned` → `scripted` → `coded` → `previewed` → `rendered` → `narrated` → `assembled`. A scene may loop back to `coded` after a render defect.
- **ReportSubsection**: `todo` → `drafted` → `reviewed` (peer read) → `compiled` (Typst build).
- **PublicationRecord**: `unpublished` → `uploaded` → `verified` (URL + hashtags checked).
- **Feature completion** requires every scene at `assembled`, the report at `compiled`, all AI entries complete, and the publication at `verified`.
