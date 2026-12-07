# 07 — Nguồn và cách kiểm tra

## 1. Nguồn chính

| Nguồn | Đường dẫn / thông tin |
|---|---|
| Paper gốc | `Docs/dbscan.pdf` — Ester et al., KDD-96 |
| Đề bài/rubric | `Docs/ML - Course Project.pdf` |
| Report | `Report/main.typ`, `Report/sections/*.typ`, `Report/Report.pdf` |
| Code DBSCAN | `Source/src/dbscan_repro/dbscan.py` |
| Code k-dist | `Source/src/dbscan_repro/kdist.py` |
| Code CLARANS | `Source/src/dbscan_repro/clarans.py` |
| Kết quả | `Source/results/*.csv`, `*.png`, `*.json` |
| Video | `Manim/media/final.mp4`, `Manim/media/final_soft.mp4` |
| Checklist video | `Docs/video-qa-checklist.md` |

## 2. References

### Paper chính

Ester, M., Kriegel, H.-P., Sander, J., & Xu, X. (1996). *A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise.* KDD-96, pp. 226–231.

### CLARANS

Ng, R. T., & Han, J. (2002). *CLARANS: A Method for Clustering Objects for Spatial Data Mining.* IEEE TKDE, 14(5), 1003–1016.

### R*-tree

Beckmann, N., Kriegel, H.-P., Schneider, R., & Seeger, B. (1990). *The R\*-tree: An Efficient and Robust Access Method for Points and Rectangles.* ACM SIGMOD, pp. 322–331.

### scikit-learn

Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python.* JMLR, 12, 2825–2830.

### OPTICS

Ankerst, M., Breunig, M. M., Kriegel, H.-P., & Sander, J. (1999). *OPTICS: Ordering Points To Identify the Clustering Structure.* SIGMOD.

## 3. File nguồn theo vai trò

### 3.1. Report

```text
Report/main.typ
Report/sections/01_theory.typ
Report/sections/02_reproduction.typ
Report/sections/03_bonus.typ
Report/sections/04_team.typ
Report/sections/05_ai_use.typ
Report/refs.bib
```

### 3.2. Source

```text
Source/src/dbscan_repro/dbscan.py
Source/src/dbscan_repro/kdist.py
Source/src/dbscan_repro/clarans.py
Source/src/dbscan_repro/datasets.py
Source/src/dbscan_repro/metrics.py
Source/src/dbscan_repro/config.py
Source/experiments/01_effectiveness.py
Source/experiments/02_kdist.py
Source/experiments/03_runtime.py
Source/experiments/04_limitations.py
Source/experiments/configs/default.yaml
Source/tests/test_dbscan.py
Source/tests/test_smoke.py
Source/tests/test_manim_manifest.py
```

### 3.3. Manim

```text
Manim/scenes/theme.py
Manim/scenes/manifest.json
Manim/scenes/durations.json
Manim/scenes/intro.py
Manim/scenes/definitions.py
Manim/scenes/reachability.py
Manim/scenes/algorithm.py
Manim/scenes/kdist.py
Manim/scenes/limitations.py
Manim/scripts/export_scene_data.py
Manim/scripts/generate_voiceover.py
Manim/scripts/generate_bgm.py
Manim/scripts/render_all.py
Manim/assets/scene_data/*.csv
Manim/audio/scene01.mp3 … scene06.mp3
Manim/audio/scene01.srt … scene06.srt
Manim/audio/beats.json
Manim/subtitles/full.srt
Manim/script.md
Manim/README.md
```

## 4. Lệnh kiểm tra nhanh

### 4.1. Lint và test

```bash
uv sync --package dbscan-repro --group dev
uv run --no-sync poe lint
uv run --no-sync poe test
```

Kỳ vọng hiện tại:

```text
ruff: All checks passed!
pytest: 39 passed
```

### 4.2. Chạy lại thực nghiệm

```bash
uv run --no-sync poe exp-01
uv run --no-sync poe exp-02
uv run --no-sync poe exp-03
uv run --no-sync poe exp-04
```

Kết quả ghi vào `Source/results/`.

### 4.3. Kiểm tra video

```bash
ffprobe -v error \
  -show_entries format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate \
  -of default=nw=1 Manim/media/final.mp4
```

Kỳ vọng:

```text
1920x1080
30 fps
duration ≈ 502.3 s
audio AAC
```

### 4.4. Kiểm tra subtitle coverage

```bash
python - <<'PY'
import srt
from pathlib import Path
cues = list(srt.parse(Path("Manim/subtitles/full.srt").read_text()))
total = 502.265
covered = sum((c.end - c.start).total_seconds() for c in cues)
print("cues:", len(cues))
print("coverage:", covered / total * 100)
PY
```

Kỳ vọng:

```text
cues: 115
coverage: ~97.4% (gap lớn nhất ~0.7 s)
```

### 4.5. Compile report

```bash
typst compile Report/main.typ Report/Report.pdf
```

Nếu thiếu `typst`, cài theo hướng dẫn trong `README.md` ở root.

## 5. Những điểm dễ nhầm khi bảo vệ

### 5.1. “DBSCAN cần biết số cụm không?”

**Không.** DBSCAN cần `Eps` và `MinPts`, không cần `k`. Số cụm do dữ liệu quyết định.

### 5.2. “`N_Eps(p)` có tính `p` không?”

**Có.** Paper tính cả `p` vì `dist(p,p)=0 ≤ Eps`. Code cũng vậy.

### 5.3. “`k-dist` có tính `p` không?”

**Không.** `k-dist` là khoảng cách đến láng giềng thứ `k`. Với `MinPts=4`, `Eps=4-dist` cho lân cận chứa 5 điểm.

### 5.4. “Border point có mở rộng cụm không?”

**Không.** Chỉ core point mới mở rộng. Border point chỉ được gán nhãn.

### 5.5. “DBSCAN có phải là single-linkage không?”

**Không.** Single-linkage nối qua khoảng cách nhỏ nhất, có thể chaining. DBSCAN yêu cầu các bước đi qua core point; border point không mở rộng, nên chặn chaining.

### 5.6. “DB1–DB3 có phải dữ liệu gốc của paper không?”

**Không.** Đây là synthetic analogues do repo tạo, seed 42. Không có tọa độ gốc.

### 5.7. “SEQUOIA 2000 có được tái lập chính xác không?”

**Không.** Repo dùng 2D spatial substitute. Chỉ so sánh scaling trend/ratio.

### 5.8. “Vì sao CLARANS trong repo nhanh hơn DBSCAN?”

Vì CLARANS trong repo chỉ chạy:

- 1 local search,
- tối đa 40 neighbor,
- vector hóa NumPy.

Paper dùng implementation và budget khác. Không kết luận CLARANS nhanh hơn về bản chất.

### 5.9. “Vì sao DB3 dùng Eps 0.04 dù k-dist gợi ý 0.0291?”

Vì knee tự động không tách tốt hai vòng; cần quan sát partition. Đây là ví dụ k-dist chỉ là heuristic.

### 5.10. “Video có cần 60 fps không?”

**Không.** Môn học yêu cầu tối thiểu 1080p. Video hiện tại 1080p30.

### 5.11. “Video có nhạc nền không?”

**Không.** Nhạc nền là optional. Nếu thêm, phải đảm bảo bản quyền và không lấn narration.

### 5.12. “Video đã nộp được chưa?”

Đã upload public tại `https://youtu.be/-XXPGnlf7MY` (bản 8:22). Đã cập nhật `url.txt`, `Report/main.typ` và gói nộp bài.

## 6. Trạng thái các phần của đồ án

| Phần | Trạng thái |
|---|---|
| Source DBSCAN/CLARANS | Có, test pass |
| Experiments 01–03 | Có kết quả |
| Experiment 04 (bonus) | Chưa hoàn thiện; `03_bonus.typ` còn TODO |
| Report §1.1.2 core method | Đã viết |
| Report §1.1.1, §1.1.3 | Còn TODO của M1 |
| Report course links | Còn TODO của M4 |
| Report team table | Còn `TBD` |
| Video | Đã render, đạt yêu cầu kỹ thuật |
| Upload public | Đã có URL public |
| `url.txt` | Đã có URL public |
| AI usage M5 | Đã log coding + TTS |

## 7. Cách đọc folder này

- Muốn ôn nhanh: đọc `README.md`.
- Muốn hiểu thuật toán: đọc `02-thuat-toan-va-dinh-nghia.md`.
- Muốn nắm số liệu: đọc `04-tai-lap-thuc-nghiem.md`.
- Muốn kiểm tra video: đọc `06-video-manim.md` và `Docs/video-qa-checklist.md`.
- Muốn chuẩn bị bảo vệ: đọc mục 5 của file này.
