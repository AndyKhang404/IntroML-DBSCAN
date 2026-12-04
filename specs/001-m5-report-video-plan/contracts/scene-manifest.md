# Contract — Scene Manifest

**Artifact**: `Manim/scenes/manifest.json`
**Consumers**: scene authoring, assembly script, manifest validation test, video QA.

## Shape

```json
{
  "video": {
    "title": "DBSCAN: Density-Based Clustering",
    "language": "en",
    "aspect_ratio": "16:9",
    "resolution": "1920x1080",
    "fps": 60,
    "source_paper": "ester1996dbscan"
  },
  "scenes": [
    {
      "id": "01",
      "file": "intro.py",
      "class": "IntroScene",
      "title": "Why density-based clustering",
      "target_seconds": 60,
      "actual_seconds": null,
      "data_assets": [],
      "citations": ["ester1996dbscan"],
      "status": "planned"
    }
  ]
}
```

## Required scene ids and classes

| id | file | class | target_seconds |
|---|---|---|---|
| `01` | `intro.py` | `IntroScene` | 60 |
| `02` | `definitions.py` | `DefinitionsScene` | 90 |
| `03` | `reachability.py` | `ReachabilityScene` | 90 |
| `04` | `algorithm.py` | `AlgorithmScene` | 90 |
| `05` | `kdist.py` | `KDistScene` | 60 |
| `06` | `limitations.py` | `LimitationsScene` | 60 |

## Invariants

1. Exactly six scenes; ids unique and ordered `01`–`06`.
2. Every `file` exists under `Manim/scenes/` and defines the named `class`.
3. `sum(target_seconds)` is between 300 and 600.
4. Every `data_assets` path exists under `Manim/assets/scene_data/`.
5. Every `citations` key resolves in `Report/refs.bib` or the video reference list.
6. `actual_seconds` is `null` until the scene is rendered, then a positive number.
7. `status` is one of `planned`, `scripted`, `coded`, `previewed`, `rendered`, `narrated`, `assembled`.
8. No scene entry may reference a raster image copied from the paper.

## Change policy

The manifest is the single source of truth for scene identity. Renaming a scene file or class requires updating the manifest and the validation test in the same change.
