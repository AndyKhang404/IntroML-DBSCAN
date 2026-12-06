# DBSCAN Research Summary

Folder này tổng hợp lại toàn bộ kiến thức chính của đồ án **DBSCAN (Ester et al., KDD-96)** để dễ đọc lại, kiểm tra số liệu và đối chiếu với video/report. Nội dung được viết lại từ paper, report, source code, kết quả thực nghiệm và video Manim trong repo — không chép nguyên văn paper.

## Đọc nhanh trong 3 phút

- **Bài toán:** phân cụm dữ liệu không gian lớn khi không biết trước số cụm, cụm có hình dạng bất kỳ, và có nhiễu.
- **Ý tưởng DBSCAN:** một cụm là vùng có **mật độ đủ cao**; bắt đầu từ một điểm lõi (core point), mở rộng sang các điểm lân cận, lặp đến khi hết vùng liên thông.
- **Hai tham số:** `Eps` (bán kính lân cận) và `MinPts` (số điểm tối thiểu trong lân cận, tính cả điểm đang xét).
- **Không cần `k`:** số cụm do dữ liệu quyết định; điểm không thuộc cụm nào được gán nhãn nhiễu `-1`.
- **Độ phức tạp:** brute-force `O(n²)`; có spatial index (R*-tree/KD-tree) trung bình `O(n log n)` ở chiều thấp; bộ nhớ `O(n)`.
- **Chọn `Eps`:** dùng đồ thị `k-dist` đã sắp xếp giảm dần, chọn “knee”; paper dùng `MinPts = 4`, `k = 4` cho dữ liệu 2D.
- **Kết quả trong repo:** DBSCAN vượt CLARANS rõ ở DB2/DB3 (cụm cong/không lồi); DB1 chỉ nhỉnh hơn. Runtime trên dữ liệu thay thế 2D không tái tạo đúng thứ tự thời gian của paper 1996.
- **Video:** 6 scene, 8:22 (502.27 s), 1920×1080, tiếng Anh, narration + BGM, phụ đề burn-in + SRT.
- **Video public:** https://youtu.be/hRRClo_x6BM — **lưu ý:** URL này vẫn là bản cũ 6:36; cần upload lại bản 8:22 và cập nhật `url.txt` + report.
- **Gói nộp bài:** cần tạo lại sau khi upload bản 8:22.

## Mục lục

| File | Nội dung |
|---|---|
| [01-tong-quan-paper.md](01-tong-quan-paper.md) | Paper giải quyết gì, đóng góp, bối cảnh so với k-means/CLARANS |
| [02-thuat-toan-va-dinh-nghia.md](02-thuat-toan-va-dinh-nghia.md) | Định nghĩa hình thức, Lemma 1–2, pseudocode, chi tiết implementation |
| [03-ly-thuyet-va-do-phuc-tap.md](03-ly-thuyet-va-do-phuc-tap.md) | Vì sao thuật toán đúng, độ phức tạp, k-dist, so sánh CLARANS |
| [04-tai-lap-thuc-nghiem.md](04-tai-lap-thuc-nghiem.md) | Setup, số liệu ARI/NMI, k-dist, runtime, cách diễn giải |
| [05-han-che-va-huong-mo-rong.md](05-han-che-va-huong-mo-rong.md) | Hạn chế, sensitivity, high-dimensional, OPTICS/HDBSCAN |
| [06-video-manim.md](06-video-manim.md) | Storyboard 6 scene, narration, subtitle, thông số video, cách rebuild |
| [07-nguon-va-cach-kiem-tra.md](07-nguon-va-cach-kiem-tra.md) | File nguồn, references, lệnh kiểm tra, các điểm dễ nhầm khi bảo vệ |

## Ảnh tổng quan

![Tổng quan 6 scene video](images/00_scene_overview.png)

## Bảng số liệu cốt lõi

### DBSCAN vs CLARANS (seed 42, 1.000 điểm)

| Dataset | Method | ARI | NMI | Clusters | Noise |
|---|---|---:|---:|---:|---:|
| DB1 | DBSCAN | 0.924 | 0.895 | 4 | 10.0% |
| DB1 | CLARANS | 0.860 | 0.846 | 4 | 0.0% |
| DB2 | DBSCAN | 0.977 | 0.937 | 2 | 3.7% |
| DB2 | CLARANS | 0.281 | 0.226 | 2 | 0.0% |
| DB3 | DBSCAN | 0.941 | 0.892 | 2 | 5.2% |
| DB3 | CLARANS | -0.000 | 0.001 | 2 | 0.0% |

### Gợi ý `Eps` từ k-dist (k = 4)

| Dataset | Valley index | Suggested Eps |
|---|---:|---:|
| DB1 | 143 | 0.0305 |
| DB2 | 52 | 0.0247 |
| DB3 | 78 | 0.0291 |

### Runtime trung bình (giây, 3 lần lặp, seed 42)

| n | DBSCAN brute | DBSCAN KD-tree | CLARANS |
|---:|---:|---:|---:|
| 1.252 | 0.045 | 0.044 | 0.006 |
| 2.503 | 0.125 | 0.160 | 0.018 |
| 3.910 | 0.252 | 0.182 | 0.025 |
| 5.213 | 0.411 | 0.271 | 0.030 |
| 6.256 | 0.515 | 0.362 | 0.017 |

## Cấu trúc folder

```text
Docs/research-summary/
├── README.md
├── 01-tong-quan-paper.md
├── 02-thuat-toan-va-dinh-nghia.md
├── 03-ly-thuyet-va-do-phuc-tap.md
├── 04-tai-lap-thuc-nghiem.md
├── 05-han-che-va-huong-mo-rong.md
├── 06-video-manim.md
├── 07-nguon-va-cach-kiem-tra.md
└── images/
    ├── 00_scene_overview.png
    ├── scene01_intro.png
    ├── scene02_definitions.png
    ├── scene03_reachability.png
    ├── scene04_algorithm.png
    ├── scene05_kdist.png
    ├── scene06_results.png
    ├── scene06_limitations.png
    ├── scene06_references.png
    ├── effectiveness_db1.png
    ├── effectiveness_db2.png
    ├── effectiveness_db3.png
    ├── kdist_db1.png
    ├── kdist_db2.png
    ├── kdist_db3.png
    └── runtime_scaling.png
```

## File liên quan trong repo

| Đường dẫn | Vai trò |
|---|---|
| `Docs/dbscan.pdf` | Paper gốc |
| `Docs/ML - Course Project.pdf` | Đề bài/rubric |
| `Report/sections/01_theory.typ` | Lý thuyết, core method, evaluation |
| `Report/sections/02_reproduction.typ` | Setup, code analysis, kết quả |
| `Source/src/dbscan_repro/dbscan.py` | DBSCAN from scratch |
| `Source/src/dbscan_repro/kdist.py` | k-dist và Eps heuristics |
| `Source/src/dbscan_repro/clarans.py` | CLARANS baseline |
| `Source/results/` | CSV/PNG/metadata thực nghiệm |
| `Manim/scenes/` | 6 scene video |
| `Manim/media/final.mp4` | Video final burn-in |
| `Docs/video-qa-checklist.md` | Checklist kiểm tra video với yêu cầu môn học |
