# 01 — Tổng quan paper

## 1. Thông tin paper

- **Tên:** *A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise*
- **Tác giả:** Martin Ester, Hans-Peter Kriegel, Jörg Sander, Xiaowei Xu
- **Hội nghị:** KDD-96 (Second International Conference on Knowledge Discovery and Data Mining), 1996, trang 226–231
- **Bài toán:** clustering trên cơ sở dữ liệu không gian lớn, dữ liệu có nhiễu, cụm có thể có hình dạng bất kỳ.

## 2. Ba yêu cầu của bài toán

Paper đặt ra ba yêu cầu cho một thuật toán clustering trên spatial database:

1. **Cần ít kiến thức miền (minimal domain knowledge)** để chọn tham số đầu vào.
2. **Tìm được cụm có hình dạng bất kỳ** (arbitrary shape), không chỉ cụm lồi.
3. **Hiệu quả trên dữ liệu lớn**, tức là thời gian chạy phải chấp nhận được.

DBSCAN được thiết kế để đáp ứng cả ba: chỉ cần hai tham số `Eps` và `MinPts`, dùng mật độ cục bộ thay vì tâm cụm, và có thể tăng tốc bằng spatial index.

## 3. Vì sao các phương pháp trước chưa đủ

### k-means / k-medoid

- Phải biết trước số cụm `k`.
- Mỗi cụm được đại diện bởi một tâm hoặc một medoid.
- Điểm được gán về tâm/medoid gần nhất, nên biên cụm là các đường trung trực/Voronoi → cụm lồi.
- Mọi điểm đều bị gán vào một cụm; không có khái niệm nhiễu.

Hệ quả: với hai đường cong lồng nhau hoặc hai vòng tròn đồng tâm, một mặt phân chia tuyến tính sẽ cắt đôi cụm, dù tâm/medoid nằm ở đâu.

### CLARANS

- Là phương pháp `k-medoid` ngẫu nhiên, cần biết `k`.
- Tối thiểu hóa tổng khoảng cách từ điểm đến medoid gần nhất.
- Cũng tạo phân hoạch dạng Voronoi → cụm lồi.
- Không có nhiễu: mọi điểm đều thuộc một cụm.
- Paper ghi nhận runtime của CLARANS rất lớn trên dữ liệu lớn; trong thực nghiệm 1996, CLARANS chậm hơn DBSCAN hàng trăm đến hàng nghìn lần.

### Các phương pháp dựa trên lưới / mật độ khác

Paper cũng thảo luận các hướng tiếp cận phân cụm khác, nhưng DBSCAN khác ở chỗ định nghĩa cụm trực tiếp bằng **tính liên thông mật độ** thay vì tối ưu một hàm mục tiêu toàn cục.

## 4. Ý tưởng chính của DBSCAN

Với mỗi điểm `p`:

- Lấy **lân cận bán kính `Eps`**: `N_Eps(p) = {q ∈ D | dist(p,q) ≤ Eps}`.
- Nếu lân cận có ít nhất `MinPts` điểm (tính cả `p`), `p` là **core point**.
- Từ một core point, mở rộng sang các điểm trong lân cận; nếu điểm mới cũng là core, tiếp tục mở rộng.
- Những điểm không core nhưng nằm trong lân cận của core là **border point**; chúng thuộc cụm nhưng không làm cụm lan tiếp.
- Những điểm không thuộc cụm nào là **noise**.

Cách làm này cho phép:

- Cụm có hình dạng bất kỳ (cong, vòng, chữ S, …).
- Không cần biết trước số cụm.
- Có tập nhiễu tường minh.
- Chỉ cần hai tham số.

## 5. Đóng góp của paper

1. **Định nghĩa hình thức** cho lân cận `Eps`, core point, các quan hệ density-reachable/density-connected, cluster và noise.
2. **Thuật toán DBSCAN** dựa trên quét tuần tự và mở rộng cụm bằng `RegionQuery`/`ExpandCluster`.
3. **Hai lemma** chứng minh rằng mở rộng từ một core point sẽ thu được đúng một cụm đầy đủ.
4. **Heuristic chọn `Eps`** bằng đồ thị `k-dist` đã sắp xếp.
5. **Thực nghiệm** trên DB1–DB3 và SEQUOIA 2000, so sánh với CLARANS.

## 6. Thực nghiệm trong paper

- **DB1, DB2, DB3:** các bộ dữ liệu không gian tổng hợp, dùng để minh họa hình dạng cụm và nhiễu.
- **SEQUOIA 2000:** dữ liệu không gian lớn dùng cho thí nghiệm runtime.
- **Các mức dữ liệu runtime:** 1.252, 2.503, 3.910, 5.213, 6.256 điểm.
- **So sánh:** DBSCAN với CLARANS.
- **Kết quả định tính:** DBSCAN tìm được cụm cong và tách nhiễu; CLARANS bị giới hạn bởi phân hoạch lồi và không có nhiễu.
- **Kết quả định lượng 1996:** DBSCAN 3,1 → 17,8 giây; CLARANS 758 → 18.029 giây trên năm mức dữ liệu. Tỉ lệ CLARANS/DBSCAN khoảng 245×, 451×, 606×, 734×, 1.013×.

## 7. Hình minh họa từ đồ án

### Vì sao cần density-based clustering

![So sánh k-means/CLARANS với DBSCAN](images/scene01_intro.png)

Hai đường cong lồng nhau: một mặt phân chia tuyến tính (k-means/CLARANS) cắt đôi các cụm, trong khi DBSCAN theo mật độ vẫn giữ được hai đường cong và tách nhiễu.

### Kết quả trên DB2

![DB2: ground truth, DBSCAN, CLARANS](images/effectiveness_db2.png)

DBSCAN bám theo hai cung; CLARANS chia dữ liệu thành hai vùng lồi nên ARI/NMI thấp.

## 8. Những điểm cần nhớ

- DBSCAN **không tối ưu một hàm mục tiêu toàn cục**; nó dựa trên một định nghĩa cục bộ về mật độ.
- **Không cần `k`**, nhưng cần `Eps` và `MinPts`.
- **Nhiễu là một phần của output**, không phải lỗi.
- Cụm có thể không lồi, nhưng vẫn phải **liên thông mật độ**.
- Chất lượng phụ thuộc mạnh vào một `Eps` chung cho toàn bộ dữ liệu — đây là hạn chế lớn nhất.
