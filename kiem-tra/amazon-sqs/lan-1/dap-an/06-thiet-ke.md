# Đáp án bài 6. Thiết kế và phản biện

Thang 0–4 xem README.md.

### Câu 1 (thành phần: FIFO queue; Throughput; Lambda event source mapping)
**Đáp án mẫu:** FIFO high throughput, group = customerId, dedup = orderId. Lambda, batch ≤10, MaximumConcurrency 160, ReportBatchItemFailures. 800/s × 0,2s = 160 lời gọi đồng thời (hàm gọi tuần tự). Tồn sau đỉnh (1.200−800)×300 = 120.000; rút với 700/s mất khoảng 171s; đơn cuối đỉnh chờ 450−300 = 150s < 300s. Gửi 1.200/s < 9.000 TPS. Idempotency bằng bản ghi có điều kiện duy nhất và idempotency key sang API. Một đơn lỗi chỉ chặn group của khách đó; maxReceiveCount và DLQ, có alarm; visibility ≥ 6 × timeout.

**Ý bắt buộc:** 1. FIFO high throughput, group theo khách 2. Phép tính concurrency và độ trễ 3. Giới hạn tốc độ gọi API 4. Idempotency ở consumer 5. Xử lý lỗi không lan sang khách khác

**Để được 4 điểm:** Nêu rằng concurrency không phải rate limiter chính xác (lời gọi nhanh hơn 200ms sẽ vượt 800/s, cần limiter); DLQ làm hổng thứ tự của khách đó; FIFO với partial batch phải dừng ở lỗi đầu trong group; thời gian chờ retry tính vào hạn 5 phút.

**Lỗi nghiêm trọng:** Dùng standard queue, hoặc một group duy nhất, hoặc dựa vào dedup để chống trừ tiền hai lần.

**Ôn lại nếu sai:** FIFO, scaling, idempotency

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/enable-high-throughput-fifo.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.md

### Câu 2 (thành phần: SNS fan-out; Retention; Polling)
**Đáp án mẫu:** Producer lưu hồ sơ vào S3, publish sự kiện nhỏ (tham chiếu, amount) lên SNS. Ba queue standard subscribe; kho long polling 20s; kế toán retention 14 ngày (> 6 ngày), DLQ 14 ngày; chống gian lận dùng filter policy amount > 20.000.000. Consumer idempotent; S3 lifecycle giữ object lâu hơn retention; alarm AgeOfOldestMessage. Thêm hệ thống = thêm queue và subscription.

**Ý bắt buộc:** 1. Claim check vì vượt 1 MiB 2. Fan-out mỗi hệ thống một queue 3. Retention đủ cho 6 ngày 4. Filter policy 5. Long polling

**Để được 4 điểm:** Long polling vẫn trả ngay nên không trái yêu cầu 2 giây; thời gian phần còn lại sau 6 ngày để rút tồn đọng; phương án EventBridge chấp nhận được nếu thỏa mọi ràng buộc.

**Lỗi nghiêm trọng:** Một queue chung cho ba consumer, hoặc gửi thẳng 5 MB qua SNS/SQS.

**Ôn lại nếu sai:** Fan-out, filtering, retention

**Nguồn:** https://docs.aws.amazon.com/sns/latest/dg/sns-message-filtering.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-short-and-long-polling.md ; CHƯA KIỂM CHỨNG: giới hạn kích thước message của SNS; cú pháp numeric filter

### Câu 3 (thành phần: Visibility timeout; Polling; Delay; DLQ và redrive)
**Đáp án mẫu:** 1) Một group khiến cả hệ thống tuần tự; dùng standard (hoặc nhiều group) và idempotent. 2) Mức tối đa (12h) làm job của worker chết chạy lại quá muộn; visibility ngắn (< 2 phút) kèm heartbeat ChangeMessageVisibility. 3) Short polling tốn request rỗng; long polling 20s. 4) maxReceiveCount=1 đẩy job sang DLQ chỉ sau một lần worker chết; đặt 3–5, DLQ 14 ngày, alarm. 5) Timer tối đa 15 phút và FIFO không có timer từng message; dùng EventBridge Scheduler. 6) Purge xóa hết job, trái yêu cầu; deploy rolling, worker dừng êm.

**Ý bắt buộc:** 1. Đủ ít nhất 5/6 lỗi với hậu quả 2. Visibility ngắn + heartbeat 3. Scheduler cho 24h 4. Không purge 5. Idempotency

**Để được 4 điểm:** Thấy được giới hạn 12h, purge mất tới 60s, và heartbeat cần dừng khi job treo.

**Lỗi nghiêm trọng:** Đồng ý visibility 12h hoặc tin FIFO thay được idempotency.

**Ôn lại nếu sai:** Visibility, polling, DLQ, delay

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-short-and-long-polling.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-message-timers.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-delay-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_PurgeQueue.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.md
