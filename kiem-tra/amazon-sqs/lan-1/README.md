# Bộ kiểm tra làm chủ: Amazon SQS (lần 1)

Trình độ: người đi làm, trung cấp. 26 câu, 104 điểm.

## Bản đồ phạm vi

Ô ghi số câu trong bài.

| Thành phần | B1 | B2 | B3 | B4 | B5 | B6 |
|---|---|---|---|---|---|---|
| Message và receipt handle | 3 | | 1 | 1 | | |
| Standard queue | 5 | 6 | | | | |
| FIFO queue và message group | 4, 5 | 5 | 2 | 2 | 2 | 1 |
| Deduplication | 4 | | | 2 | | |
| Visibility timeout | 1 | 1 | 1 | | | 3 |
| Short/long polling | 2 | | | | | 2, 3 |
| Delay queue, message timer | 1 | 3 | | | | 3 |
| Retention | | 6 | | | 4 | 2 |
| DLQ và redrive | 6 | | 2 | 1 | 4 | 3 |
| Throughput, batch, in-flight, chi phí | | 2, 4, 5 | | | | 1 |
| Lambda event source mapping | | | 4 | 3 | 1 | 1 |
| SNS fan-out | | | 3 | 3 | 3 | 2 |
| Bảo mật (access policy, SSE/KMS) | | | 3 | 3 | 3 | |
| Giám sát (CloudWatch) | | | 4 | | 1, 2, 3 | |

Quan hệ chính: producer → queue → consumer (poll, xóa); visibility → nhận lại → maxReceiveCount → DLQ → redrive; SNS → nhiều queue; queue → Lambda; queue policy và KMS key quyết định ai gửi được.

## Hình thức và thời gian (đề xuất)

| Bài | Số câu | Điểm | Đạt | Thời gian | Hình thức |
|---|---|---|---|---|---|
| 1. Khái niệm | 6 | 24 | 18 | 30 phút | viết, không tài liệu |
| 2. Đặc tính | 6 | 24 | 18 | 45 phút | viết, không tài liệu |
| 3. Quan hệ và luồng | 4 | 16 | 12 | 45 phút | sơ đồ, không tài liệu |
| 4. Thực hành | 3 | 12 | 9 | 120 phút | trên AWS, được tra tài liệu |
| 5. Chẩn đoán | 4 | 16 | 12 | 45 phút | viết, không tài liệu |
| 6. Thiết kế và phản biện | 3 | 12 | 9 | 90 phút | viết, được tra tài liệu |

Làm theo thứ tự 1 → 6. Không mở thư mục `dap-an/` trước khi nộp xong cả bộ.

## Thang điểm mỗi câu

0 sai bản chất hoặc bỏ trống; 1 nhớ từ nhưng hiểu sai; 2 đúng ý chính, thiếu ý bắt buộc; 3 đủ ý bắt buộc; 4 thêm phần "Để được 4 điểm". Mắc "Lỗi nghiêm trọng" thì tối đa 1 điểm. Câu thiết kế chấp nhận phương án khác nếu thỏa mọi ràng buộc.

**Đạt một bài:** từ 75% số điểm. **Làm chủ:** đạt cả 6 bài, không bù điểm giữa các bài.

## Phiếu chấm

| Bài | C1 | C2 | C3 | C4 | C5 | C6 | Tổng | Đạt? |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | /24 | |
| 2 | | | | | | | /24 | |
| 3 | | | | | — | — | /16 | |
| 4 | | | | — | — | — | /12 | |
| 5 | | | | | — | — | /16 | |
| 6 | | | | — | — | — | /12 | |

Kết luận:
Thành phần còn yếu:
