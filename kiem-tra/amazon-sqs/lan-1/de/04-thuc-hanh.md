# Bài 4. Thực hành (3 câu, 12 điểm, đạt từ 9)

Môi trường: tài khoản AWS cá nhân hoặc sandbox (không dùng production), Region `ap-southeast-1`, AWS CLI hoặc IaC. Được tra tài liệu. Đặt tiền tố `mt-sqs-` cho mọi tài nguyên.
Chi phí: SQS miễn phí 1 triệu request mỗi tháng. Chi phí Lambda, SNS, CloudWatch Logs và KMS hãy tự kiểm tra bảng giá trước khi làm; KMS key do bạn tự tạo (nếu dùng) có phí theo tháng.

### Câu 1
**Trạng thái cuối:** một standard queue và DLQ của nó, trong đó một message lỗi được nhận đúng 4 lần (không xóa) rồi nằm ở DLQ; sau đó message được đưa trở lại queue nguồn bằng chức năng của SQS (không tự gửi lại bằng tay) và được xử lý, xóa.
**Bằng chứng:** cấu hình hai queue; log từng lần nhận kèm số lần đã nhận; output của thao tác đưa về; số message cuối ở hai queue.
**Dọn dẹp:** xóa cả hai queue.

### Câu 2
**Trạng thái cuối:** một FIFO queue cùng ba thí nghiệm cho thấy: (a) thứ tự được bảo đảm trong phạm vi nào; (b) một message đã nhận nhưng chưa xóa chặn những message nào và không chặn những message nào; (c) producer gửi lại cùng nội dung mà không tự cấp ID chống trùng thì queue chỉ giữ một message.
**Bằng chứng:** lệnh đã chạy, output, và một câu giải thích cho mỗi điều.
**Dọn dẹp:** xóa queue.

### Câu 3
**Trạng thái cuối:** SNS topic → SQS queue → Lambda, queue mã hóa at rest bằng SSE-KMS và có DLQ. Publish 10 message trong đó 1 message làm hàm lỗi: 9 message tốt được xử lý đúng một lần trong lần chạy này, chỉ message lỗi vào DLQ.
**Bằng chứng:** các policy đã gắn, cấu hình nối queue với hàm, log theo từng message, nội dung DLQ.
**Dọn dẹp:** gỡ trigger, xóa hàm, subscription, topic, hai queue, log group, role; nếu tạo KMS key thì lên lịch xóa.
