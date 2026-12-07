# 05 — Hạn chế và hướng mở rộng

## 1. Một `Eps` toàn cục

Đây là hạn chế lớn nhất của DBSCAN.

- `Eps` được dùng cho **mọi điểm** và **mọi cụm**.
- Nếu một cụm rất dày và một cụm rất thưa:
  - `Eps` nhỏ: cụm thưa bị xem là nhiễu hoặc bị xé nhỏ.
  - `Eps` lớn: cụm dày có thể bị gộp với cụm khác hoặc nuốt nhiễu.
- Không có cơ chế tự điều chỉnh bán kính theo mật độ địa phương.

![Hạn chế với một Eps toàn cục](images/scene06_limitations.png)

## 2. High-dimensional distance concentration

Ở không gian nhiều chiều:

- Khoảng cách giữa các cặp điểm có xu hướng **hội tụ** về một giá trị trung bình.
- Nearest neighbor và farthest neighbor trở nên khó phân biệt.
- `Eps` mất độ tương phản: mọi điểm có thể “gần nhau” hoặc “xa nhau” như nhau.
- DBSCAN dựa vào ngưỡng khoảng cách, nên hiệu quả giảm mạnh khi số chiều tăng.

Paper chủ yếu thực nghiệm trên dữ liệu không gian **chiều thấp** (2D), nơi mật độ còn có ý nghĩa hình học.

## 3. Nhạy tham số

Chất lượng DBSCAN phụ thuộc vào:

- `Eps`
- `MinPts`
- cách chọn `k` cho k-dist
- distance metric
- thứ tự dữ liệu (ở biên cụm)

Các ca thường gặp:

| Tình huống | Hậu quả |
|---|---|
| `Eps` quá nhỏ | Nhiều điểm thành noise; cụm bị xé |
| `Eps` quá lớn | Các cụm gần nhau bị gộp |
| `MinPts` quá nhỏ | Quá nhiều core point; dễ gộp qua cầu nối |
| `MinPts` quá lớn | Cụm thưa bị mất; nhiều noise |
| `k` trong k-dist quá nhỏ | Knee nhiễu, không ổn định |
| `k` quá lớn | Knee bị làm phẳng, khó chọn |

## 4. Border point phụ thuộc thứ tự

Khi một border point nằm trong lân cận của hai cụm:

- Paper nói nó thuộc cụm **được phát hiện trước**.
- Thứ tự quét dữ liệu có thể đổi chủ sở hữu border point.
- Label vector có thể khác nếu đổi thứ tự dòng dữ liệu, dù cấu trúc cụm gần như không đổi.

Repo có test:

```text
test_border_point_assignment_depends_on_scan_order
```

Đây là lý do khi so sánh với sklearn cần kiểm soát thứ tự dữ liệu.

## 5. Không có objective toàn cục

DBSCAN không tối ưu một hàm như k-means/CLARANS. Vì vậy:

- Không có “hàm mất mát” để theo dõi hội tụ.
- Không có `k` để chọn theo elbow.
- Chất lượng được đánh giá qua cấu trúc mật độ và các metric bên ngoài (ARI/NMI nếu có label).
- Khó so sánh trực tiếp với các phương pháp tối ưu objective.

## 6. Runtime và index

- Brute-force `O(n²)` không phù hợp dữ liệu rất lớn.
- KD-tree/R*-tree giảm trung bình còn `O(n log n)` ở chiều thấp.
- Worst case vẫn `O(n²)`.
- Hiệu quả index giảm khi số chiều tăng.
- Trong repo, CLARANS nhanh hơn do budget tìm kiếm bị giới hạn, không phải do CLARANS ưu việt hơn.

## 7. Không xử lý tốt cụm có mật độ thay đổi

Ví dụ:

- Một cụm dày ở gần tâm.
- Một cụm thưa ở ngoài.
- Một `Eps` không thể đồng thời:
  - đủ nhỏ để không gộp cụm dày với nhiễu,
  - đủ lớn để nhận cụm thưa.

Đây là động lực cho các phương pháp như OPTICS và HDBSCAN.

## 8. Alternatives

### OPTICS

- Xây dựng **reachability plot** thay vì một nhãn cứng với một `Eps`.
- Có thể phát hiện cụm ở nhiều mức mật độ.
- Phù hợp khi mật độ thay đổi.

### HDBSCAN

- Xây dựng hierarchy của các cluster theo mật độ.
- Tự chọn cụm ổn định, giảm bớt phụ thuộc một `Eps` toàn cục.
- Có thể xem là hướng mở rộng tự nhiên của DBSCAN.

### Các hướng khác

- Chọn `Eps` theo local density.
- Dùng distance metric học được.
- Kết hợp DBSCAN với giảm chiều hoặc feature selection.
- Dùng spatial index chuyên dụng cho dữ liệu lớn.

## 9. Trạng thái phần bonus trong repo

`Report/sections/03_bonus.typ` hiện vẫn là placeholder TODO của M4:

- Varying-density clusters experiment.
- High-dimensional distance concentration experiment.
- Hyperparameter sensitivity sweep.
- Optional OPTICS/HDBSCAN comparison.
- Optional modern real dataset.

Vì vậy khi bảo vệ cần nói rõ:

- Phần **lý thuyết hạn chế** đã có trong report/video.
- Phần **thực nghiệm bonus** chưa hoàn thiện trong repo tại thời điểm tổng hợp này.
- Không nên nhận là đã chạy sensitivity/OPTICS nếu chưa có file kết quả.

## 10. Những điểm cần nhớ

- DBSCAN mạnh vì **không giả định hình dạng cụm**, nhưng yếu vì **một `Eps` toàn cục**.
- High-dimensional data làm distance mất ý nghĩa.
- Border point có thể phụ thuộc thứ tự.
- Runtime không chỉ phụ thuộc `n` mà còn index, chiều, mật độ.
- OPTICS/HDBSCAN là hướng mở rộng tự nhiên, không phải “DBSCAN sửa lỗi”.
