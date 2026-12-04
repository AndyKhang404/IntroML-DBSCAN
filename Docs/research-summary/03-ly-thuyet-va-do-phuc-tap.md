# 03 — Lý thuyết, độ phức tạp và chọn Eps

## 1. Vì sao mở rộng từ một core point là đúng?

DBSCAN không tối ưu một hàm mục tiêu. Tính đúng đắn đến từ hai lemma:

- **Lemma 1:** Tập mọi điểm density-reachable từ một core point là một cluster.
- **Lemma 2:** Nếu `C` là cluster và `p ∈ C` là core, thì `C` đúng bằng tập điểm density-reachable từ `p`.

Hệ quả thực thi:

- Khi quét tuần tự gặp một core point chưa phân loại, ta mở rộng ngay.
- Mở rộng đó lấy **toàn bộ** cluster, không bỏ sót.
- Một core point khác trong cùng cluster về sau không thể mở ra “cluster thứ hai” vì mọi điểm đã được gán.
- Border point không mở rộng, nên không thể nối hai cluster qua một chuỗi border.

## 2. Maximality và connectivity

Một cluster DBSCAN phải thỏa hai điều kiện:

1. **Maximality:** nếu `p` thuộc cluster và `q` density-reachable từ `p`, thì `q` cũng thuộc cluster.
2. **Connectivity:** mọi cặp điểm trong cluster phải density-connected.

Điều này giải thích vì sao DBSCAN không bị “chaining” như single-linkage:

- Single-linkage chỉ cần một chuỗi khoảng cách nhỏ là nối hai vùng.
- DBSCAN yêu cầu các bước nối phải đi qua **core point**; border point không được mở rộng, nên chuỗi bị chặn.

## 3. Độ phức tạp

### 3.1. Công thức tổng quát

DBSCAN thực hiện tối đa **một region query cho mỗi điểm**. Nếu `q` là chi phí một query:

```text
Time = O(n · q)
```

- Brute-force: `q = O(n)` → `O(n²)`.
- Spatial index lý tưởng ở chiều thấp: `q = O(log n)` trung bình → `O(n log n)`.
- Worst case vẫn có thể `O(n²)` nếu index suy biến hoặc lân cận quá lớn.

### 3.2. Bộ nhớ

```text
Space = O(n)
```

gồm điểm, nhãn, core flags, queue và cấu trúc index.

### 3.3. R*-tree và KD-tree

- Paper giả định R*-tree trong spatial database.
- Repo thay bằng `scipy.spatial.KDTree` trong bộ nhớ.
- KD-tree trả cùng kết quả radius query, chỉ khác hiệu năng.
- Brute-force và KD-tree trong repo cho **cùng label** và **cùng core points**.

### 3.4. Vì sao runtime thực nghiệm không copy paper?

Paper chạy trên hardware 1996, database SEQUOIA 2000, implementation C/R*-tree. Repo chạy Python/NumPy/SciPy trên dữ liệu thay thế 2D, hardware hiện đại. Vì vậy chỉ nên so sánh **xu hướng scaling** và **tỉ lệ**, không so sánh số giây tuyệt đối.

## 4. Chọn Eps bằng sorted k-dist

### 4.1. Ý tưởng

Với mỗi điểm `p`, tính khoảng cách đến láng giềng gần thứ `k` (không tính `p`). Sắp xếp tất cả các giá trị này **giảm dần**:

- Điểm có `k-dist` lớn: vùng thưa, dễ là nhiễu.
- Điểm có `k-dist` nhỏ: vùng dày.
- Đồ thị thường có một “knee” (điểm gãy).

Paper đề xuất chọn `Eps` tại knee:

```text
các điểm bên trái knee → ứng viên nhiễu
các điểm bên phải knee → vùng đủ dày
```

### 4.2. Liên hệ với MinPts

Với dữ liệu 2D, paper khuyến nghị `MinPts = 4` và dùng `k = 4`.

Lưu ý quan trọng:

- `N_Eps(p)` **tính cả `p`**.
- `k-dist` **không tính `p`**.
- Nếu `Eps = 4-dist(p)`, hình cầu bán kính đó chứa `4 + 1 = 5` điểm, thỏa `MinPts = 4`.

### 4.3. Kết quả trong repo

| Dataset | Valley index | Suggested Eps | Eps dùng cho effectiveness |
|---|---:|---:|---:|
| DB1 | 143 | 0.0305 | 0.03 |
| DB2 | 52 | 0.0247 | 0.025 |
| DB3 | 78 | 0.0291 | 0.04 |

DB3 là ví dụ cho thấy knee chỉ là **heuristic**: giá trị tự động 0.0291 không tách tốt hai vòng, nên thực nghiệm dùng 0.04 sau khi quan sát partition.

![DB2 sorted 4-dist](images/kdist_db2.png)

### 4.4. Hạn chế của k-dist

- Knee có thể mơ hồ, nhất là khi mật độ thay đổi.
- Một `Eps` toàn cục không phù hợp nếu các cụm có mật độ rất khác nhau.
- Kết quả phụ thuộc `k` và `MinPts`.
- Không có gì đảm bảo knee cho ra partition tốt nhất; cần xem cả hình minh họa.

## 5. So sánh với CLARANS

| Tiêu chí | DBSCAN | CLARANS |
|---|---|---|
| Số cụm `k` | Không cần | Cần biết trước |
| Hình dạng cụm | Bất kỳ, miễn liên thông mật độ | Lồi (Voronoi cells) |
| Nhiễu | Có, nhãn `-1` | Không có; mọi điểm thuộc cụm |
| Hàm mục tiêu | Không có objective toàn cục | Tối thiểu tổng khoảng cách đến medoid |
| Tham số | `Eps`, `MinPts` | `k`, số local search, max neighbor |
| Tính ngẫu nhiên | Không (trừ thứ tự dữ liệu) | Có |
| Điểm mạnh | Cụm cong, có noise, không cần `k` | Tối ưu medoid rõ ràng, dễ hiểu |
| Điểm yếu | Một `Eps` toàn cục, nhạy tham số | Cụm lồi, cần `k`, không noise |

### Vì sao CLARANS thất bại trên DB2/DB3?

- Mỗi cụm được đại diện bởi một medoid.
- Điểm được gán về medoid gần nhất.
- Biên giữa hai medoid là một đường trung trực → chia không gian thành các vùng lồi.
- Hai cung lồng nhau hoặc hai vòng đồng tâm không thể tách bằng một phân hoạch lồi.

Kết quả trong repo:

- DB2: DBSCAN ARI 0.977; CLARANS ARI 0.281.
- DB3: DBSCAN ARI 0.941; CLARANS ARI ≈ 0.
- DB1: DBSCAN 0.924; CLARANS 0.860 — chênh ít vì DB1 gồm các cụm compact.

## 6. Runtime scaling trong repo

![Runtime scaling](images/runtime_scaling.png)

Số liệu trung bình:

| n | DBSCAN brute | DBSCAN KD-tree | CLARANS |
|---:|---:|---:|---:|
| 1.252 | 0.045 | 0.044 | 0.006 |
| 2.503 | 0.125 | 0.160 | 0.018 |
| 3.910 | 0.252 | 0.182 | 0.025 |
| 5.213 | 0.411 | 0.271 | 0.030 |
| 6.256 | 0.515 | 0.362 | 0.017 |

Nhận xét:

- Brute-force tăng khoảng **11.4×** từ 1.252 đến 6.256 điểm.
- KD-tree tăng khoảng **8.1×**.
- CLARANS trong implementation này tăng khoảng **2.7×** và rất nhanh vì chỉ chạy **một local search**, tối đa **40 neighbor**.
- Vì vậy CLARANS trong repo nhanh hơn DBSCAN, **ngược với paper**. Đây không phải bằng chứng CLARANS nhanh hơn về bản chất; nó phản ánh budget tìm kiếm bị giới hạn và implementation vector hóa bằng NumPy.

### So sánh với số liệu paper

| Chỉ số | Paper 1996 | Repo |
|---|---|---|
| DBSCAN | 3.1 → 17.8 s (5.7×) | brute 0.045 → 0.515 s (11.4×); KD-tree 0.044 → 0.362 s (8.1×) |
| CLARANS | 758 → 18.029 s (23.8×) | 0.006 → 0.017 s (2.7×) |
| CLARANS/DBSCAN | 245× → 1.013× | DBSCAN/CLARANS ≈ 7.0× → 30.6× |

Kết luận: repo tái tạo **cấu trúc so sánh**, không tái tạo **số đo tuyệt đối**.

## 7. Những điểm cần nhớ

- Độ phức tạp phụ thuộc **region query**, không phải số cụm.
- KD-tree chỉ cải thiện hiệu năng, không đổi kết quả clustering.
- Worst case vẫn là `O(n²)`.
- k-dist là **heuristic**, không phải chứng minh.
- CLARANS trong repo không đại diện cho CLARANS đầy đủ của paper.
- Không nên nói “DBSCAN nhanh hơn CLARANS” dựa trên runtime repo; chỉ nói trong cấu hình thực nghiệm này.
