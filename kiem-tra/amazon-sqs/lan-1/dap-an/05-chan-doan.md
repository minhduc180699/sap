# Đáp án bài 5. Chẩn đoán

Thang 0–4 xem README.md.

### Câu 1 (thành phần: Lambda event source mapping)
**Đáp án mẫu:** Gốc: không bật partial batch response; một message sai làm cả batch thất bại, 9 message đã gửi email hiện lại và bị gửi lại cho tới khi quá maxReceiveCount, rồi cả 10 vào DLQ. Loại trừ: Duration 1,2s xa timeout 10s và visibility 60s; Throttles 0; memory và SSE không liên quan. Kiểm chứng: cùng messageId, ApproximateReceiveCount tăng. Sửa: ReportBatchItemFailures và trả ID lỗi; idempotent theo order; kiểm tra email đầu vào.

**Ý bắt buộc:** 1. Cả batch bị trả lại 2. Dẫn được log làm bằng chứng 3. Bật ReportBatchItemFailures và sửa code 4. Idempotency

**Để được 4 điểm:** Chỉ bật cờ mà không sửa code thì chưa đủ; khi không còn throw, Lambda không backoff; 9 đơn trong DLQ đã gửi rồi, không redrive mù.

**Lỗi nghiêm trọng:** Kết luận do visibility timeout ngắn.

**Ôn lại nếu sai:** Partial batch response

**Nguồn:** https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.md ; https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.md

### Câu 2 (thành phần: FIFO message group)
**Đáp án mẫu:** Gốc: mọi message chung group order-service nên chỉ xử lý tuần tự một batch: 10 × 400ms = 4s, 2,5 msg/s, trong khi vào 5/s; tồn đọng tăng khoảng 9.000/giờ. Loại trừ: Errors, Throttles, DLQ bằng 0; reserved 100 nhưng chỉ dùng 1; mức 5 msg/s còn xa giới hạn throughput; ContentBasedDeduplication không liên quan vì producer đã cấp dedup ID. Sửa: group ID theo khóa nghiệp vụ cần thứ tự (orderId hoặc customerId). Kiểm chứng: ConcurrentExecutions và số group in-flight tăng.

**Ý bắt buộc:** 1. Một group dẫn tới tuần tự 2. Tính được 2,5 so với 5 3. Đổi group ID theo khóa nghiệp vụ 4. Loại high throughput và concurrency

**Để được 4 điểm:** Message đã tồn vẫn mang group cũ nên rút chậm; nêu cách xử lý phần tồn mà không phá thứ tự.

**Lỗi nghiêm trọng:** Đề xuất tăng reserved concurrency, tăng batch hoặc bật high throughput như cách chữa chính.

**Ôn lại nếu sai:** Message group, scaling FIFO

**Nguồn:** https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagegroupid-property.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md

### Câu 3 (thành phần: Bảo mật; SNS fan-out)
**Đáp án mẫu:** Gốc: queue được đổi sang AWS managed key alias/aws/sqs; key policy của nó không sửa được nên SNS không được dùng key, giao thất bại. Loại trừ: queue policy đúng; topic publish tốt, subscriber kia vẫn nhận (Delivered 300); consumer chạy, long polling không liên quan. Sửa: customer managed key cho sns.amazonaws.com kms:Decrypt và GenerateDataKey, hoặc SSE-SQS nếu chính sách cho phép. Kiểm chứng: publish thử, Failed về 0.

**Ý bắt buộc:** 1. Chỉ ra managed key không sửa policy được 2. Loại queue policy 3. Cách sửa đúng quyền 4. Kiểm chứng

**Để được 4 điểm:** Xử lý phần đã mất: phát lại từ nguồn (hoặc từ DLQ của subscription nếu có); alarm trên NumberOfNotificationsFailed.

**Lỗi nghiêm trọng:** Thêm sns vào queue policy hoặc IAM của consumer rồi cho là xong.

**Ôn lại nếu sai:** Key management cho SQS

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-key-management.md ; https://docs.aws.amazon.com/sns/latest/dg/sns-monitoring-using-cloudwatch.md

### Câu 4 (thành phần: Retention; DLQ và redrive)
**Đáp án mẫu:** Gốc: standard queue giữ nguyên enqueue timestamp khi chuyển sang DLQ. Đơn gửi sáng T2, DLQ retention 4 ngày nên hết hạn sáng T6 08:00–10:00, trước lúc mở. Loại trừ: không ai nhận hay xóa (metric 0), không Purge/Delete/redrive. Sửa: DLQ retention dài hơn nguồn (14 ngày), alarm và quy trình xử lý; khôi phục 120 đơn từ hệ thống nguồn.

**Ý bắt buộc:** 1. Timestamp không reset 2. Tính ra thời điểm hết hạn 3. DLQ retention dài hơn nguồn 4. Đơn đã mất khỏi SQS, phải lấy lại từ nguồn

**Để được 4 điểm:** FIFO thì timestamp reset khi vào DLQ; nguồn đã 14 ngày (tối đa) nên message ở nguồn lâu thì DLQ cũng chỉ còn phần còn lại, cần xử lý/lưu trữ sớm.

**Lỗi nghiêm trọng:** Cho rằng consumer mới đã xóa, hoặc đề xuất redrive để lấy lại.

**Ôn lại nếu sai:** DLQ retention

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md
