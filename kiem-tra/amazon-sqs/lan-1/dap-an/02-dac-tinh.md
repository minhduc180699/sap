# Đáp án bài 2. Đặc tính

Thang 0–4 xem README.md.

### Câu 1 (thành phần: Visibility timeout)
**Đáp án mẫu:** a) 60 giây sau lúc gọi, tức khoảng phút thứ 11. b) Không: trần 12 giờ tính từ lúc nhận, gia hạn không đặt lại. Chia nhỏ công việc, hoặc dùng cơ chế điều phối/job riêng (vd. Step Functions) và xóa message sau khi đã bàn giao bền vững.

**Ý bắt buộc:** 1. Giá trị mới tính từ lúc gọi 2. Tổng tối đa 12 giờ 3. Có phương án cho việc dài hơn

**Để được 4 điểm:** Đặt quá thời gian còn lại thì API báo lỗi, không tự cắt về mức tối đa; nêu heartbeat; đặt 0 để trả message ngay.

**Lỗi nghiêm trọng:** Cho rằng cộng thêm vào 30 phút cũ, hoặc gia hạn được vô hạn.

**Ôn lại nếu sai:** ChangeMessageVisibility

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_ChangeMessageVisibility.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md (phần dùng Step Functions là khuyến nghị thiết kế, không lấy từ nguồn)

### Câu 2 (thành phần: Throughput, batch, in-flight)
**Đáp án mẫu:** Trần khoảng 120.000 in-flight. Standard: short polling nhận lỗi OverLimit; long polling không báo lỗi, chỉ không trả thêm message. FIFO: tối đa 120.000, không trả lỗi nhưng xử lý bị ảnh hưởng. Gỡ bằng xóa message sau xử lý, chia queue, xin tăng quota.

**Ý bắt buộc:** 1. Con số khoảng 120.000 2. Khác biệt short và long polling 3. Cách khắc phục

**Để được 4 điểm:** Theo dõi ApproximateNumberOfMessagesNotVisible; hiểu rằng long polling làm lỗi này im lặng.

**Lỗi nghiêm trọng:** Cho rằng message vượt trần bị mất hoặc SendMessage bị từ chối.

**Ôn lại nếu sai:** In-flight messages

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-fifo.md

### Câu 3 (thành phần: Delay)
**Đáp án mẫu:** Standard: không hồi tố, 10.000 message cũ không đổi. FIFO: hồi tố, message đang trong queue bị ảnh hưởng. Riêng một message: standard dùng message timer (DelaySeconds) tối đa 15 phút, ghi đè delay của queue; FIFO không hỗ trợ timer từng message.

**Ý bắt buộc:** 1. Standard không hồi tố 2. FIFO hồi tố 3. Timer chỉ có ở standard, tối đa 15 phút

**Để được 4 điểm:** Lâu hơn 15 phút thì dùng EventBridge Scheduler.

**Lỗi nghiêm trọng:** Cho rằng đặt timer được cho từng message FIFO.

**Ôn lại nếu sai:** Delay queues, message timers

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-delay-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-message-timers.md

### Câu 4 (thành phần: Throughput, batch, in-flight)
**Đáp án mẫu:** a) 150/64 làm tròn lên 3, tổng 9.000.000 request. b) Tối đa 6 message (900 KB; 7 message là 1.050 KB > 1.024 KB). Mỗi batch 900/64 làm tròn lên 15; 500.000 batch × 15 = 7.500.000. c) Vượt 1 MiB: lưu payload ở S3, gửi tham chiếu (Extended Client Library, tới 2 GB).

**Ý bắt buộc:** 1. Tính theo khối 64 KB 2. Batch giới hạn cả 10 message lẫn 1 MiB 3. Claim check qua S3

**Để được 4 điểm:** Đúng cả hai con số, nhận xét rằng batch tiết kiệm ít hơn kỳ vọng khi payload lớn.

**Lỗi nghiêm trọng:** Cho rằng một batch luôn tính là một request, hoặc giới hạn message 256 KB cũ.

**Ôn lại nếu sai:** Message quotas, billing

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-batch-api-actions.md ; https://aws.amazon.com/sqs/pricing/

### Câu 5 (thành phần: FIFO queue; Throughput)
**Đáp án mẫu:** Mặc định không: 300 TPS mỗi API (3.000 msg/s nếu batch 10). Gửi không batch thì không đủ. Hai hướng: batch (chỉ đủ nếu gom được, trung bình từ 7 message/lời gọi trở lên) hoặc bật high throughput: DeduplicationScope=messageGroup, FifoThroughputLimit=perMessageGroupId; Singapore tới 9.000 TPS. Phân tán trên nhiều group ID.

**Ý bắt buộc:** 1. 300 TPS và 3.000 msg/s 2. Hai thuộc tính high throughput 3. Nhiều message group

**Để được 4 điểm:** Giới hạn áp cho cả Send, Receive, Delete; dedup lúc này theo phạm vi group.

**Lỗi nghiêm trọng:** Cho rằng FIFO không thể vượt 300 msg/s.

**Ôn lại nếu sai:** High throughput FIFO

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/enable-high-throughput-fifo.md

### Câu 6 (thành phần: Standard queue; Retention)
**Đáp án mẫu:** Ví dụ: (1) cần đọc lại lịch sử: message bị xóa sau xử lý, giữ tối đa 14 ngày; dùng stream như Kinesis/Kafka. (2) nhiều hệ thống cùng nhận một sự kiện: một message dành cho một consumer xử lý; dùng SNS hoặc EventBridge fan-out vào nhiều queue. (3) hẹn giờ quá 15 phút: EventBridge Scheduler. (4) cần phản hồi đồng bộ: gọi API trực tiếp.

**Ý bắt buộc:** 1. Ba yêu cầu hợp lý 2. Gắn đúng đặc tính gây ra 3. Phương án thay thế phù hợp

**Để được 4 điểm:** Nêu đánh đổi của phương án thay thế (chi phí, vận hành, shard).

**Lỗi nghiêm trọng:** Cho rằng tăng retention là đọc lại được message đã xóa.

**Ôn lại nếu sai:** Retention, so sánh dịch vụ tích hợp

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-delay-queues.md ; CHƯA KIỂM CHỨNG: đặc tính của Kinesis/Kafka
