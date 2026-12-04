# 02 — Thuật toán và định nghĩa

## 1. Ký hiệu

- `D`: tập hữu hạn `n` điểm trong không gian metric.
- `dist(·,·)`: hàm khoảng cách (paper dùng Euclidean trong thực nghiệm).
- `Eps > 0`: bán kính lân cận.
- `MinPts ≥ 1`: số điểm tối thiểu để một điểm là core.
- `N_Eps(p)`: lân cận bán kính `Eps` của `p`.

## 2. Các định nghĩa hình thức

### Định nghĩa 1 — Eps-neighborhood

```text
N_Eps(p) = { q ∈ D | dist(p, q) ≤ Eps }
```

Điểm `p` luôn nằm trong `N_Eps(p)` vì `dist(p,p)=0 ≤ Eps`. Đây là lý do implementation so sánh trực tiếp `|N_Eps(p)|` với `MinPts` mà không cộng thêm 1.

### Định nghĩa 2 — Core point

```text
p là core point  ⇔  |N_Eps(p)| ≥ MinPts
```

- **Core point:** có đủ mật độ quanh nó.
- **Border point:** không core, nhưng nằm trong lân cận của một core point và thuộc cụm.
- **Noise point:** không core và không là border của cụm nào.

### Định nghĩa 3 — Directly density-reachable

`p` trực tiếp density-reachable từ `q` nếu:

```text
p ∈ N_Eps(q)  và  q là core point
```

Quan hệ này **không đối xứng**: core `q` có thể reach border `p`, nhưng border `p` không reach ngược lại `q`.

### Định nghĩa 4 — Density-reachable

`p` density-reachable từ `q` nếu tồn tại chuỗi:

```text
p1 = q, p2, ..., pm = p
```

sao cho `p(i+1)` trực tiếp density-reachable từ `p(i)` với mọi `i`.

- Có tính **bắc cầu**.
- **Không đối xứng** vì border point không mở rộng tiếp được.

### Định nghĩa 5 — Density-connected

`p` và `q` density-connected nếu tồn tại `o ∈ D` sao cho cả `p` và `q` đều density-reachable từ `o`.

- Có tính **đối xứng**.
- Đây là quan hệ dùng để gom hai border point của cùng một cụm, dù chúng không reach nhau trực tiếp.

### Định nghĩa 6 — Cluster

Cluster `C` là tập con không rỗng của `D` thỏa:

1. **Maximality:** nếu `p ∈ C` và `q` density-reachable từ `p`, thì `q ∈ C`.
2. **Connectivity:** mọi cặp `p, q ∈ C` đều density-connected.

### Định nghĩa 7 — Noise

Cho các cụm `C1, …, Ck`, noise là tập các điểm trong `D` không thuộc bất kỳ cụm nào.

## 3. Hai lemma quan trọng

### Lemma 1

Cho `p ∈ D` với `|N_Eps(p)| ≥ MinPts`. Khi đó:

```text
O = { o ∈ D | o density-reachable từ p }
```

là một cluster theo `Eps` và `MinPts`.

**Ý nghĩa:** một core point đại diện cho một vùng mật độ; mọi điểm reachable từ nó tạo thành một cụm đầy đủ. Tính maximality đến từ tính bắc cầu của density-reachability; tính connectivity đến từ việc mọi điểm trong `O` đều có chuỗi reachable về `p`.

### Lemma 2

Cho `C` là một cluster theo `Eps`, `MinPts` và `p ∈ C` là core point. Khi đó:

```text
C = { o ∈ D | o density-reachable từ p }
```

**Ý nghĩa:** kết quả mở rộng từ bất kỳ core point nào trong cùng cluster đều cho đúng cluster đó. Vì vậy DBSCAN có thể quét tuần tự: gặp core point chưa phân loại thì mở rộng ngay, không cần thử nhiều seed.

## 4. Pseudocode

```text
DBSCAN(D, Eps, MinPts):
    C = 0
    for each unclassified point p in D:
        if p is core:
            C = C + 1
            ExpandCluster(p, C, Eps, MinPts)
        else:
            mark p as NOISE

ExpandCluster(p, C, Eps, MinPts):
    seeds = RegionQuery(p, Eps)
    if |seeds| < MinPts:
        mark p as NOISE
        return
    assign p to C
    queue = seeds \ {p}
    while queue is not empty:
        q = pop(queue)
        neighbors = RegionQuery(q, Eps)
        if |neighbors| >= MinPts:
            for r in neighbors:
                if r is UNCLASSIFIED or NOISE:
                    assign r to C
                    if r was UNCLASSIFIED:
                        push r to queue
```

Điểm cần chú ý:

- Một điểm `NOISE` có thể được **gán lại** vào cụm khi được một core point “nhặt” lên, nhưng **không được đưa lại vào queue** vì đã biết nó không core.
- Mỗi điểm chỉ được query lân cận tối đa một lần trong triển khai tối ưu.
- Border point không mở rộng cụm.

## 5. Minh họa từ video

### Core, border, noise

![Định nghĩa core, border, noise](images/scene02_definitions.png)

- Ba khung zoom dùng cùng bán kính `ε`.
- Điểm teal: core; panel core hiển thị 8 điểm tiêu biểu (DB1 thực tế có 146 điểm trong vòng).
- Điểm cam: border; panel border có `|Nε| = 3 < MinPts = 4`, trong đó có một core point.
- Điểm xám: noise; panel noise có `|Nε| = 1` (chỉ gồm chính p) và không có core gần.
- Điểm trong vòng đậm, điểm ngoài vòng xám nhạt; chấm trắng là điểm p đang xét.

### Ba quan hệ density

![Direct reachability, density-reachability, density-connectivity](images/scene03_reachability.png)

- `q → p`: trực tiếp density-reachable.
- `q → p → r`: density-reachable theo chuỗi.
- `p` và `s` density-connected qua core `o`.

### Mở rộng cụm

![RegionQuery và ExpandCluster](images/scene04_algorithm.png)

- `RegionQuery(p)` lấy toàn bộ lân cận.
- Nếu đủ `MinPts`, `p` mở cụm; queue chứa các điểm sẽ xét tiếp.
- Core point thêm lân cận mới vào queue; border point chỉ được tô màu.

## 6. Chi tiết implementation trong repo

File: `Source/src/dbscan_repro/dbscan.py`

### 6.1. Self-inclusion

`N_Eps(p)` tính cả `p`, nên code so sánh:

```python
len(neighbors) >= min_pts
```

không cộng thêm 1.

### 6.2. k-dist thì ngược lại

`compute_sorted_k_distances` lấy khoảng cách đến **k-th nearest neighbor, không tính điểm itself**. KD-tree được query `k+1` láng giềng, rồi lấy cột `k`.

Với `MinPts = 4`, nếu `Eps` bằng 4-dist thì bán kính đó chứa **5 điểm** (4 láng giềng + chính nó), thỏa core condition.

### 6.3. Border point thuộc cụm nào?

Paper nói điểm border thuộc cụm **được phát hiện trước**. Pseudocode có chỗ dùng `changeClIds(seeds, ClId)` vô điều kiện, có thể ghi đè border đã thuộc cụm khác. Implementation trong repo theo phần prose:

- Chỉ gán cụm mới cho seed đang `UNCLASSIFIED` hoặc `NOISE`.
- Không ghi đè điểm đã thuộc cụm khác.
- Thứ tự quét vẫn quyết định chủ sở hữu nếu hai cụm gần nhau.

Test: `test_border_point_assignment_depends_on_scan_order`.

### 6.4. Trạng thái nhãn

| Nhãn | Ý nghĩa |
|---|---|
| `UNCLASSIFIED = -2` | Chưa xét |
| `NOISE_LABEL = -1` | Đã xét, không core, hiện là nhiễu |
| `0, 1, 2, …` | Cluster ID |

### 6.5. Queue

- Dùng FIFO queue.
- Gán nhãn ngay lúc đưa vào queue.
- Mỗi điểm `UNCLASSIFIED` chỉ vào queue tối đa một lần.
- Không cần `visited` set riêng.

### 6.6. Brute force vs KD-tree

- **Brute force:** tính khoảng cách đến mọi điểm, so sánh bình phương khoảng cách với `Eps²`; `O(n²)`.
- **KD-tree:** dùng `scipy.spatial.KDTree.query_ball_point`; trung bình `O(log n)` mỗi query ở chiều thấp, tổng `O(n log n)`.
- Cả hai cho **cùng nhãn** và **cùng core points**; test `test_brute_and_kdtree_are_identical` xác nhận.

### 6.7. So sánh với scikit-learn

Test suite so sánh với `sklearn.cluster.DBSCAN` trên:

- Gaussian blobs
- Two moons
- Concentric circles
- Uniform noise

với nhiều cặp `(Eps, MinPts)` và cả hai chiến lược query. Test yêu cầu **label vector giống tuyệt đối** và `core_sample_indices_` giống tuyệt đối, không chỉ cùng partition.

## 7. Bảng map paper → code

| Paper | Code |
|---|---|
| Definition 1: `N_Eps(p)` | `_make_region_query` |
| Definition 2: core point | `_expand_cluster` + `is_core` |
| Definitions 3–5: reachability/connectivity | BFS queue trong `_expand_cluster` |
| Algorithm 1: quét tuần tự | `fit` |
| `ExpandCluster` | `_expand_cluster` |
| Section 4.2: k-dist | `compute_sorted_k_distances`, `detect_kdist_valley_index`, `suggest_eps_from_noise_ratio` |

## 8. Những điểm dễ nhầm

1. **`p` có nằm trong `N_Eps(p)` không?** Có. Paper tính cả `p`.
2. **`k-dist` có tính `p` không?** Không. Nó là khoảng cách đến láng giềng thứ `k`.
3. **Border point có mở rộng cụm không?** Không. Chỉ core point mới mở rộng.
4. **Noise có thể thành border không?** Có, khi một core point reach tới nó.
5. **Hai cụm có thể tranh một border point không?** Có; thứ tự phát hiện quyết định.
6. **DBSCAN có cần `k` không?** Không. Nó cần `Eps` và `MinPts`.
