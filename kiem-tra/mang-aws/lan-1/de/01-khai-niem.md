# Bài 1. Khái niệm: Mạng AWS

**6 câu, 24 điểm, 40 phút.** Không mở tài liệu. Viết bằng lời của bạn, mỗi câu khoảng 4-8 dòng. Phần giải thích "vì sao" được chấm nặng hơn việc gọi đúng tên.

---

**Câu 1.** Đồng nghiệp chỉ vào một subnet tên `public-a` và nói: "Subnet này là public, nên EC2 nào đặt vào đây cũng ra được Internet." Điều gì thực sự làm một subnet trở thành public? Câu nói của đồng nghiệp đúng hay sai, vì sao? (Chỉ xét IPv4.)

**Trả lời:**

---

**Câu 2.** Giải thích "stateful" và "stateless" trong lọc lưu lượng mạng. Dùng ví dụ một trình duyệt gọi tới web server ở cổng 443 để cho thấy Security Group và Network ACL xử lý gói tin phản hồi khác nhau thế nào.

**Trả lời:**

---

**Câu 3.** Gateway Endpoint và Interface Endpoint đều giúp truy cập dịch vụ AWS mà không đi qua Internet. Khi tạo mỗi loại, thứ gì thực sự xuất hiện trong VPC của bạn? Từ đó giải thích: máy chủ on-premises nối vào VPC bằng Direct Connect dùng được loại nào để truy cập S3?

**Trả lời:**

---

**Câu 4.** VPC A nối với VPC B, và VPC B nối với VPC C. Máy trong A có gửi được gói tin tới C không, nếu các kết nối là VPC Peering? Nếu cả ba VPC cùng gắn vào một Transit Gateway thì sao? Giải thích sự khác nhau dựa trên bản chất của hai thứ này.

**Trả lời:**

---

**Câu 5.** Bạn cần cho tên miền gốc `cuahang.vn` (không có `www`) trỏ tới một Application Load Balancer, dùng Route 53. Phân biệt bản ghi CNAME và bản ghi Alias, rồi cho biết dùng loại nào ở đây và vì sao loại kia không dùng được.

**Trả lời:**

---

**Câu 6.** Có người nói: "CloudFront và Global Accelerator là một, vì cả hai đều đưa người dùng vào điểm biên gần nhất của AWS." Câu này đúng ở đâu và sai ở đâu? Nêu cho mỗi dịch vụ một nhu cầu mà nó phù hợp hơn hẳn dịch vụ còn lại.

**Trả lời:**
