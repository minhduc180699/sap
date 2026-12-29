# Đáp án bài 4. Thực hành

Thang 0–4 xem README.md.

### Câu 1 (thành phần: DLQ và redrive; Message và receipt handle)
**Đáp án mẫu:** Tạo DLQ standard; tạo queue với RedrivePolicy maxReceiveCount=4 và visibility ngắn. Gửi 1 message, receive kèm --message-system-attribute-names ApproximateReceiveCount bốn lần, không xóa; lần receive kế tiếp làm message sang DLQ. start-message-move-task từ DLQ, nhận và xóa ở queue nguồn.

**Ý bắt buộc:** 1. maxReceiveCount=4 2. Log đủ 4 lần nhận 3. Dùng StartMessageMoveTask hoặc nút DLQ redrive 4. Hai queue rỗng cuối bài, đã dọn

**Để được 4 điểm:** Giải thích được vì sao message chỉ chuyển khi có lần receive sau khi vượt ngưỡng, và message redrive có messageId, enqueueTime mới.

**Lỗi nghiêm trọng:** Tự nhận rồi send-message sang DLQ bằng tay.

**Ôn lại nếu sai:** DLQ redrive

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-dead-letter-queue-redrive.md ; CHƯA KIỂM CHỨNG: tên tham số CLI; thời điểm chính xác message được chuyển

### Câu 2 (thành phần: FIFO message group; Deduplication)
**Đáp án mẫu:** Queue tên .fifo, ContentBasedDeduplication=true. (a) Gửi A1..A3 group A, nhận và xóa lần lượt. (b) Nhận 1 message group A (MaxNumberOfMessages=1), chưa xóa, nhận tiếp được message group B chứ không được A2. (c) Gửi hai lần cùng body không kèm dedup ID trong 5 phút, chỉ nhận được một.

**Ý bắt buộc:** 1. Đúng thứ tự trong group 2. Chứng minh A bị giữ, B vẫn ra 3. Dùng content-based dedup trong 5 phút 4. Giải thích từng điều

**Để được 4 điểm:** Chỉ ra body giống nhau nhưng attributes khác vẫn bị coi là trùng.

**Lỗi nghiêm trọng:** Đặt MaxNumberOfMessages=10 rồi kết luận không có khóa group, hoặc tự cấp dedup ID ở phần (c).

**Ôn lại nếu sai:** FIFO

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagegroupid-property.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-exactly-once-processing.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_SetQueueAttributes.md

### Câu 3 (thành phần: Lambda event source mapping; SNS fan-out; Bảo mật)
**Đáp án mẫu:** KMS key customer managed, key policy cho sns.amazonaws.com kms:GenerateDataKey và kms:Decrypt. Queue dùng key đó, policy cho SNS SendMessage theo SourceArn. Execution role thêm kms:Decrypt. Mapping bật ReportBatchItemFailures, hàm trả batchItemFailures. Visibility ≥ 6 × timeout, DLQ maxReceiveCount 5. Publish 10, log thấy 9 message một lần, message lỗi vào DLQ.

**Ý bắt buộc:** 1. Customer managed key với key policy cho SNS 2. Queue policy giới hạn SourceArn 3. Partial batch response 4. Log và DLQ đúng trạng thái

**Để được 4 điểm:** Consumer vẫn idempotent vì "đúng một lần" trong lần chạy thử không phải bảo đảm; giải thích vì sao không dùng alias/aws/sqs.

**Lỗi nghiêm trọng:** Nới quyền Principal "*" để chạy được, hoặc đổi sang SSE-SQS trái đề.

**Ôn lại nếu sai:** SSE-KMS, partial batch response

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-key-management.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-subscribe-queue-sns-topic.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.md ; CHƯA KIỂM CHỨNG: phí KMS, Lambda, SNS, CloudWatch Logs
