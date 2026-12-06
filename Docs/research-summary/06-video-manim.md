# 06 — Video Manim

## 1. Mục tiêu video

Video dài **5–10 phút**, trình bày lại **ý tưởng chính** của paper DBSCAN bằng Manim. Video không cần bao quát toàn bộ report; trọng tâm là:

- Vì sao cần density-based clustering.
- Các định nghĩa core/border/noise.
- Ba quan hệ density.
- Cách thuật toán mở rộng cụm.
- Cách chọn `Eps` bằng k-dist.
- Hạn chế và hướng mở rộng.

## 2. Thông số video

| Thuộc tính | Giá trị |
|---|---|
| File burn-in | `Manim/media/final.mp4` |
| File subtitle track | `Manim/media/final_soft.mp4` |
| Thời lượng | **8:22** (502.27 giây) |
| Độ phân giải | 1920×1080 |
| Tỉ lệ | 16:9 |
| FPS | 30 |
| Video codec | H.264 / yuv420p |
| Audio | AAC, 48 kHz, stereo (narration + ambient BGM) |
| Narration | `edge-tts`, voice `en-US-AndrewMultilingualNeural`, rate `+7%` |
| Phụ đề | Burn-in + `Manim/subtitles/full.srt` |
| Số cue phụ đề | 115 |
| Coverage | 97.4% runtime (gap lớn nhất ~0.7 s) |

> Bản public hiện tại https://youtu.be/hRRClo_x6BM vẫn là bản cũ 6:36; cần
> upload lại bản 8:22.

## 3. Storyboard 6 scene

| Scene | Thời gian | Nội dung | File |
|---|---|---|---|
| 01 | 0:00–1:11 | Vì sao k-means/CLARANS sai với hình cong và noise | `Manim/scenes/intro.py` |
| 02 | 1:11–2:22 | Epsilon-neighborhood, core / border / noise | `Manim/scenes/definitions.py` |
| 03 | 2:22–3:50 | Direct reachability, density-reachability, density-connectivity | `Manim/scenes/reachability.py` |
| 04 | 3:50–5:24 | RegionQuery, queue, ExpandCluster | `Manim/scenes/algorithm.py` |
| 05 | 5:24–6:42 | Sorted 4-dist, knee, chọn Eps ≈ 0.025 | `Manim/scenes/kdist.py` |
| 06 | 6:42–8:22 | Reproduction results, varying density, high-dimensional, OPTICS/HDBSCAN, references | `Manim/scenes/limitations.py` |

![Tổng quan 6 scene](images/00_scene_overview.png)

### Scene 01 — Motivation

![Scene 01](images/scene01_intro.png)

- Cùng một tập điểm DB2.
- Bên trái: k-means/CLARANS chia bằng một mặt phẳng → cắt đôi hai cung.
- Bên phải: DBSCAN giữ được hai cung và tách noise.
- Citation: Ester et al. 1996; Ng & Han 2002.

### Scene 02 — Definitions

![Scene 02](images/scene02_definitions.png)

- Vẽ `N_Eps(p)`.
- Tô màu core (teal), border (orange), noise (grey).
- Công thức:
  - `N_Eps(p) = {q ∈ D | dist(p,q) ≤ Eps}`
  - `p core ⇔ |N_Eps(p)| ≥ MinPts`
- Citation: Ester et al. 1996, Definitions 1–3.

### Scene 03 — Reachability

![Scene 03](images/scene03_reachability.png)

- `q → p`: directly density-reachable.
- `q → p → r`: density-reachable.
- `p` và `s`: density-connected qua core `o`.
- Citation: Ester et al. 1996, Definitions 3–7, Lemmas 1–2.

### Scene 04 — Algorithm

![Scene 04](images/scene04_algorithm.png)

- Quét điểm chưa phân loại.
- `RegionQuery(p)` lấy lân cận.
- Nếu đủ `MinPts`: mở cụm, đưa seed vào queue.
- Core point mở rộng; border point chỉ được tô màu.
- Citation: Ester et al. 1996, Section 4.1.

### Scene 05 — k-dist

![Scene 05](images/scene05_kdist.png)

- Vẽ sorted 4-dist của DB2.
- Đánh dấu knee, `Eps ≈ 0.025`.
- Bên trái knee: ứng viên noise; bên phải: vùng dày.
- Citation: Ester et al. 1996, Section 4.2.

### Scene 06 — Results, Limitations + References

![Scene 06 — reproduction results](images/scene06_results.png)

- Bảng ARI DBSCAN vs CLARANS trên DB1–DB3.
- Ghi rõ đây là synthetic analogue, không phải dữ liệu gốc của paper.
- DB2/DB3 dùng `k=2` cho CLARANS.

![Scene 06 — limitations](images/scene06_limitations.png)

![Scene 06 — references](images/scene06_references.png)

- Một `Eps` toàn cục không phù hợp mật độ thay đổi.
- High-dimensional distance concentration.
- Alternatives: OPTICS, HDBSCAN.
- Reference list ở cuối video; tiêu đề được fade out trước khi hiện references.

## 4. Narration

Nguồn: `Manim/script.md`.

Mỗi scene có một block text riêng, cũng được lưu tại:

```text
Manim/audio/scene01.txt
...
Manim/audio/scene06.txt
```

Audio:

```text
Manim/audio/scene01.mp3
...
Manim/audio/scene06.mp3
```

Phụ đề gốc:

```text
Manim/audio/scene01.srt
...
Manim/audio/scene06.srt
```

Phụ đề hợp nhất:

```text
Manim/subtitles/full.srt
```

## 5. Cách video được dựng

1. `Manim/scripts/export_scene_data.py` xuất CSV seed 42 từ `Source`.
2. `Manim/scripts/generate_voiceover.py` sinh narration beat-synchronized
   (`en-US-AndrewMultilingualNeural`, rate `+7%`) kèm MP3 + SRT + `beats.json`.
3. `Manim/scripts/render_all.py` render 6 scene 1080p30, ghép audio từng scene,
   sinh BGM bằng `generate_bgm.py`, rebuild `Manim/subtitles/full.srt` từ
   duration thực, rồi xuất `final.mp4` và `final_soft.mp4`.
4. `render_all.py` cập nhật `Manim/scenes/durations.json` và `actual_seconds`
   trong `manifest.json`.

## 6. Cấu trúc code Manim

| File | Vai trò |
|---|---|
| `Manim/scenes/theme.py` | Màu, font, load CSV, citation, timing |
| `Manim/scenes/manifest.json` | Danh sách 6 scene, class, data, citations, status |
| `Manim/scenes/durations.json` | Thời lượng thực từng scene |
| `Manim/scenes/intro.py` | Scene 01 |
| `Manim/scenes/definitions.py` | Scene 02 |
| `Manim/scenes/reachability.py` | Scene 03 |
| `Manim/scenes/algorithm.py` | Scene 04 |
| `Manim/scenes/kdist.py` | Scene 05 |
| `Manim/scenes/limitations.py` | Scene 06 |
| `Manim/scripts/export_scene_data.py` | Xuất CSV |
| `Manim/scripts/generate_voiceover.py` | Narration + SRT + beats |
| `Manim/scripts/generate_bgm.py` | Nhạc nền ambient |
| `Manim/scripts/render_all.py` | Render + mux + subtitle + BGM + final |
| `Manim/scripts/assemble_video.py` | Helper timing/SRT cũ |
| `Manim/assets/scene_data/*.csv` | Data cho scene |
| `Manim/audio/` | MP3/SRT/text + `beats.json` |
| `Manim/subtitles/full.srt` | Phụ đề cuối |
| `Manim/media/final.mp4` | Video burn-in |
| `Manim/media/final_soft.mp4` | Video subtitle track |

## 7. Lệnh render/kiểm tra

Pipeline chính (chạy từ repo root):

```bash
# 1) Sinh narration + SRT + beats.json
uv run --no-sync python Manim/scripts/generate_voiceover.py

# 2) Render 6 scene 1080p30, sinh BGM, ghép phụ đề, xuất final
uv run --no-sync python Manim/scripts/render_all.py --quality h --workers 1
```

Preview nhanh một scene:

```bash
uv run --no-sync python -m manim -pql --media_dir Manim/media \
  Manim/scenes/definitions.py DefinitionsScene
```

Kiểm tra video:

```bash
ffprobe -v error \
  -show_entries format=duration:stream=width,height,r_frame_rate \
  -of default=nw=1 Manim/media/final.mp4

mpv Manim/media/final.mp4
```

## 8. Đối chiếu yêu cầu môn học

- [x] 5–10 phút → 8:22 (502.27 s).
- [x] Manim, hình ảnh tự dựng.
- [x] Không dùng ảnh từ paper.
- [x] Citation trên màn hình.
- [x] References cuối video.
- [x] AI voice rõ ràng.
- [x] Phụ đề xuyên suốt.
- [x] Tối thiểu 1080p, 16:9.
- [x] Có nhạc nền ambient không bản quyền.
- [ ] Upload public bản 8:22 + hashtag (URL hiện tại vẫn là bản 6:36).
- [ ] Cập nhật `url.txt` và Video URL trong report sau khi upload lại.

Chi tiết checklist: xem `Docs/video-qa-checklist.md`.

## 9. Ghi chú kỹ thuật

- Video render ở **30 fps**; môn học chỉ yêu cầu tối thiểu 1080p, không bắt buộc 60 fps.
- Manim chạy trong môi trường Python 3.12 riêng vì Python 3.13 trên host thiếu header để build `pycairo`.
- `Manim/media/` bị gitignore; video final nằm local, không commit.
- Bản `final_soft.mp4` có subtitle track; bản `final.mp4` đã burn phụ đề.
- Nhạc nền ambient được sinh tự động bởi `Manim/scripts/generate_bgm.py`, không bản quyền.
- Phụ đề bám beat nên coverage ~97.4% (có khoảng lặng ngắn giữa câu), không phải thiếu phụ đề.
