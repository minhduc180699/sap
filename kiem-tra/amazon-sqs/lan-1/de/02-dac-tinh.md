# Bài 2. Đặc tính (6 câu, 24 điểm, đạt từ 18)

Nêu con số, hành vi và lý do. Không tra tài liệu.

### Câu 1
Một consumer nhận message từ queue có visibility timeout 30 phút. Sau 10 phút xử lý, nó gọi `ChangeMessageVisibility` với giá trị 60 giây.
a) Message hiện lại lúc nào?
b) Nếu công việc kéo dài 15 giờ, có thể gia hạn liên tục cho đến khi xong không? Bạn xử lý thế nào?

### Câu 2
Consumer nhận message nhưng không xóa, số message "in flight" tăng mãi. Điều gì xảy ra khi chạm trần, ở standard queue và FIFO queue? Cách polling có làm biểu hiện khác đi không?

### Câu 3
Queue đang có 10.000 message chờ. Bạn đổi delay của queue từ 0 thành 10 phút. So sánh tác động ở standard và FIFO. Nếu chỉ muốn hoãn riêng một message thì làm thế nào ở mỗi loại, giới hạn bao lâu?

### Câu 4
Hệ thống gửi 3 triệu message, mỗi message 150 KB (coi 1 KB = 1.024 byte).
a) Gửi từng message thì bị tính bao nhiêu request gửi?
b) Gộp batch tối đa được mấy message, và khi đó tổng là bao nhiêu request gửi?
c) Nếu message là 3 MB thì làm thế nào?

### Câu 5
Team cần FIFO queue xử lý 2.000 message/giây tại Region Singapore. Cấu hình mặc định có đáp ứng không? Cần thay đổi những gì ở queue và ở cách gửi?

### Câu 6
Nêu ba yêu cầu mà khi gặp bạn sẽ không chọn SQS (hoặc không chỉ dùng SQS). Với mỗi yêu cầu, giải thích đặc tính nào của SQS gây ra và bạn dùng gì thay.
