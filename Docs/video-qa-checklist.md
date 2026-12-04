# Video QA Checklist — DBSCAN (CSC14005)

Tài liệu này liệt kê những gì đang có trong đồ án và dùng để đối chiếu video với yêu cầu của môn học. Cập nhật lần cuối: **2026-12-03**.

## 1. Kết luận nhanh

| Hạng mục | Trạng thái |
|---|---|
| Video dài 5–10 phút | **Đạt** — 6:36 (396.1 giây) |
| Độ phân giải tối thiểu 1080p, khung 16:9 | **Đạt** — 1920×1080, 16:9, 30 fps |
| Dựng bằng Manim | **Đạt** — 6 scene trong `Manim/scenes/` |
| Hình ảnh tự dựng, không chèn ảnh từ paper | **Đạt** — toàn bộ point cloud/đồ thị được vẽ bằng Manim |
| Trích dẫn trên màn hình + references cuối video | **Đạt** — citation ở từng scene, reference list ở scene 06 |
| Thuyết minh | **Đạt** — AI voice `edge-tts` (`en-US-GuyNeural`) |
| Phụ đề xuyên suốt | **Đạt** — burn-in + SRT, coverage 99.33% |
| Đăng tải công khai + hashtag bắt buộc | **Chưa đạt** — chưa upload; `url.txt` vẫn là placeholder |
| Mã nguồn Manim chạy được | **Đạt** — đã render lại toàn bộ 6 scene |
| Khai báo AI | **Đạt** — `Docs/ai-usage/M5.md` + `Report/sections/05_ai_use.typ` |

**Kết luận:** video đã đạt các yêu cầu kỹ thuật và nội dung chính. Việc còn thiếu duy nhất để nộp là **upload public và cập nhật URL thật**.

## 2. File video và media

| File | Mô tả |
|---|---|
| `Manim/media/final.mp4` | Bản final có phụ đề burn-in |
| `Manim/media/final_soft.mp4` | Bản final có subtitle track rời (`mov_text`) |
| `Manim/subtitles/full.srt` | Phụ đề hợp nhất, 84 cue |
| `Manim/audio/scene01.mp3` … `scene06.mp3` | Narration từng scene |
| `Manim/audio/scene01.srt` … `scene06.srt` | Phụ đề gốc từng scene |
| `Manim/audio/scene01.txt` … `scene06.txt` | Text narration từng scene |

Thông số `final.mp4`:

```text
Duration : 396.133 s (6:36)
Video    : H.264, 1920x1080, 30 fps, yuv420p
Audio    : AAC, 44100 Hz, stereo, ≈ -16.1 LUFS
Subtitle : burn-in; bản final_soft.mp4 có thêm mov_text
```

## 3. Bản đồ 6 scene

| Scene | Thời gian | Nội dung | Citation |
|---|---|---|---|
| 01 | 0:00–0:47 | Vì sao k-means/CLARANS sai với hình cong và noise; so sánh với DBSCAN | Ester et al. 1996; Ng & Han 2002 |
| 02 | 0:47–1:54 | Epsilon-neighborhood; core / border / noise | Ester et al. 1996, Definitions 1–3 |
| 03 | 1:54–3:02 | Direct reachability, density-reachability, density-connectivity | Ester et al. 1996, Definitions 3–7, Lemmas 1–2 |
| 04 | 3:02–4:13 | RegionQuery, seed queue, ExpandCluster | Ester et al. 1996, Section 4.1 |
| 05 | 4:13–5:16 | Sorted 4-dist graph, knee, chọn Eps ≈ 0.025 | Ester et al. 1996, Section 4.2 |
| 06 | 5:16–6:36 | Reproduction results, varying density, distance concentration, OPTICS/HDBSCAN, references | Ester et al. 1996; Ng & Han 2002; Beckmann et al. 1990; Ankerst et al. 1999; Pedregosa et al. 2011; Campello et al. 2013 |

## 4. Đối chiếu yêu cầu môn học

Nguồn: `Docs/ML - Course Project.pdf`, mục **Phần video trực quan hóa**.

### 4.1. Thời lượng và định dạng

- [x] Video dài **5–10 phút** → 6:36.
- [x] Độ phân giải **tối thiểu 1080p** → 1920×1080.
- [x] Khung hình **16:9** cho YouTube/Facebook.
- [x] Định dạng file phát được phổ biến → MP4/H.264/AAC.
- [x] Có hậu kỳ bằng `ffmpeg` (concat, mux audio, burn subtitle).

### 4.2. Nội dung và hình ảnh

- [x] Trình bày **ý tưởng chính của paper** (không cần bao quát toàn bộ report).
- [x] Mô phỏng bằng **Manim**: point cloud, neighborhood, arrows, algorithm growth, k-dist graph.
- [x] Hạn chế nhồi chữ: mỗi scene có hình minh họa và text ngắn.
- [x] **Không chèn ảnh từ paper**; mọi hình đều được dựng lại bằng Manim.
- [x] Citation xuất hiện **trên màn hình tại thời điểm sử dụng**.
- [x] Danh mục references ở **cuối video** (scene 06).
- [ ] Nhạc nền: **không bắt buộc**; bản hiện tại không có nhạc nền. Nếu muốn tăng điểm trình bày, có thể thêm nhạc bản quyền hợp lệ với âm lượng nhỏ.

### 4.3. Thuyết minh và phụ đề

- [x] Có thuyết minh bằng AI Voice (`edge-tts`, `en-US-GuyNeural`).
- [x] Giọng đọc rõ, khớp với timeline từng scene.
- [x] Ngôn ngữ thuyết minh: tiếng Anh (môn học cho phép tự chọn).
- [x] **Phụ đề xuyên suốt** video.
- [x] Có cả bản burn-in và file `.srt` rời.
- [x] Coverage phụ đề **99.33%** runtime (yêu cầu nội bộ ≥99%).

### 4.4. Đăng tải

- [ ] Video được đăng **công khai** trên mạng xã hội.
- [ ] Có đủ hashtag: `#fithcmus #machinelearning #ai #ml`.
- [ ] `url.txt` chứa URL public thật (hiện vẫn là placeholder).
- [ ] `Report/main.typ` cập nhật Video URL sau khi upload.

## 5. Những gì đang có trong đồ án

### 5.1. Tài liệu và hồ sơ

| Đường dẫn | Nội dung |
|---|---|
| `Docs/ML - Course Project.pdf` | Đề bài, rubric, yêu cầu video và cấu trúc nộp |
| `Docs/dbscan.pdf` | Paper gốc Ester et al., KDD-96 |
| `Docs/ai-usage/M1.md` … `M5.md` | Nhật ký AI usage từng thành viên |
| `AGENTS.md` | Quy ước nhóm, ownership, verification gate |

### 5.2. Report

| Đường dẫn | Nội dung |
|---|---|
| `Report/main.typ` | File Typst chính, title block, outline, bibliography |
| `Report/sections/01_theory.typ` | Lý thuyết, core method, evaluation |
| `Report/sections/02_reproduction.typ` | Tái lập thực nghiệm DB1–3, runtime |
| `Report/sections/03_bonus.typ` | Phần bonus/limitations |
| `Report/sections/04_team.typ` | Kế hoạch và phân công nhóm |
| `Report/sections/05_ai_use.typ` | Khai báo AI tools |
| `Report/refs.bib` | BibTeX references |
| `Report/Report.pdf` | PDF đã compile |

### 5.3. Source và kết quả thực nghiệm

| Đường dẫn | Nội dung |
|---|---|
| `Source/src/dbscan_repro/dbscan.py` | DBSCAN from scratch (brute + KD-tree) |
| `Source/src/dbscan_repro/clarans.py` | CLARANS baseline |
| `Source/src/dbscan_repro/datasets.py` | DB1–3 và spatial scaling substitute |
| `Source/src/dbscan_repro/kdist.py` | Sorted k-dist và Eps heuristics |
| `Source/src/dbscan_repro/metrics.py` | ARI, NMI, noise ratio, runtime |
| `Source/experiments/01_effectiveness.py` | DBSCAN vs CLARANS |
| `Source/experiments/02_kdist.py` | k-dist graphs |
| `Source/experiments/03_runtime.py` | Runtime scaling |
| `Source/experiments/04_limitations.py` | Limitation/sensitivity experiments |
| `Source/results/` | CSV, PNG, metadata của các experiment |
| `Source/tests/test_dbscan.py` | Unit + sklearn equivalence tests |
| `Source/tests/test_smoke.py` | Smoke tests |
| `Source/tests/test_manim_manifest.py` | Validate manifest/CSV/citation cho video |

### 5.4. Manim

| Đường dẫn | Nội dung |
|---|---|
| `Manim/scenes/theme.py` | Màu, font, helper đọc CSV, citation, timing |
| `Manim/scenes/manifest.json` | 6 scene, class, data assets, citations, status |
| `Manim/scenes/durations.json` | Thời lượng thực của từng scene |
| `Manim/scenes/intro.py` | Scene 01 |
| `Manim/scenes/definitions.py` | Scene 02 |
| `Manim/scenes/reachability.py` | Scene 03 |
| `Manim/scenes/algorithm.py` | Scene 04 |
| `Manim/scenes/kdist.py` | Scene 05 |
| `Manim/scenes/limitations.py` | Scene 06 |
| `Manim/assets/scene_data/*.csv` | Data seed 42 cho các scene |
| `Manim/scripts/export_scene_data.py` | Xuất CSV từ `Source` |
| `Manim/scripts/assemble_video.py` | Tính timing, merge SRT, cập nhật manifest |
| `Manim/script.md` | Storyboard + narration cuối |
| `Manim/README.md` | Hướng dẫn render, TTS, assembly |
| `Manim/audio/` | MP3 + SRT + text từng scene |
| `Manim/subtitles/full.srt` | Phụ đề hợp nhất |
| `Manim/media/final.mp4` | Video final burn-in |
| `Manim/media/final_soft.mp4` | Video final có subtitle track |

### 5.5. File nộp bài

| Đường dẫn | Trạng thái |
|---|---|
| `Source/` | Có |
| `Manim/` | Có |
| `Report/Report.pdf` | Có |
| `url.txt` | **Chưa có URL thật** |
| Tên file nộp `MSSV1_MSSV2_...` | Chưa tạo file nén cuối |

## 6. Cách tự kiểm tra video

### 6.1. Kiểm tra thông số

```bash
ffprobe -v error \
  -show_entries format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate \
  -of default=nw=1 Manim/media/final.mp4
```

Kỳ vọng:

```text
width=1920
height=1080
r_frame_rate=30/1
duration≈396.1
```

### 6.2. Kiểm tra phụ đề

```bash
python - <<'PY'
import srt
from pathlib import Path
cues = list(srt.parse(Path("Manim/subtitles/full.srt").read_text()))
total = 396.133
covered = sum((c.end - c.start).total_seconds() for c in cues)
print("cues:", len(cues))
print("coverage:", covered / total * 100)
PY
```

Kỳ vọng: khoảng **84 cue**, coverage **>99%**.

### 6.3. Xem video

```bash
mpv Manim/media/final.mp4
# hoặc
xdg-open Manim/media/final.mp4
```

Khi xem, kiểm tra nhanh:

- [ ] Đủ 6 scene, chuyển cảnh mượt.
- [ ] Giọng đọc khớp hình, không bị cắt.
- [ ] Phụ đề đọc được, không che nội dung chính.
- [ ] Citation xuất hiện ở từng scene.
- [ ] Scene 06 có references.
- [ ] Không thấy ảnh screenshot từ paper.
- [ ] Âm lượng ổn định, không clipping.

### 6.4. Kiểm tra code và test

```bash
uv run --no-sync poe lint
uv run --no-sync poe test
```

Kết quả hiện tại:

```text
ruff: All checks passed!
pytest: 39 passed
```

## 7. Việc còn lại trước khi nộp

- [ ] Upload `Manim/media/final.mp4` lên YouTube/Facebook ở chế độ **Public**.
- [ ] Thêm hashtag `#fithcmus #machinelearning #ai #ml` vào title/description.
- [ ] Dán URL public vào `url.txt` (chỉ một URL, bỏ comment/placeholder).
- [ ] Nhờ M1 cập nhật `Report/main.typ` mục **Video URL**.
- [ ] Đóng gói file nộp theo mẫu `MSSV1_MSSV2_...` hoặc nộp link Google Drive nếu >25MB.
- [ ] Kiểm tra lại các mục report còn TODO: §1.1.1, §1.1.3 (M1), course links/`03_bonus.typ` (M4), `04_team.typ` còn `TBD`.

## 8. Ghi chú kỹ thuật

- Manim được render bằng môi trường Python 3.12 riêng vì Python 3.13 trên máy host thiếu header để build `pycairo`.
- Video render ở **30 fps**; môn học chỉ yêu cầu tối thiểu 1080p, không bắt buộc 60 fps.
- `Manim/media/` bị gitignore; file video final nằm local, không commit vào repo.
- Bản `final_soft.mp4` có subtitle track rời; bản `final.mp4` đã burn phụ đề trực tiếp.
