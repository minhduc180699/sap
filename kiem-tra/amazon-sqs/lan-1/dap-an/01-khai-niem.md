# Đáp án bài 1. Khái niệm

Thang 0–4 xem README.md.

### Câu 1 (thành phần: Visibility timeout; Delay)
**Đáp án mẫu:** Delay ẩn message ngay khi vừa vào queue, trước lần nhận đầu tiên. Visibility timeout ẩn message sau khi một consumer đã nhận, để consumer khác không nhận trong lúc đang xử lý; hết hạn mà chưa xóa thì message hiện lại.

**Ý bắt buộc:** 1. Delay tính từ lúc gửi 2. Visibility tính từ lúc nhận 3. Hết visibility mà chưa xóa thì được giao lại

**Để được 4 điểm:** Visibility mặc định 30s, tối đa 12h; delay mặc định 0, tối đa 15 phút; visibility không bảo đảm tuyệt đối chống giao trùng.

**Lỗi nghiêm trọng:** Cho rằng hết visibility timeout thì message bị xóa.

**Ôn lại nếu sai:** Delay queue, visibility timeout

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-delay-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md

### Câu 2 (thành phần: Polling)
**Đáp án mẫu:** Short polling (mặc định, WaitTimeSeconds=0) hỏi một tập con server và trả ngay. Long polling (>0) hỏi tất cả server và chờ tới khi có message hoặc hết thời gian chờ. Short polling có thể trả rỗng vì tập server được lấy mẫu không chứa message.

**Ý bắt buộc:** 1. Short: tập con server, trả ngay 2. Long: chờ, hỏi tất cả server 3. Giải thích được phản hồi rỗng giả

**Để được 4 điểm:** Tối đa 20s; giảm số request rỗng nên giảm chi phí; long polling vẫn trả ngay khi có message, không phải luôn chờ đủ thời gian.

**Lỗi nghiêm trọng:** Cho rằng long polling làm message đến chậm hơn đúng bằng thời gian chờ.

**Ôn lại nếu sai:** Short and long polling

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-short-and-long-polling.md

### Câu 3 (thành phần: Message và receipt handle)
**Đáp án mẫu:** MessageId được trả về khi gửi, định danh message. ReceiptHandle sinh mỗi lần nhận, mỗi lần một giá trị khác; dùng để xóa hoặc đổi visibility của message đã nhận.

**Ý bắt buộc:** 1. MessageId sinh khi gửi 2. ReceiptHandle sinh mỗi lần nhận 3. Xóa bằng ReceiptHandle

**Để được 4 điểm:** Phải dùng handle của lần nhận gần nhất; dùng handle cũ thì request vẫn thành công nhưng message có thể không bị xóa.

**Lỗi nghiêm trọng:** Cho rằng xóa message bằng MessageId.

**Ôn lại nếu sai:** DeleteMessage

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_DeleteMessage.md

### Câu 4 (thành phần: FIFO message group; Deduplication)
**Đáp án mẫu:** Group ID quyết định phạm vi thứ tự: cùng nhóm thì tuần tự, khác nhóm thì song song. Deduplication ID chống nhận thêm bản gửi lặp trong cửa sổ 5 phút.

**Ý bắt buộc:** 1. Group = thứ tự và song song 2. Dedup = chống gửi trùng 3. Cửa sổ 5 phút

**Để được 4 điểm:** Group ID bắt buộc ở FIFO; content-based dedup băm SHA-256 phần body, không tính attributes; SQS vẫn nhớ ID sau khi message đã xóa.

**Lỗi nghiêm trọng:** Nhầm dedup ID với khóa thứ tự, hoặc tin rằng chống trùng vĩnh viễn.

**Ôn lại nếu sai:** Message group ID, deduplication ID

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagegroupid-property.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/using-messagededuplicationid-property.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-exactly-once-processing.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.md

### Câu 5 (thành phần: Standard queue; FIFO queue)
**Đáp án mẫu:** At-least-once: một message có thể được giao nhiều lần. Exactly-once của FIFO: SQS không tạo thêm bản trùng và loại bản gửi lặp trong 5 phút. Idempotent: xử lý lặp không đổi kết quả. Vẫn cần idempotency vì consumer có thể làm xong tác vụ rồi chết trước khi xóa, message được giao lại; producer cũng có thể gửi lại sau 5 phút.

**Ý bắt buộc:** 1. Định nghĩa đúng at-least-once 2. FIFO không loại được xử lý lặp khi consumer lỗi trước khi xóa 3. Idempotency là trách nhiệm của consumer

**Để được 4 điểm:** Nêu cách làm: ghi khóa nghiệp vụ với điều kiện duy nhất, hoặc idempotency key gửi sang dịch vụ ngoài.

**Lỗi nghiêm trọng:** Khẳng định FIFO thì không cần idempotency.

**Ôn lại nếu sai:** At-least-once, exactly-once

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-exactly-once-processing.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.md

### Câu 6 (thành phần: DLQ và redrive)
**Đáp án mẫu:** DLQ là queue chứa message xử lý không thành công. Redrive policy đặt ở queue nguồn, gồm ARN DLQ và maxReceiveCount. Redrive allow policy đặt ở DLQ, quy định queue nguồn nào được dùng nó. DLQ redrive là tác vụ chuyển message từ DLQ về queue nguồn hoặc queue khác cùng loại.

**Ý bắt buộc:** 1. DLQ là queue thường được chỉ định 2. Redrive policy ở nguồn, có maxReceiveCount 3. Allow policy ở DLQ 4. Redrive là thao tác chuyển lại

**Để được 4 điểm:** DLQ cùng loại, cùng account và Region; allow mặc định cho mọi queue; byQueue tối đa 10 ARN.

**Lỗi nghiêm trọng:** Cho rằng SQS đẩy sang DLQ dựa trên exception của consumer thay vì số lần nhận.

**Ôn lại nếu sai:** Dead-letter queues

**Nguồn:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-dead-letter-queue-redrive.md ; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/API_SetQueueAttributes.md
