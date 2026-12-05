# Video Storyboard & Narration Script

- **Target length**: 5–10 minutes (delivered ~8:20, 39 beat-synchronized segments)
- **Format**: 1080p30, 16:9 (YouTube / Facebook)
- **Language**: English narration (`edge-tts`, `en-US-AndrewMultilingualNeural`, rate `+7%`) + original procedural ambient background music (`Manim/audio/bgm.wav`, copyright-free) + burn-in & soft `.srt` subtitles
- **Required hashtags**: `#fithcmus #machinelearning #ai #ml`
- **Visual style**: 3Blue1Brown-inspired dark-slate coordinate plane, color-coded LaTeX (`MathTex`), continuous `ValueTracker` geometry, luminous halos, minimal on-screen text, and beat-accurate audio synchronization (`BeatScene`). All figures are generated in Manim with on-screen citations and a closing reference card.

## Scene Breakdown

| Scene | File | Topic | Beats |
|---|---|---|---|
| 01 | `scenes/intro.py` | Motivation: Voronoi convex splits vs. density wave & title | 6 |
| 02 | `scenes/definitions.py` | $\varepsilon$-neighborhood, live neighbor count, Core / Border / Noise | 7 |
| 03 | `scenes/reachability.py` | Direct reachability, asymmetry, chains, connectivity & Lemmas 1–2 | 6 |
| 04 | `scenes/algorithm.py` | Live `RegionQuery` + Seed Queue trace, Brute-force vs. KD-tree/R*-tree | 7 |
| 05 | `scenes/kdist.py` | Geometric $k$-dist intuition & real DB2 sorted $4$-dist knee | 6 |
| 06 | `scenes/limitations.py` | Reproduction ARI bars, varying density, high-D contrast, OPTICS/HDBSCAN & refs | 7 |

## Regeneration Workflow

```bash
# 1. Generate all 39 neural voiceover beats, per-scene audio, beats.json & SRTs
uv run --no-sync python Manim/scripts/generate_voiceover.py

# 2. Generate original copyright-free ambient background music
uv run --no-sync python Manim/scripts/generate_bgm.py --duration 551.0 --out Manim/audio/bgm.wav

# 3. Render all 6 scenes at 1080p30 and assemble final.mp4 (burned-in) & final_soft.mp4
uv run --no-sync python Manim/scripts/render_all.py --quality h --workers 2
```

The exact spoken text for every beat lives in `Manim/scripts/narration_script.py` and is exported per scene to `Manim/audio/scene01.txt` … `scene06.txt`.