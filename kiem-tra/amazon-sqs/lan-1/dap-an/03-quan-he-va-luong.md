# Đáp án bài 3. Quan hệ và luồng

Thang 0–4 xem README.md.

### Câu 1 (thành phần: Message và receipt handle; Visibility timeout)
**Đáp án mẫu:** Gửi (nhận MessageId) → lưu dự phòng trên nhiều server → consumer poll, nhận kèm ReceiptHandle → ẩn theo visibility → xử lý → DeleteMessage (hoặc hết retention). Bị kill trước khi xóa: hết visibility message hiện lại, consumer khác nhận và có thể trừ tiền lần hai nếu không idempotent. Tiến trình treo tỉnh lại gọi xóa bằng handle cũ: request có thể báo thành công nhưng không bảo đảm xóa; tác dụng phụ có thể đã chạy hai lần.

**Ý bắt buộc:** 1. Đủ các bước, đúng thứ tự 2. Giao lại sau visibility 3. Handle cũ không đáng tin 4. Cần idempotency

**Để được 4 điểm:** SQS có thể xóa message dù đang bị consumer khác giữ khóa; bản sao trên server không sẵn sàng có thể làm message xuất hiện lại.

**Lỗi nghiêm trọng:** Cho rằng SQS tự biết consumer đã xử lý xong.

**Ôn lại nếu sai:** Vòng đời message

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_DeleteMessage.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md

### Câu 2 (thành phần: FIFO message group; DLQ và redrive)
**Đáp án mẫu:** A1 được nhận tối đa 3 lần, trong lúc đó A2, A3 bị chặn. B1, B2 xử lý song song bình thường. Sau đó A1 sang DLQ, A2 rồi A3 được xử lý, tức là A2 chạy mà A1 chưa thành công. Không gắn DLQ khi thao tác sau phụ thuộc thao tác trước.

**Ý bắt buộc:** 1. Chỉ group A bị chặn 2. A1 sang DLQ sau khi quá 3 lần nhận 3. Chuỗi nghiệp vụ của A bị hổng thứ tự 4. Nêu trường hợp không dùng DLQ

**Để được 4 điểm:** Lưu ý một lần nhận có thể lấy nhiều message cùng group, nên A2 có thể nằm chung batch và cũng tăng receive count; redrive A1 sau đó sẽ đứng sau các message đến trước nó.

**Lỗi nghiêm trọng:** Cho rằng toàn queue bị chặn, hoặc A1 bị bỏ qua ngay lần lỗi đầu.

**Ôn lại nếu sai:** FIFO với DLQ

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-available-cloudwatch-metrics.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagegroupid-property.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-dead-letter-queue-redrive.md ; CHƯA KIỂM CHỨNG: chi tiết nhiều message cùng group trong một batch làm tăng receive count

### Câu 3 (thành phần: SNS fan-out; Bảo mật)
**Đáp án mẫu:** S3 gửi vào SNS (topic policy cho s3.amazonaws.com sns:Publish, điều kiện SourceArn/SourceAccount). SNS đẩy vào từng queue (subscription; queue policy cho sns.amazonaws.com sqs:SendMessage với SourceArn là topic). Lambda event source mapping chủ động poll queue (execution role có Receive, Delete, GetQueueAttributes, qua AWSLambdaSQSQueueExecutionRole) rồi gọi hàm đồng bộ. Một hàm lỗi chỉ làm queue của nó tồn đọng, vào DLQ của nó; S3, SNS và nhánh kia không bị ảnh hưởng.

**Ý bắt buộc:** 1. SNS đẩy, Lambda poll 2. Đúng policy ở đúng tài nguyên 3. Cô lập lỗi giữa hai nhánh

**Để được 4 điểm:** Raw message delivery: nếu tắt, body là JSON bọc của SNS; queue policy tối đa 20 statement.

**Lỗi nghiêm trọng:** Cho rằng SQS tự đẩy message vào Lambda bằng quyền resource policy của hàm, hoặc SNS cần execution role của Lambda.

**Ôn lại nếu sai:** Fan-out, access policy

**Nguồn:** https://docs.aws.amazon.com/AmazonS3/latest/userguide/grant-destinations-permissions-to-s3.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-subscribe-queue-sns-topic.md ; https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.md ; https://docs.aws.amazon.com/sns/latest/dg/sns-large-payload-raw-message-delivery.md

### Câu 4 (thành phần: Lambda event source mapping; Giám sát)
**Đáp án mẫu:** Duration tăng → cùng lượng message cần nhiều concurrency hơn, mapping mở rộng thêm (bắt đầu 5, tăng tới 300 mỗi phút, tối đa 1.250) → database bị dồn thêm. Nếu hàm timeout/lỗi: Lambda giảm dần concurrency, message hiện lại sau visibility, receive count tăng, có thể vào DLQ dù message không sai. Queue: Visible và AgeOfOldest tăng. Chỉnh MaximumConcurrency trên mapping; đổi lại tồn đọng lâu hơn, độ trễ tăng, cần retention đủ. Xong sự cố thì redrive DLQ.

**Ý bắt buộc:** 1. Chuỗi Lambda → queue → metric 2. Message lành có thể vào DLQ 3. Dùng maximum concurrency 4. Nêu đánh đổi

**Để được 4 điểm:** Phân biệt maximum concurrency với reserved concurrency (reserved thấp gây throttle); visibility ≥ 6 lần timeout; maxReceiveCount ≥ 5.

**Lỗi nghiêm trọng:** Cho rằng tăng concurrency là cách chữa, hoặc message mất khi Lambda lỗi.

**Ôn lại nếu sai:** Scaling và error handling

**Nguồn:** https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.md ; https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-available-cloudwatch-metrics.md
