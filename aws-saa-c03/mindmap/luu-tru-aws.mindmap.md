---
title: Lưu trữ trên AWS
markmap:
  colorFreezeLevel: 2
  initialExpandLevel: 2
  maxWidth: 420
---

# Lưu trữ trên AWS

## I. Đọc ghi bằng cách nào?
### Block: ổ đĩa, thường cho một máy
- **EBS**: database, ổ khởi động
- **Instance Store**: ổ ngay trong máy vật lý
- Multi-Attach: chỉ io1/io2, cùng AZ, cần phần mềm cluster
### File: nhiều máy dùng chung
- **EFS**: Linux, NFS, tự co giãn
- **FSx for Windows**: SMB, Active Directory
- **FSx for Lustre**: HPC, ML, liên kết S3
- **FSx for ONTAP**: NetApp; NFS, SMB, iSCSI
- **FSx for OpenZFS**: đang dùng ZFS
### Object: gọi qua HTTP
- **S3**: ảnh, video, log, backup
- Sửa một phần phải ghi lại cả object

## II. Cái gì hỏng thì dữ liệu vẫn còn?
### Phạm vi dữ liệu
- Một máy: **Instance Store** (stop là mất)
- Một AZ: **EBS**, S3 One Zone-IA
- Nhiều AZ: **EFS Regional**, **S3**
- Nhiều Region: **S3 + CRR**
### Snapshot EBS
- Lưu ở cấp Region, incremental
- Dùng để đổi AZ, đổi Region, mã hóa ổ cũ
- Fast Snapshot Restore: bỏ độ trễ lần đọc đầu
### Durability và Availability
- Durability: dữ liệu còn không? (S3: 11 số 9)
- Availability: lấy được ngay không? (Standard: 99,99%)
### Replication (CRR, SRR)
- Cần versioning ở hai bucket và IAM role
- Chỉ object mới; object cũ dùng Batch Replication
- Bất đồng bộ; RTC cam kết 15 phút
### Bản sao không phải là backup
- Chống sai lầm: versioning, snapshot, AWS Backup

## III. Nhanh kiểu gì?
### IOPS và throughput
- Throughput = IOPS × kích thước mỗi lượt
### Loại ổ EBS
- SSD, đọc ghi ngẫu nhiên
  - **gp3**: hầu hết trường hợp
  - **io2**: IOPS rất cao, độ trễ ổn định
- HDD, đọc ghi tuần tự
  - **st1**: dùng thường xuyên
  - **sc1**: ít dùng, rẻ nhất
### S3: làm song song
- Multipart Upload: nên từ 100 MB, bắt buộc trên 5 GB
- Byte-Range Fetches: tải xuống từng đoạn
- Transfer Acceleration: gửi lên từ xa
- Mỗi prefix: 3.500 ghi, 5.500 đọc mỗi giây
- CloudFront: nhiều người đọc cùng nội dung
### Throughput của EFS
- Elastic: tải khó đoán
- Provisioned: biết rõ nhu cầu
- Bursting: theo dung lượng đang chứa

## IV. Dữ liệu nóng hay lạnh?
### Lớp S3: giữ rẻ thì lấy ra đắt hoặc lâu
- **Standard**: dùng thường xuyên
- **Standard-IA**: khoảng mỗi tháng một lần, tối thiểu 30 ngày
- **One Zone-IA**: như trên, tạo lại được
- **Glacier Instant**: mỗi quý một lần, tối thiểu 90 ngày
- **Glacier Flexible**: chờ vài phút đến 12 giờ, tối thiểu 90 ngày
- **Deep Archive**: chờ 12 đến 48 giờ, tối thiểu 180 ngày
- **Intelligent-Tiering**: không biết mẫu truy cập
### Lifecycle
- Một chiều, từ nóng xuống lạnh
- Thêm luật cho các phiên bản cũ
### Bẫy chi phí
- Xóa sớm vẫn trả đủ thời gian tối thiểu
- File nhỏ ở IA tính tối thiểu 128 KB
- EBS trả theo dung lượng đã đặt

## V. Ai được đọc, ai được xóa?
### Quyền truy cập S3
- Cùng tài khoản: IAM hoặc bucket policy cho phép
- Khác tài khoản: cả hai bên cho phép
- Deny luôn thắng
- Block Public Access: cầu dao tổng
- Access Points: mỗi nhóm một cửa
### Mã hóa: ai giữ khóa?
- **SSE-S3**: AWS lo hết
- **SSE-KMS**: bạn đặt quyền, có nhật ký dùng khóa
- **SSE-C**: gửi khóa kèm mỗi yêu cầu
- **Client-side**: mã hóa trước khi gửi
### Bốn nấc chống xóa
- 1\. Versioning: lỡ tay
- 2\. MFA Delete: lộ mật khẩu
- 3\. Object Lock Governance: nhân viên thường
- 4\. Object Lock Compliance: tất cả, kể cả root
### Đường đi riêng tư
- Gateway Endpoint: EC2 tới S3, miễn phí
- CloudFront + OAC: giữ bucket riêng tư

## VI. Đưa dữ liệu vào AWS
### Chuyển nhà
- **DataSync**: qua mạng, theo lịch
- **Snow Family**: dữ liệu lớn, mạng yếu (ngừng nhận khách mới)
- **Transfer Family**: SFTP/FTPS vào S3, EFS
### Sống ở hai nơi: Storage Gateway
- **S3 File Gateway**: NFS, SMB
- **Volume Cached**: tại chỗ chỉ giữ phần hay dùng
- **Volume Stored**: toàn bộ dữ liệu tại chỗ
- **Tape Gateway**: thay băng từ

## VII. Bảy nguyên tắc
- Chọn theo cách đọc ghi trước, rồi mới xét giá
- S3 là điểm xuất phát mặc định
- Hỏi "cái gì hỏng thì mất?"
- Bản sao chống hỏng hóc, phiên bản chống sai lầm
- Dữ liệu nào cũng cần kế hoạch nguội đi và biến mất
- Mặc định là đóng
- Tính cả tiền lấy ra
