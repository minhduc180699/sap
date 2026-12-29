# Bài 3. Quan hệ và luồng (4 câu, 16 điểm, đạt từ 12)

Vẽ sơ đồ hoặc đánh số từng bước.

### Câu 1
Kể vòng đời một message từ lúc producer gửi đến lúc biến mất. Sau đó giả sử consumer đã trừ tiền xong thì tiến trình bị kill trước khi gọi bước tiếp theo: chuyện gì xảy ra? Nếu tiến trình cũ không chết mà chỉ bị treo, rồi tỉnh lại sau khi consumer khác đã nhận message, thì sao?

### Câu 2
FIFO queue có `maxReceiveCount = 3` và DLQ. Thứ tự gửi: A1, B1, A2, B2, A3 (chữ cái là message group). A1 luôn xử lý lỗi. Mô tả diễn biến của cả hai group. Cái gì xảy ra với tính thứ tự, và khi nào không nên gắn DLQ?

### Câu 3
Luồng: S3 bucket → SNS topic → 2 SQS queue → mỗi queue một Lambda. Liệt kê từng chặng: ai chủ động gọi ai, quyền nào phải khai báo ở đâu. Nếu một Lambda lỗi liên tục thì chặng nào bị ảnh hưởng, chặng nào không?

### Câu 4
SQS → Lambda → database. Database bỗng chậm gấp 10 lần trong 30 phút. Kể chuỗi ảnh hưởng tới Lambda, queue, metric và DLQ. Bạn chỉnh ở đâu để database không bị dồn thêm, và đổi lại mất gì?
