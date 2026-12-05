= Declaration of AI Tool Usage
// Owner: M1 (with inputs from all members)

In accordance with CSC14005 academic integrity guidelines, all AI-assisted coding and documentation sessions are logged per member in `Docs/ai-usage/M1.md` through `M5.md` and summarized below.

#figure(
  table(
    columns: (1.2fr, 2.3fr, 0.7fr),
    align: (left, left, center),
    inset: 4pt,
    [*AI Tool*], [*Purpose of Use*], [*Used By*],
    [AI Coding Assistant (Antigravity)], [Project scaffolding (`uv` workspace, Typst template, CI skeleton), experiment result audit, OPTICS/HDBSCAN comparison, unit/CLI tests, and completion of Report §1.1, §1.2.1–§1.2.2, §1.2.4, §1.2.6, §1.3, and integration], [M1],
    [OpenCode (DeepSeek V4.1 Flash)], [Planning and implementing from-scratch `DBSCANScratch` (brute + KD-tree), `kdist.py` heuristics, `scikit-learn` equivalence tests, and Report §2.2 code analysis], [M2],
    [Codex (GPT-6)], [Planning and implementing `CLARANS`, synthetic DB1–3, 2D SEQUOIA substitute, metrics/plotting helpers, experiments `01`–`03`, and Report §2.1 & §2.3], [M3],
    [OpenAI Codex], [Implementing `04_limitations.py` (varying density, high-dimensional contrast, sensitivity grid, Palmer Penguins), Report §1.2.7 course links, and §3 bonus write-up], [M4],
    [OpenCode (DeepSeek V4.1 Flash)], [M5 specification and planning, drafting Report §1.2.3–§1.2.5 (definitions, lemmas, complexity, CLARANS comparison), and implementing the full six-scene Manim video pipeline], [M5],
    [AI Voice / TTS (`edge-tts` 7.4.2, `en-US-GuyNeural`)], [English narration and subtitle timing for the six-scene Manim visualization video], [M5],
  ),
  caption: [Summary of AI tools and usage purposes across team members.],
) <tbl:ai-use>
