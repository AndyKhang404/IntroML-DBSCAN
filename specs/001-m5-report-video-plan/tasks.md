---

description: "Task list for M5 report section, visualization video, and AI disclosure"
---

# Tasks: M5 Report Section, Visualization Video, and AI Disclosure

**Input**: Design documents from `specs/001-m5-report-video-plan/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: Tests are optional per the spec. This task list includes one CI-safe manifest validation test because `plan.md` R10 makes it a design gate for the video; it does not import Manim.

**Organization**: Tasks are grouped by user story so each story is independently implementable and testable.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths are included in every task

## Path Conventions

This is a course deliverable, not a service. Paths follow the repository layout: `Report/sections/`, `Manim/scenes/`, `Manim/assets/`, `Manim/audio/`, `Manim/subtitles/`, `Docs/ai-usage/`, and `Source/tests/`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the working branch and toolchain before any story work.

- [x] T001 Confirm the working branch is `feat/m5-report-video-plan` with a clean tracked tree; create/switch it if missing (repo root)
- [x] T002 [P] Verify and record toolchain versions for `uv`, `ruff`, `pytest`, `typst`, `ffmpeg`, and the chosen TTS engine in `Manim/README.md`
- [x] T003 [P] Add `Manim/media/` to `.gitignore` so rendered video output is never committed

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Baseline gates and shared directories that all stories rely on.

**⚠️ CRITICAL**: No user story work should begin until this phase is complete.

- [x] T004 Run `uv run --no-sync poe lint` and `uv run --no-sync poe test` on the current baseline; record any pre-existing failure in `Manim/README.md` before changing files
- [x] T005 [P] Create `Manim/assets/scene_data/`, `Manim/audio/`, `Manim/subtitles/`, and `Manim/scripts/` with `.gitkeep` files where needed

**Checkpoint**: Baseline is green or its failures are documented; shared directories exist.

---

## Phase 3: User Story 1 - Author the DBSCAN Core-Method Report Section (Priority: P1) 🎯 MVP

**Goal**: Fill the §1.1.2 core-method subsection so a reader understands the paper's density clustering without opening it.

**Independent Test**: Compile `Report/main.typ` and read only the core-method subsection; confirm every required concept in `data-model.md` E1 is present, notation is consistent, and citations resolve.

### Implementation for User Story 1

- [x] T006 [US1] Write consistent notation, the Eps-neighborhood `N_ε(p) = {q ∈ D | dist(p,q) ≤ ε}`, the core-point condition `|N_ε(p)| ≥ MinPts`, and the core/border/noise distinction in `Report/sections/01_theory.typ`; explain every symbol and cite `@ester1996dbscan`
- [x] T007 [US1] Add direct density-reachability, density-reachability, density-connectivity, and the formal cluster and noise definitions in `Report/sections/01_theory.typ`
- [x] T008 [US1] State Lemma 1 and Lemma 2 with an intuitive interpretation and their scope of applicability (no full proofs) in `Report/sections/01_theory.typ`
- [x] T009 [US1] Explain time and space complexity, contrast brute-force `O(n^2)` with indexed `O(n log n)` behavior, and compare against CLARANS in `Report/sections/01_theory.typ`
- [x] T010 [US1] Verify every citation key used by the subsection resolves in `Report/refs.bib`; add any missing entry to `Report/refs.bib`
- [x] T011 [US1] Compile the report with `uv run --no-sync poe report` and fix all errors or references until `Report/Report.pdf` builds cleanly
- [x] T012 [US1] Self-review the subsection against the `required_concepts` list in `specs/001-m5-report-video-plan/data-model.md` E1 and confirm every concept is explicitly named

**Checkpoint**: User Story 1 alone is complete and is the MVP deliverable.

---

## Phase 4: User Story 2 - Produce the Manim Visualization Video (Priority: P2)

**Goal**: Deliver a 5–10 minute, 1080p 16:9, English-narrated video with six original Manim scenes, on-screen citations, full subtitles, and a public URL.

**Independent Test**: Watch the exported video end to end and confirm six scenes, original visuals, on-screen citations, continuous subtitles, 5–10 minute runtime, and a working public URL in `url.txt` with the required hashtags.

### Scene Data and Manifest

- [ ] T013 [P] [US2] Create `Manim/scenes/theme.py` with shared colors, fonts, and a citation/annotation helper used by all six scenes
- [ ] T014 [P] [US2] Create `Manim/scenes/manifest.json` with exactly six scenes (ids `01`–`06`, unique, ordered), each with `file`, `class`, `title`, `target_seconds`, `data_assets`, `citations`, and `status`; enforce `sum(target_seconds) ∈ [300, 600]` per `contracts/scene-manifest.md`
- [ ] T015 [P] [US2] Add `Manim/scripts/export_scene_data.py` to export seed-42 CSVs from `Source` into `Manim/assets/scene_data/`: `db1.csv`, `db2.csv`, `db3.csv` with columns `x,y,label` (label `-1` = noise), `algorithm_points.csv`, and `kdist_db2.csv` with columns `rank,kdist` sorted descending
- [ ] T016 [US2] Run `Manim/scripts/export_scene_data.py`, commit the five CSVs, and confirm regeneration byte-for-byte reproduces them
- [ ] T017 [US2] Add `Source/tests/test_manim_manifest.py` validating the manifest contract: six unique ids, existing files/classes, `sum(target_seconds) ∈ [300, 600]`, existing data assets, and citation keys resolvable in `Report/refs.bib`; coordinate this cross-scope test with M1/M2

### Scenes

- [ ] T018 [P] [US2] Implement Scene 01 motivation in `Manim/scenes/intro.py` (`IntroScene`): why k-means/CLARANS fail on arbitrary shapes and noise, with a short on-screen citation
- [ ] T019 [P] [US2] Implement Scene 02 definitions in `Manim/scenes/definitions.py` (`DefinitionsScene`): animate the Eps-neighborhood and color core, border, and noise points on a point cloud
- [ ] T020 [P] [US2] Implement Scene 03 reachability in `Manim/scenes/reachability.py` (`ReachabilityScene`): animate direct density-reachability, density-reachability, and density-connectivity
- [ ] T021 [P] [US2] Implement Scene 04 algorithm in `Manim/scenes/algorithm.py` (`AlgorithmScene`): show RegionQuery expansion and cluster growth step by step
- [ ] T022 [P] [US2] Implement Scene 05 k-dist in `Manim/scenes/kdist.py` (`KDistScene`): plot the sorted 4-dist curve from `kdist_db2.csv` and mark the selected Eps
- [ ] T023 [P] [US2] Implement Scene 06 limitations in `Manim/scenes/limitations.py` (`LimitationsScene`): varying density, high-dimensional distance concentration, and the closing reference list

### Narration, Subtitles, Assembly

- [ ] T024 [US2] Rewrite the narration blocks in `Manim/script.md` as final English text, budgeting about 1,050 words (~140 wpm) and matching each scene's target duration and citations
- [ ] T025 [US2] Generate one TTS clip per scene into `Manim/audio/sceneNN.mp3` with `Manim/audio/sceneNN.srt` using the chosen engine, with text identical to `Manim/script.md`; log the TTS session in `Docs/ai-usage/M5.md`
- [ ] T026 [US2] Render all six scenes with `uv run --package dbscan-manim manim -pqh ...` at 1080p60 16:9, and record each `actual_seconds` in `Manim/scenes/manifest.json`
- [ ] T027 [US2] Merge per-scene SRT files into `Manim/subtitles/full.srt` using cumulative `actual_seconds` offsets; cues must be monotonic, non-overlapping, and cover at least 99% of the runtime per `data-model.md` E5
- [ ] T028 [US2] Assemble the final video with `ffmpeg` (concat rendered clips and narration, mux and burn subtitles) into a single MP4 with duration `∈ [300, 600]` seconds
- [ ] T029 [US2] Run the `quickstart.md` final QA checklist: duration, resolution, all six scenes, no paper screenshots, on-screen citations, subtitle coverage, narration sync, and numeric claims matching `Report/sections/02_reproduction.typ`
- [ ] T030 [US2] Publish the video publicly with hashtags `#fithcmus #machinelearning #ai #ml`, replace the placeholder in `url.txt` with the real URL, and ask M1 to update the report title block's "Video URL"
- [ ] T031 [US2] Verify the URL opens in a private window, the hashtags are present, and duration/resolution match the final render per `contracts/publication-record.md`

**Checkpoint**: User Story 2 alone delivers the complete video and public URL.

---

## Phase 5: User Story 3 - Maintain AI Usage and Contribution Records (Priority: P3)

**Goal**: Keep the M5 AI log and the report AI declaration complete and consistent.

**Independent Test**: Open `Docs/ai-usage/M5.md` and `Report/sections/05_ai_use.typ`; confirm every session has non-empty Date/Tool/Prompt, the TTS tool is named, and no `TBD` remains.

### Implementation for User Story 3

- [x] T032 [P] [US3] Append one entry per M5 session to `Docs/ai-usage/M5.md` with non-empty `Date` (ISO `YYYY-MM-DD`), `Tool`, and `Prompt`, including every TTS session, per `contracts/ai-usage-entry.md`
- [x] T033 [P] [US3] Update the AI tool rows in `Report/sections/05_ai_use.typ` to name each tool (coding assistant and TTS), its purpose, and `Used By = M5`, removing every `TBD`
- [x] T034 [US3] Cross-check `Docs/ai-usage/M5.md` against `Report/sections/05_ai_use.typ`: every distinct tool in the log appears in the table, the TTS session is logged, and no placeholder remains

**Checkpoint**: User Story 3 alone satisfies the disclosure requirement.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, gates, and PR handoff that touch multiple stories.

- [x] T035 [P] Update `Manim/README.md` with exact preview, final render, TTS, and assembly commands plus prerequisites
- [x] T036 [P] Run `uv run --no-sync poe lint` and fix all `Manim/` lint errors so the full lint gate passes
- [ ] T037 [P] Run `uv run --no-sync poe test` including `Source/tests/test_manim_manifest.py` and fix failures
- [x] T038 [P] Compile the report with `uv run --no-sync poe report` and confirm `Report/Report.pdf` is produced
- [ ] T039 Run the full `quickstart.md` validation end to end and fix any gap
- [ ] T040 Open a PR into `main` using `.github/pull_request_template.md`, request review from M1, and coordinate M1's update of completion percentages in `Report/sections/04_team.typ` and the video URL in `Report/main.typ`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Starts immediately.
- **Foundational (Phase 2)**: Depends on Setup; blocks all user stories.
- **User Story 1 (Phase 3)**: Depends on Foundational; no dependency on US2/US3. This is the MVP.
- **User Story 2 (Phase 4)**: Depends on Foundational. Internal order: T013–T016 (shared scene assets) → T017 (manifest test) → T018–T023 (scenes, parallel) → T024 (narration) → T025 (TTS) → T026 (render) → T027 (subtitles) → T028 (assembly) → T029 (QA) → T030 (publish) → T031 (verify).
- **User Story 3 (Phase 5)**: T032 can start after Foundational and continues throughout; T033 and T034 depend on T032 and T025 (TTS tool must be known).
- **Polish (Phase 6)**: Depends on US1, US2, and US3.

### User Story Dependencies

- **US1 (P1)**: Independent; MVP.
- **US2 (P2)**: Independent of US1; reuses no report text. Depends only on its internal scene-data chain.
- **US3 (P3)**: Independent except that final cross-check needs the TTS tool chosen in T025.

### Parallel Opportunities

- Setup: T002 and T003 can run in parallel.
- US2 shared assets: T013, T014, T015 can run in parallel.
- US2 scenes: T018–T023 touch six different files and can run in parallel.
- US3: T032 and T033 touch different files and can run in parallel.
- Polish: T035–T038 touch different files and can run in parallel.
- US1 can run in parallel with US2/US3 once Foundational is done.

---

## Parallel Example: User Story 2 Scenes

```bash
# Six independent scene files can be implemented in parallel:
Task: "Implement Scene 01 in Manim/scenes/intro.py"
Task: "Implement Scene 02 in Manim/scenes/definitions.py"
Task: "Implement Scene 03 in Manim/scenes/reachability.py"
Task: "Implement Scene 04 in Manim/scenes/algorithm.py"
Task: "Implement Scene 05 in Manim/scenes/kdist.py"
Task: "Implement Scene 06 in Manim/scenes/limitations.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational.
3. Complete Phase 3: User Story 1 (report subsection).
4. Validate by compiling the report and reviewing the concept checklist.
5. This is the immediate deadline-critical deliverable; video work can follow.

### Incremental Delivery

1. Setup + Foundational → ready.
2. US1 → MVP: §1.1.2 written and compiled.
3. US2 → six scenes, narration, subtitles, final video, public URL.
4. US3 → AI log and report declaration reconciled.
5. Polish → lint, tests, report build, quickstart, PR review.

### Deferred Video Work

The spec intentionally defers rendering, TTS, assembly, and upload. When the later video session starts, execute T013–T031 in order; T032–T034 and T035–T040 can be completed alongside.

---

## Notes

- `[P]` marks tasks on different files with no incomplete dependencies.
- `[US1]`/`[US2]`/`[US3]` map each task to a spec user story.
- Manifest constraints are quoted from `data-model.md` (six scenes, `sum(target_seconds) ∈ [300, 600]`, ≥99% subtitle coverage, required hashtags).
- Commit after each logical group; do not commit generated `Manim/media/` output.
- Avoid editing M2/M3/M4 owned files except through coordinated PRs.
