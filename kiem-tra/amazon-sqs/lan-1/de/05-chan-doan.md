# Bài 5. Chẩn đoán (4 câu, 16 điểm, đạt từ 12)

Mỗi câu: nêu nguyên nhân gốc, bằng chứng nào loại trừ các giả thuyết khác, cách kiểm chứng và cách sửa.

### Câu 1
Từ sáng nay, một số khách nhận 3 email xác nhận giống hệt nhau. Tuần trước team tăng memory của hàm từ 256 MB lên 512 MB.

```
Queue (standard): VisibilityTimeout=60, ReceiveMessageWaitTimeSeconds=20,
  RedrivePolicy={maxReceiveCount:3}, SqsManagedSseEnabled=true
Lambda: Timeout=10s, BatchSize=10, FunctionResponseTypes=[]
Metric: Duration p99=1.2s, Throttles=0, Errors>0
DLQ: 10 message

Log (rút gọn)
09:00:02 req=a1 sent email order=501 ... (9 dòng, order 501–509)
09:00:02 req=a1 ERROR ValueError: invalid email address order=510
09:01:02 req=b7 sent email order=501 ... (lại 501–509)
09:01:02 req=b7 ERROR ValueError: invalid email address order=510
09:02:03 req=c3 sent email order=501 ... (lại 501–509)
09:02:03 req=c3 ERROR ValueError: invalid email address order=510
```

### Câu 2
Đơn hàng được xác nhận chậm, độ trễ tăng đều suốt từ sáng. Hôm nay lưu lượng tăng lên khoảng 5 message/giây, tuần trước khoảng 1 message/giây.

```
Queue: orders.fifo, VisibilityTimeout=180, ContentBasedDeduplication=false
Lambda: Timeout=30s, BatchSize=10, reserved concurrency=100, ReportBatchItemFailures bật
Metric: ApproximateNumberOfMessagesVisible tăng đều, ApproximateAgeOfOldestMessage tăng đều,
  ConcurrentExecutions=1, Errors=0, Throttles=0, Duration trung bình 4s, DLQ=0
Log: xử lý mỗi message khoảng 400 ms
receive-message (3 mẫu):
  MessageGroupId=order-service  MessageDeduplicationId=ord-88121
  MessageGroupId=order-service  MessageDeduplicationId=ord-88122
  MessageGroupId=order-service  MessageDeduplicationId=ord-88123
```

### Câu 3
Từ tối qua, kho không nhận được đơn mới. Bộ phận phân tích, cũng đăng ký cùng topic đó, vẫn nhận bình thường. Hôm qua đội bảo mật có đợt rà soát "bật mã hóa đúng chuẩn".

```
Queue kho: standard, VisibilityTimeout=30, ReceiveMessageWaitTimeSeconds=20,
  KmsMasterKeyId=alias/aws/sqs
Queue policy: Allow Principal sns.amazonaws.com, Action sqs:SendMessage,
  Condition ArnEquals aws:SourceArn = arn:aws:sns:ap-southeast-1:111122223333:orders
SNS topic orders: NumberOfMessagesPublished=300, NumberOfNotificationsDelivered=300,
  NumberOfNotificationsFailed=300
Consumer kho: chạy bình thường, log "0 messages received"
```

### Câu 4
Thứ Sáu 14:00, kỹ sư mở DLQ để xử lý 120 đơn lỗi thì thấy trống.

```
Source queue (standard): MessageRetentionPeriod=1209600, VisibilityTimeout=60, maxReceiveCount=3
DLQ: MessageRetentionPeriod=345600, DelaySeconds=0
Dòng thời gian:
  T2 08:00–10:00  producer gửi 120 đơn
  T2 – T5 09:00   consumer bị tắt để nâng cấp
  T5 09:00        bật consumer bản mới, mọi đơn đều lỗi parse
  T5 09:15        alarm: DLQ ApproximateNumberOfMessagesVisible=120
Metric DLQ: NumberOfMessagesReceived=0, NumberOfMessagesDeleted=0
CloudTrail: không có PurgeQueue, DeleteQueue, StartMessageMoveTask
```
