# 04 — Tái lập thực nghiệm

## 1. Phạm vi tái lập

Đồ án thực hiện **Full reproduction scope**:

1. So sánh DBSCAN với CLARANS trên ba bộ dữ liệu tổng hợp DB1–DB3.
2. Vẽ sorted `k-dist` graph để chọn `Eps`.
3. Đo runtime scaling ở năm mức dữ liệu của paper: `[1252, 2503, 3910, 5213, 6256]`.

Điểm quan trọng: **không có tọa độ gốc** của DB1–DB3 và SEQUOIA 2000 trong repo. Vì vậy:

- DB1–DB3 là các **synthetic analogue** lấy cảm hứng từ hình trong paper, không phải bản sao chính xác.
- SEQUOIA 2000 được thay bằng **2D spatial substitute**.
- Mọi so sánh runtime chỉ là **scaling trend/ratio trên máy hiện tại**, không phải so sánh số giây với năm 1996.

## 2. Dữ liệu

### 2.1. DB1

- Bốn nhóm điểm compact, độ tản khác nhau.
- Có uniform background noise.
- Ground-truth noise = `-1`.

### 2.2. DB2

- Hai cung tròn lồng nhau (interlocking arcs).
- Có nhiễu.
- Đây là ca khó cho k-means/CLARANS vì cụm không lồi.

### 2.3. DB3

- Hai vòng tròn đồng tâm.
- Có uniform noise.
- Cũng là ca khó cho phân hoạch lồi.

### 2.4. Spatial scaling substitute

- Point cloud 2D bounded.
- Có các Gaussian population centers và một phần uniform.
- Số center tăng theo `n`: 3, 5, 7, 10, 12.
- 82% điểm thuộc các population; phần còn lại uniform.
- Đây không phải SEQUOIA 2000; chỉ giữ bối cảnh spatial, low-dimensional để test index.

## 3. Cấu hình thực nghiệm

Nguồn: `Source/experiments/configs/default.yaml`

```yaml
seed: 42

effectiveness:
  n_samples: 1000
  min_pts: 4
  eps_by_db:
    db1: 0.03
    db2: 0.025
    db3: 0.04
  clarans_clusters_by_db:
    db1: 4
    db2: 2
    db3: 2
  clarans_num_local: 1
  clarans_max_neighbor: 40

kdist:
  k: 4

runtime:
  sample_sizes: [1252, 2503, 3910, 5213, 6256]
  warmup_runs: 1
  repeats: 3
  min_pts: 4
  eps: 0.04
  clarans_clusters: 8
  clarans_num_local: 1
  clarans_max_neighbor: 40
```

Lưu ý:

- DB2/DB3 trong repo có 2 nhóm ground truth, nên CLARANS dùng `k=2` cho khớp.
- Paper minh họa DB2/DB3 với 4 cụm; dùng `k=4` sẽ không khớp label của analogue hiện tại.
- Đây là khác biệt có chủ đích, được ghi rõ trong report.

## 4. Độ đo

| Độ đo | Ý nghĩa |
|---|---|
| **ARI** | Adjusted Rand Index — mức khớp partition, có hiệu chỉnh random |
| **NMI** | Normalized Mutual Information — lượng thông tin chia sẻ |
| **n_clusters** | Số cụm dự đoán, không tính noise |
| **noise_ratio** | Tỉ lệ điểm bị gán noise |

ARI/NMI ở đây tính trên **label của synthetic analogue**, không phải label gốc của paper. Vì vậy chúng chỉ đo mức khớp với dữ liệu thay thế.

## 5. Kết quả DBSCAN vs CLARANS

![DB1: ground truth, DBSCAN, CLARANS](images/effectiveness_db1.png)

![DB2: ground truth, DBSCAN, CLARANS](images/effectiveness_db2.png)

![DB3: ground truth, DBSCAN, CLARANS](images/effectiveness_db3.png)

| Dataset | Method | ARI | NMI | Clusters | Noise |
|---|---|---:|---:|---:|---:|
| DB1 | DBSCAN | 0.924 | 0.895 | 4 | 10.0% |
| DB1 | CLARANS | 0.860 | 0.846 | 4 | 0.0% |
| DB2 | DBSCAN | 0.977 | 0.937 | 2 | 3.7% |
| DB2 | CLARANS | 0.281 | 0.226 | 2 | 0.0% |
| DB3 | DBSCAN | 0.941 | 0.892 | 2 | 5.2% |
| DB3 | CLARANS | -0.000 | 0.001 | 2 | 0.0% |

### Diễn giải

- **DB1:** DBSCAN nhỉnh hơn nhưng không áp đảo, vì các cụm compact và CLARANS phù hợp với dạng dữ liệu này.
- **DB2:** DBSCAN vượt trội rõ; CLARANS không thể tách hai cung lồng nhau bằng medoid.
- **DB3:** DBSCAN gần như hoàn hảo; CLARANS gần 0 vì hai vòng đồng tâm không thể biểu diễn bằng hai vùng Voronoi.
- **Noise:** CLARANS luôn có noise ratio 0 vì mọi điểm đều được gán vào cụm; DBSCAN có noise tường minh.

### Cảnh báo khi so sánh

- Đây là synthetic data, không phải DB1–DB3 gốc.
- DB2/DB3 dùng 2 cụm, không phải 4 như hình paper.
- Không nên tuyên bố “DBSCAN chính xác hơn paper”; chỉ nên nói “trong các analogue này, DBSCAN phù hợp hơn với cấu trúc cụm”.

## 6. Kết quả k-dist

| Dataset | k | Valley index | Suggested Eps |
|---|---:|---:|---:|
| DB1 | 4 | 143 | 0.0305 |
| DB2 | 4 | 52 | 0.0247 |
| DB3 | 4 | 78 | 0.0291 |

![DB1 sorted 4-dist](images/kdist_db1.png)

![DB2 sorted 4-dist](images/kdist_db2.png)

![DB3 sorted 4-dist](images/kdist_db3.png)

### Diễn giải

- DB1/DB2 dùng `Eps` rất gần giá trị knee.
- DB3 dùng `0.04` thay vì `0.0291` vì knee tự động không tách tốt hai vòng.
- Đây là minh chứng cho việc **k-dist là heuristic**, cần kiểm tra trực quan partition.

## 7. Runtime scaling

![Runtime scaling](images/runtime_scaling.png)

| n | DBSCAN brute (s) | DBSCAN KD-tree (s) | CLARANS (s) |
|---:|---:|---:|---:|
| 1.252 | 0.045 | 0.044 | 0.006 |
| 2.503 | 0.125 | 0.160 | 0.018 |
| 3.910 | 0.252 | 0.182 | 0.025 |
| 5.213 | 0.411 | 0.271 | 0.030 |
| 6.256 | 0.515 | 0.362 | 0.017 |

### Nhận xét

- Brute-force tăng khoảng **11.4×** từ đầu đến cuối.
- KD-tree tăng khoảng **8.1×**.
- CLARANS tăng khoảng **2.7×**.
- Trong cấu hình này, CLARANS nhanh hơn DBSCAN; điều này **ngược với paper**.
- Nguyên nhân: CLARANS chỉ chạy 1 local search, tối đa 40 neighbor, dùng NumPy vector hóa; paper dùng implementation và budget khác.
- Data distribution thay đổi khi `n` tăng (số center tăng), nên đây không phải thí nghiệm “fixed distribution, chỉ tăng n”.

### So sánh với paper

| Chỉ số | Paper | Repo |
|---|---|---|
| DBSCAN | 3.1 → 17.8 s (5.7×) | brute 0.045 → 0.515 s (11.4×); KD-tree 0.044 → 0.362 s (8.1×) |
| CLARANS | 758 → 18.029 s (23.8×) | 0.006 → 0.017 s (2.7×) |
| CLARANS/DBSCAN | 245× → 1.013× | DBSCAN/CLARANS ≈ 7.0× → 30.6× |

Kết luận: repo tái tạo **cấu trúc so sánh**, không tái tạo số đo tuyệt đối.

## 8. Cách chạy lại

```bash
uv sync --package dbscan-repro --group dev

uv run --no-sync poe exp-01   # effectiveness
uv run --no-sync poe exp-02   # k-dist
uv run --no-sync poe exp-03   # runtime
uv run --no-sync poe exp-04   # limitations (M4)
```

Kết quả ghi vào:

- `Source/results/effectiveness.csv`
- `Source/results/kdist_summary.csv`
- `Source/results/runtime_scaling.csv`
- các file PNG và metadata JSON tương ứng.

## 9. Những điểm cần nhớ

- DB1–DB3 là **analogue**, không phải bản gốc.
- SEQUOIA 2000 được thay bằng **2D spatial substitute**.
- ARI/NMI chỉ có ý nghĩa với label của analogue.
- Runtime phụ thuộc máy, implementation và budget CLARANS.
- Không so sánh số giây tuyệt đối với paper 1996.
- Kết quả định tính (DBSCAN xử lý cụm cong/noise tốt hơn) là điểm chính, không phải con số ARI tuyệt đối.
