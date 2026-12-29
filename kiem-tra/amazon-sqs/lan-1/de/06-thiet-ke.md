# Bài 6. Thiết kế và phản biện (3 câu, 12 điểm, đạt từ 9)

Nộp: sơ đồ, cấu hình chính kèm giá trị, phép tính, đánh đổi và phương án đã loại.

### Câu 1
Hệ thống thanh toán đơn hàng tại Singapore:
- Đỉnh 1.200 đơn/giây kéo dài 5 phút, sau đó 100 đơn/giây.
- Đơn của cùng một khách phải xử lý đúng thứ tự; không được trừ tiền hai lần.
- API thanh toán cho tối đa 800 lời gọi/giây, mỗi lời gọi mất 200 ms.
- Mọi đơn phải được xử lý trong 5 phút kể từ khi nhận.
- Một đơn lỗi không được làm khách khác bị chờ.

Thiết kế và chứng minh bằng số rằng đạt cả năm điều kiện.

### Câu 2
Mỗi đơn hàng sinh một sự kiện, kèm hồ sơ 2–5 MB, khoảng 50.000 sự kiện/ngày. Ba hệ thống cần dùng:
- Kho: cần trong vòng 2 giây.
- Kế toán: có thể ngừng hệ thống 6 ngày liên tục để đối soát, không được mất sự kiện nào.
- Chống gian lận: chỉ quan tâm đơn trên 20 triệu đồng.

Ràng buộc thêm: chi phí request khi vắng khách phải thấp; thêm hệ thống thứ tư không được sửa producer.

### Câu 3
Phản biện đề xuất sau, chỉ ra vấn đề, hậu quả và phương án thay thế. Yêu cầu nghiệp vụ: 10.000 job xuất báo cáo/ngày, mỗi job chạy 20 giây đến 40 phút; worker chết thì job phải được chạy lại trong 2 phút; email nhắc khách đúng 24 giờ sau khi báo cáo xong; không mất job.

> 1. Dùng một FIFO queue, một message group cho cả hệ thống; FIFO exactly-once nên worker không cần idempotent.
> 2. Visibility timeout đặt mức tối đa để không bao giờ chạy trùng.
> 3. 50 worker short polling liên tục để giảm độ trễ.
> 4. `maxReceiveCount = 1`, DLQ để retention giống queue nguồn, không cần alarm.
> 5. Nhắc email bằng message timer 24 giờ.
> 6. Mỗi lần deploy thì purge queue cho sạch.
