# Feature Specification: M5 Report Section, Visualization Video, and AI Disclosure

**Feature Branch**: `feat/m5-report-video-plan`

**Created**: 2026-12-01

**Status**: Draft

**Input**: User description: "tạo plan cho tôi 1 2 5 tạo video tôi sẽ làm sau switch sang nhánh khác"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Author the DBSCAN Core-Method Report Section (Priority: P1)

As M5, I need the report's core-method subsection to explain the DBSCAN idea in the team's own words so that a reader can understand the neighborhoods, density notions, cluster definitions, key lemmas, and complexity without opening the original paper.

**Why this priority**: The written report is worth 40% of the course grade, and §1.1.2 is an explicit mandatory theory section currently blocked on M5. It can be completed independently of the video.

**Independent Test**: Read only the core-method subsection and confirm that every required concept (Eps-neighborhood, core condition, the three density relations, cluster/noise definitions, Lemmas 1–2, time/space complexity, CLARANS comparison) is present, uses one consistent notation, and cites the paper. Compile the report to confirm the subsection builds without errors.

**Acceptance Scenarios**:

1. **Given** the report source with an empty core-method subsection, **When** M5 writes the subsection, **Then** it appears between the paper-motivation and course-connection subsections and compiles cleanly.
2. **Given** the written subsection, **When** a reader checks it against the paper, **Then** each formal definition matches Ester et al. (KDD-96) and every symbol is explained in plain language.
3. **Given** the lemmas and complexity discussion, **When** a reader checks them, **Then** both lemmas are stated with intuitive interpretation and the O(n²) brute-force versus O(n log n) indexed behavior is compared against CLARANS.

---

### User Story 2 - Produce the Manim Visualization Video (Priority: P2)

As M5, I need a 5–10 minute, 1080p, 16:9 English-narrated visualization video built with Manim that explains the paper's main idea, carries on-screen citations, includes subtitles throughout, and is published publicly with the required hashtags.

**Why this priority**: The video is worth 40% of the course grade and is the deliverable with the longest lead time. Its execution is intentionally deferred to a later working session, but its requirements and scene plan must be fixed now so work can start immediately.

**Independent Test**: Watch the exported video end to end and confirm all six scenes are present, original visuals are used, citations appear on screen, subtitles run continuously, narration matches the visuals, total length is 5–10 minutes, and the public URL plus required hashtags are recorded.

**Acceptance Scenarios**:

1. **Given** the storyboard, **When** the video is produced, **Then** it contains scenes for motivation, definitions, density relations, algorithm expansion, k-dist Eps selection, and limitations/wrap-up.
2. **Given** any visual copied from the paper, **When** the video is reviewed, **Then** the review fails: all visuals must be rebuilt in Manim and citation text must appear on screen when a source is referenced.
3. **Given** the finished video, **When** it is published, **Then** it is public, has the required hashtags, and its URL is stored in `url.txt`.
4. **Given** the finished video, **When** it is measured, **Then** it is between 5 and 10 minutes at 1080p or higher with subtitles covering the full runtime.

---

### User Story 3 - Maintain AI Usage and Contribution Records (Priority: P3)

As M5, I need every AI-assisted session and generated asset (coding assistant and text-to-speech) recorded with date, tool, and prompt, and summarized in the report's AI declaration, so the project meets the course disclosure rules.

**Why this priority**: Disclosure is a mandatory compliance item and is quick to complete, but it depends on knowing the tools used for Story 2.

**Independent Test**: Open M5's AI log and the report AI-declaration table; confirm that every session has the three required fields, the TTS tool is named, and no placeholder text remains.

**Acceptance Scenarios**:

1. **Given** a completed AI-assisted session, **When** the session ends, **Then** an entry with Date, Tool, and Prompt is appended to the M5 log.
2. **Given** the report AI declaration, **When** it is reviewed, **Then** it lists the coding assistant and the chosen TTS tool with purpose and owner, and no "TBD" placeholder remains.

---

### Edge Cases

- If Typst is unavailable locally, the subsection must still be structurally reviewable and the CI report build must remain the compilation gate.
- If Manim system dependencies are unavailable, scene code must still pass lint and the render must be rescheduled, not silently skipped from the final submission.
- If a TTS voice mispronounces technical terms (Eps, MinPts, k-dist, CLARANS), the narration script must be adjusted and the affected audio re-generated.
- If the assembled video exceeds 10 minutes, scenes must be trimmed while preserving every required concept.
- If an on-screen citation would overflow a scene, a short in-scene citation plus an end-of-video reference list must be used.
- If the video's claims about runtime or limitations conflict with M3/M4 results, the video must defer to the report's measured values.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The report MUST include a core-method subsection covering the Eps-neighborhood, the core-point condition, and the difference between core, border, and noise points.
- **FR-002**: The subsection MUST define direct density-reachability, density-reachability, and density-connectivity, plus formal cluster and noise definitions, using one consistent notation.
- **FR-003**: The subsection MUST state Lemmas 1 and 2 with an intuitive interpretation and their scope of applicability, without requiring full proofs.
- **FR-004**: The subsection MUST explain time and space complexity, including brute-force versus spatial-index behavior, and compare it with the CLARANS baseline.
- **FR-005**: Every formal claim about the method MUST cite the source paper, and all citation keys MUST resolve when the report is built.
- **FR-006**: The video MUST contain six scenes: motivation, definitions, density relations, algorithm expansion, k-dist Eps selection, and limitations with wrap-up.
- **FR-007**: Every visual in the video MUST be original Manim output (no paper screenshots), and each referenced source MUST be cited on screen when used.
- **FR-008**: The video MUST have narration synchronized to the visuals and subtitles covering the entire runtime.
- **FR-009**: The video MUST be 5–10 minutes long, at least 1080p, with a 16:9 frame.
- **FR-010**: The finished video MUST be published publicly with the hashtags `#fithcmus #machinelearning #ai #ml`, and its URL MUST be stored in `url.txt`.
- **FR-011**: Every M5 AI-assisted session MUST be logged with Date, Tool, and Prompt, including text-to-speech generation.
- **FR-012**: The report AI-declaration table MUST name each AI tool used by M5, its purpose, and the owner, with no placeholder remaining.
- **FR-013**: The project MUST pass its lint gate and, when the report is changed, its report-compilation gate.

### Key Entities *(include if feature involves data)*

- **Report Core-Method Subsection**: The written theory block owned by M5, containing definitions, lemmas, complexity analysis, and citations.
- **Manim Scene**: One of six self-contained visual segments, each with a topic, target duration, visual elements, and on-screen citation.
- **Narration and Subtitle Track**: The English voiceover plus the full-runtime subtitle timing that follows the scenes.
- **AI Usage Entry**: A dated record with tool and prompt, kept per session in M5's log.
- **Video Publication Record**: The public URL, platform, hashtags, and visibility status of the uploaded video.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The report builds successfully with zero compilation errors after the new subsection is added.
- **SC-002**: The core-method subsection covers 100% of the required concept checklist (neighborhood, core condition, three density relations, cluster/noise definitions, two lemmas, time/space complexity, CLARANS comparison).
- **SC-003**: The video runtime is between 5 and 10 minutes (target 7–8 minutes).
- **SC-004**: The video contains all six planned scenes rendered at 1080p or higher in a 16:9 frame.
- **SC-005**: Subtitles are present for 100% of the video runtime.
- **SC-006**: 100% of referenced external sources have an on-screen citation and appear in the final reference list.
- **SC-007**: The public video URL resolves without login, and the required hashtags are present in the publication text.
- **SC-008**: 100% of M5 AI-assisted sessions have complete Date, Tool, and Prompt entries, and the report AI-declaration table contains no placeholder text.

## Assumptions

- The user is M5, Văn Phú Đức (24127346), and items "1, 2, 5" refer to the earlier M5 checklist: (1) the §1.1.2 core-method report section, (2) the Manim video, and (5) AI-usage and administrative records.
- Creating the video is deferred to a later implementation session; this specification fixes its requirements and scene plan now but does not render or upload it in this session.
- English narration is used, consistent with the project's locked language decision and agent contract.
- The report is authored in Typst, and the video is authored with Manim, because both are mandated by the course and existing project setup.
- The existing DBSCAN implementation, synthetic datasets, metrics, and experiment results from M2/M3 are stable and may be reused for the video without re-running experiments.
- The final video is horizontal 16:9 for YouTube/Facebook; a vertical 9:16 cut is out of scope.
- The project freeze is 2026-12-12 and the submission deadline is 2026-12-13 23:59, so the video must be produced before the freeze.
- Reimplementing algorithms, changing experiment results, and the bonus limitation study belong to M2/M3/M4 and are out of scope for this feature.
