# Lưu trữ trên AWS: dữ liệu nên nằm ở đâu, và vì sao

### Tiểu luận đi kèm [02-storage-services.md](02-storage-services.md): đọc để hiểu lý do, sau đó các bảng trong file gốc sẽ dễ nhớ hơn

---

## Lời mở: Vì sao AWS có nhiều dịch vụ lưu trữ đến vậy?

File gốc liệt kê S3, EBS, EFS, FSx, Instance Store, Storage Gateway, DataSync, Snow Family, mỗi thứ vài gạch đầu dòng. Đọc xong dễ nảy ra câu hỏi: tất cả đều "lưu dữ liệu", sao không gộp thành một dịch vụ thật tốt?

Vì không thể. Một nơi lưu trữ lý tưởng phải **nhanh, rẻ, không bao giờ mất dữ liệu và cho nhiều máy dùng chung**. Bốn điều này kéo nhau về các hướng ngược nhau:

- Muốn **nhanh** thì dữ liệu phải nằm sát máy tính. Nhưng nằm sát một máy thì máy khác khó dùng chung, và máy hỏng thì dữ liệu dễ mất theo.
- Muốn **bền** thì phải chép ra nhiều nơi cách xa nhau. Nhưng chép xa thì ghi chậm hơn và tốn tiền hơn.
- Muốn **rẻ** thì phải dùng thiết bị chậm, hoặc chấp nhận chờ khi cần lấy lại.

Mỗi dịch vụ lưu trữ của AWS là **một cách thỏa hiệp** giữa bốn điều đó. Hiểu nó đã hy sinh điều gì để được điều gì thì bạn không cần học thuộc nó dùng khi nào.

### Năm câu hỏi của người thiết kế

Trước bất kỳ dữ liệu nào, hãy hỏi lần lượt:

| # | Câu hỏi | Quyết định điều gì | Phần |
|---|---|---|---|
| 1 | Ứng dụng **đọc ghi bằng cách nào**? | Block, file hay object | I |
| 2 | **Cái gì hỏng** thì dữ liệu vẫn phải còn? | Một máy, một AZ hay nhiều AZ, nhiều Region | II |
| 3 | Cần **nhanh kiểu gì**? | Loại ổ, cách tải lên và tải xuống | III |
| 4 | Dữ liệu **nóng hay lạnh**, và sẽ nguội đi thế nào? | Lớp lưu trữ, lifecycle | IV |
| 5 | **Ai được đọc, ai được xóa**? | Policy, mã hóa, versioning, khóa | V |

Nếu dữ liệu đang nằm ngoài AWS thì có thêm câu thứ sáu: **nó đi vào bằng đường nào?** (Phần VI)

Thứ tự này có chủ ý. Câu 1 loại được nhiều phương án nhất, vì ứng dụng thường không đổi được cách nó đọc ghi. Các câu sau chỉ tinh chỉnh trong nhóm còn lại.

---

## Phần I. Ba cách đọc ghi: block, file, object

### 1.1. Sửa một chữ trong file 10 GB

Hãy xem chuyện gì xảy ra khi bạn sửa một chữ trong một file 10 GB.

**Block (khối).** Ổ đĩa là một dãy ô nhỏ được đánh số. Hệ điều hành biết chữ đó nằm ở ô số mấy và chỉ ghi lại ô đó. Rất nhanh. Nhưng ổ đĩa không biết "file" là gì, nó chỉ thấy các ô. Hệ điều hành của máy đang gắn ổ mới là bên giữ tấm bản đồ "file nào ở ô nào".

**File (tệp).** Có một máy chủ đứng giữa giữ tấm bản đồ đó thay cho mọi người. Các máy khác gửi yêu cầu qua mạng: "mở file này, sửa đoạn này". Vì chỉ có một người giữ bản đồ nên nhiều máy dùng chung được mà không giẫm chân nhau. Cái giá là mỗi thao tác phải đi qua mạng.

**Object (đối tượng).** Bạn không sửa được một phần. Bạn gửi cả gói lên, đặt cho nó một cái tên, và lấy về bằng cái tên đó qua HTTP. Muốn đổi một chữ thì gửi lại cả object. Đổi lại, hệ thống đơn giản đến mức mở rộng gần như vô hạn và rất rẻ.

| | Block | File | Object |
|---|---|---|---|
| Hình dung | Ổ cứng cắm vào máy | Ổ mạng chung của văn phòng | Kho gửi đồ, đưa mã là lấy được |
| Ai dùng được | Thường là một máy | Nhiều máy cùng lúc | Bất kỳ ai gọi được HTTP và có quyền |
| Sửa một phần | Được, rất nhanh | Được | Không, phải ghi lại cả object |
| Dung lượng | Phải đặt trước | Tùy loại, EFS tự co giãn | Không giới hạn |
| Dịch vụ | **EBS**, **Instance Store** | **EFS**, **FSx** | **S3** |

### 1.2. Những điều suy ra được ngay

- **Database tự cài trên EC2 dùng EBS**, vì database liên tục sửa những mẩu nhỏ ở vị trí bất kỳ.
- **Ổ khởi động của EC2 là block**, vì hệ điều hành cần một ổ đĩa để khởi động từ đó.
- **Ảnh, video, log, bản backup hợp với S3**, vì chúng được ghi một lần rồi chỉ đọc.
- **Nhiều web server cần chung một thư mục upload thì dùng EFS**, vì ứng dụng quen mở file theo đường dẫn và cần thấy cùng nội dung.

"Thư mục" trong S3 thực ra không tồn tại. `anh/2025/meo.jpg` là một cái tên dài có chứa dấu `/`, giao diện chỉ vẽ nó thành thư mục cho dễ nhìn. Phần đầu của tên gọi là **prefix**, sẽ gặp lại ở Phần III.

### 1.3. Vì sao không gắn một EBS cho nhiều máy?

Có tính năng **Multi-Attach** (chỉ dòng io1/io2, cùng một AZ, tối đa 16 máy). Nhưng nhớ lại: với block, mỗi máy tự giữ bản đồ riêng. Hai máy cùng ghi mà không biết về nhau sẽ ghi đè lên nhau và làm hỏng dữ liệu. Hệ thống file thông thường như XFS, EXT4 không chịu được điều này. Multi-Attach chỉ dành cho phần mềm cluster biết tự phối hợp. Nhu cầu "nhiều máy chung file" bình thường thì đáp án là EFS hoặc FSx.

### 1.4. Chọn hệ thống file theo "ngôn ngữ" của ứng dụng

EFS và bốn loại FSx khác nhau trước hết ở việc **ai đang nói chuyện với nó**:

| Ứng dụng của bạn | Chọn | Vì sao |
|---|---|---|
| Linux, cần thư mục chung, không muốn quản lý gì | **EFS** | Nói giao thức NFS, tự co giãn |
| Windows, dùng Active Directory | **FSx for Windows File Server** | Nói giao thức SMB, hiểu quyền kiểu Windows |
| Siêu tính toán, huấn luyện ML, xử lý video | **FSx for Lustre** | Chia file ra nhiều máy chủ để đọc song song, liên kết được với S3 |
| Đang dùng NetApp, hoặc cần cả NFS, SMB và iSCSI | **FSx for NetApp ONTAP** | Giữ nguyên công cụ và cách vận hành cũ |
| Đang dùng ZFS | **FSx for OpenZFS** | Như trên, cho thế giới ZFS |

Triết lý của FSx là **không bắt bạn viết lại ứng dụng**. Ứng dụng quen hệ thống file nào, AWS vận hành giúp hệ thống file đó.

> **Mới, có thể chưa vào đề thi:** AWS đã có **S3 Files**, cho phép mount một bucket S3 thành hệ thống file NFS. Ranh giới giữa file và object đang mờ dần, nhưng cách suy luận ở trên vẫn đúng.

---

## Phần II. Khoảng cách và sự sống còn

### 2.1. Dữ liệu ở càng xa một điểm hỏng, càng dễ sống sót

Đây là trục quan trọng nhất của kiến trúc lưu trữ. Hãy xếp các dịch vụ theo phạm vi mà dữ liệu của nó trải ra:

```
GẦN MÁY TÍNH                                                    XA MÁY TÍNH
nhanh nhất, mong manh nhất                        chậm hơn, khó mất hơn

Instance Store  →   EBS    →   EFS Regional, S3   →   S3 + replication (CRR)
một máy vật lý     một AZ         nhiều AZ                nhiều Region

Mất khi:
máy dừng/hỏng      AZ sập       cả Region gặp nạn       gần như không
```

**Instance Store** là ổ cứng nằm ngay trong máy chủ vật lý. Không đi qua mạng nên nhanh nhất. Nhưng khi bạn *stop* rồi *start*, EC2 có thể chạy trên máy vật lý khác, còn ổ cứng thì ở lại. Vì vậy dữ liệu mất. Khởi động lại (*reboot*) thì không mất, vì vẫn ở máy cũ. Hợp với cache, file tạm, hoặc hệ thống tự nhân bản dữ liệu.

**EBS** là ổ đĩa nối qua mạng nội bộ. Máy hỏng thì gắn ổ sang máy khác. Nhưng ổ nằm trong **một AZ**, và chỉ gắn được cho máy trong AZ đó. Vì sao AWS không trải EBS ra nhiều AZ? Vì mỗi lần ghi sẽ phải chờ các AZ khác xác nhận, và database sẽ chậm đi thấy rõ. EBS chọn tốc độ.

**EFS (loại Regional) và S3** chép dữ liệu ra ít nhất ba AZ. Một AZ sập, dữ liệu vẫn đọc được.

### 2.2. Snapshot: cách EBS thoát khỏi AZ của nó

Snapshot là bản chụp ổ EBS tại một thời điểm. AWS cất nó trong hạ tầng S3, tức là ở cấp Region (bạn không thấy nó trong bucket của mình). Từ một ý này suy ra được cả nhóm thủ thuật trong file gốc:

- **Chuyển ổ sang AZ khác**: chụp snapshot, tạo ổ mới từ snapshot ở AZ mới.
- **Chuyển sang Region khác**: chụp, copy snapshot sang Region kia, tạo ổ.
- **Mã hóa một ổ chưa mã hóa**: chụp, copy và bật mã hóa, tạo ổ mới. Phải đi vòng vì không bật mã hóa trực tiếp trên ổ đang có được.

Snapshot là **incremental**: lần sau chỉ lưu những khối đã thay đổi. Bạn vẫn xóa được snapshot cũ thoải mái, AWS giữ lại những khối mà snapshot mới còn cần.

Có một chi tiết hay bị bỏ qua. Ổ tạo từ snapshot dùng được ngay, nhưng dữ liệu được kéo về dần, nên lần đọc đầu tiên của mỗi khối sẽ chậm. **Fast Snapshot Restore** trả thêm tiền để bỏ độ trễ này.

### 2.3. Durability và Availability: hai lời hứa khác nhau

- **Durability (độ bền)**: dữ liệu có **còn** không?
- **Availability (độ sẵn sàng)**: ngay lúc này có **lấy được** không?

Ngân hàng đóng cửa Chủ nhật thì tiền của bạn không rút được (không sẵn sàng) nhưng vẫn còn (bền).

S3 được thiết kế cho độ bền 11 số 9: gửi 10 triệu object thì trung bình khoảng 10.000 năm mới mất một. Độ sẵn sàng thì thấp hơn nhiều, 99,99% với S3 Standard, tức là có thể có khoảng 53 phút mỗi năm không truy cập được.

**One Zone-IA** cũng ghi 11 số 9, nhưng con số đó chỉ tính hỏng hóc thiết bị *bên trong* một AZ. Nếu cả AZ bị phá hủy, dữ liệu mất. Vì thế nó chỉ hợp với thứ **tạo lại được**, như ảnh thumbnail hoặc bản sao phụ.

### 2.4. Replication: ra khỏi Region

Nhiều AZ vẫn là một Region. Khi luật yêu cầu bản sao ở nơi khác, khi cần phòng thảm họa cấp Region, hoặc khi người dùng ở châu lục khác cần đọc nhanh, bạn dùng **Cross-Region Replication (CRR)**. Còn **Same-Region Replication (SRR)** dùng để gom log về một chỗ hoặc giữ bản sao ở tài khoản khác.

Các điều kiện của nó đều có lý do:

- **Phải bật versioning ở cả hai bucket**, vì S3 sao chép theo từng phiên bản.
- **Phải có IAM role**, vì S3 đang thay mặt bạn đọc một bucket và ghi vào bucket kia.
- **Chỉ áp dụng cho object mới**, tính từ lúc bật. Object cũ cần **Batch Replication**.
- **Là bất đồng bộ**: bản sao đến trễ. Cần cam kết 15 phút thì bật **Replication Time Control**.

### 2.5. Bản sao không phải là backup

Độ bền và replication bảo vệ bạn khỏi **phần cứng hỏng**. Chúng không bảo vệ bạn khỏi **chính bạn**. Nếu ứng dụng ghi đè file bằng dữ liệu rác, S3 sẽ giữ gìn đống rác đó với độ bền 11 số 9, và replication sẽ chép nó sang Region kia.

Muốn chống sai lầm thì phải quay về được **quá khứ**: versioning, snapshot, hoặc **AWS Backup** (đặt lịch và quản lý backup tập trung cho EBS, EFS, FSx, S3 và nhiều dịch vụ khác). Phần V nói tiếp ý này.

---

## Phần III. Nhanh, nhưng nhanh kiểu gì?

### 3.1. IOPS và throughput

- **IOPS**: số lượt đọc ghi mỗi giây. Giống số chuyến xe máy giao hàng.
- **Throughput**: lượng dữ liệu mỗi giây. Giống tổng số tấn hàng chuyển được.

```
Throughput = IOPS × kích thước mỗi lượt
```

Ổ **st1** có tối đa 500 IOPS và 500 MB/s. Hai con số này khớp nhau khi mỗi lượt là 1 MB:

- Đọc log tuần tự, mỗi lượt 1 MB: 500 × 1 MB = **500 MB/s**. Rất tốt so với giá.
- Database đọc ngẫu nhiên, mỗi lượt 16 KB: 500 × 16 KB = **8 MB/s**. Không dùng nổi.

Cùng một ổ, hai kết quả khác hẳn. Đĩa từ (HDD) phải di chuyển đầu đọc nên chỉ giỏi đọc liền mạch. SSD không có bộ phận chuyển động nên nhảy đi đâu cũng nhanh. Bảng loại ổ EBS vì thế rút lại còn hai câu hỏi:

```
Đọc ghi nhỏ, ngẫu nhiên (database, ổ khởi động)?  → SSD
   ├─ Hầu hết trường hợp                                     → gp3
   └─ Cần IOPS rất cao, độ trễ ổn định, độ bền cao hơn       → io2

Đọc ghi lớn, tuần tự (big data, log)?              → HDD
   ├─ Dùng thường xuyên                                      → st1
   └─ Ít dùng, cần rẻ nhất                                   → sc1
```

**gp3 thay gp2** vì một ý: với gp2, muốn thêm IOPS phải mua thêm dung lượng dù không cần. gp3 tách hai thứ ra, thiếu cái gì mua cái đó. Mức tối đa cụ thể nằm trong bảng của [file gốc](02-storage-services.md), kèm số cũ mà đề thi có thể còn dùng.

### 3.2. S3 nhanh nhờ làm song song

Một yêu cầu tới S3 không nhanh bằng EBS. Nhưng S3 nhận được rất nhiều yêu cầu cùng lúc, nên mọi cách tăng tốc đều là **chia nhỏ ra làm song song**:

| Vấn đề | Cách giải | Cơ chế |
|---|---|---|
| Tải lên file lớn | **Multipart Upload** | Cắt thành nhiều phần gửi cùng lúc. Phần nào lỗi chỉ gửi lại phần đó. Nên dùng từ 100 MB, bắt buộc khi trên 5 GB |
| Tải xuống file lớn | **Byte-Range Fetches** | Nhiều kết nối, mỗi kết nối lấy một đoạn |
| Người gửi ở rất xa bucket | **Transfer Acceleration** | Vào mạng riêng của AWS ở điểm gần nhất, thay vì đi cả quãng đường qua Internet |
| Quá nhiều yêu cầu mỗi giây | **Chia ra nhiều prefix** | Giới hạn 3.500 lượt ghi và 5.500 lượt đọc mỗi giây tính cho *từng* prefix. Mười prefix thì đọc được 55.000 |
| Nhiều người đọc cùng nội dung | **CloudFront** | Giữ bản sao gần người dùng, S3 đỡ phải trả lời |

Transfer Acceleration và CloudFront dễ lẫn. Cả hai dùng chung các điểm biên, nhưng một bên giúp **gửi lên**, một bên chủ yếu giúp **đọc xuống nhiều lần**.

### 3.3. Tốc độ của EFS

EFS có ba cách tính throughput, thực chất là ba cách trả tiền:

- **Elastic**: dùng bao nhiêu trả bấy nhiêu. Lựa chọn mặc định khi tải khó đoán.
- **Provisioned**: đặt trước một mức. Hợp khi bạn biết rõ mình cần bao nhiêu và cần đều đặn.
- **Bursting**: tốc độ tăng theo dung lượng đang chứa (50 MB/s mỗi TB). Bẫy ở đây là hệ thống chứa ít dữ liệu nhưng đọc nhiều sẽ bị chậm.

---

## Phần IV. Nhiệt độ của dữ liệu

### 4.1. Phần lớn dữ liệu nguội đi theo thời gian

Hóa đơn tháng này được mở mỗi ngày. Hóa đơn năm ngoái thỉnh thoảng mới cần. Hóa đơn năm năm trước chỉ giữ vì luật bắt. Trả cùng một giá cho cả ba là lãng phí.

Các lớp S3 đều xoay quanh một sự đánh đổi: **giá giữ càng rẻ thì giá lấy ra càng đắt hoặc càng lâu.**

| Lớp | Giá giữ, mỗi GB/tháng* | Lấy ra | Giữ tối thiểu | Dành cho |
|---|---|---|---|---|
| **Standard** | ~$0,023 | Tức thì, miễn phí lấy | Không | Dùng thường xuyên |
| **Standard-IA** | ~$0,0125 | Tức thì, trả phí theo GB | 30 ngày | Khoảng mỗi tháng một lần |
| **One Zone-IA** | ~$0,01 | Như trên | 30 ngày | Như trên, và tạo lại được |
| **Glacier Instant Retrieval** | ~$0,004 | Tức thì, phí cao hơn | 90 ngày | Khoảng mỗi quý một lần |
| **Glacier Flexible Retrieval** | ~$0,0036 | Vài phút đến 12 giờ | 90 ngày | Khoảng mỗi năm một lần |
| **Glacier Deep Archive** | ~$0,001 | 12 đến 48 giờ | 180 ngày | Gần như không bao giờ |

*\*Giá tham khảo ở us-east-1, dùng để thấy tỷ lệ. Xem trang giá của AWS khi tính thật. "Miễn phí lấy" chưa tính phí mỗi request và phí truyền dữ liệu ra Internet.*

### 4.2. Vì sao "ít truy cập" lại nghĩa là khoảng một tháng một lần?

Standard-IA rẻ hơn Standard khoảng $0,0105 mỗi GB, nhưng mỗi lần đọc tốn khoảng $0,01 mỗi GB. Vậy nếu đọc toàn bộ dữ liệu **một lần mỗi tháng**, hai lớp gần như hòa vốn. Đọc nhiều hơn thì IA đắt hơn. Từ "infrequent" trong đề thi có nguồn gốc là phép tính này.

Hai cái bẫy cũng từ mô hình giá mà ra:

- **Thời gian giữ tối thiểu**: xóa file ở Standard-IA sau 5 ngày vẫn trả đủ 30 ngày.
- **File nhỏ**: Standard-IA, One Zone-IA và Glacier Instant Retrieval tính tiền tối thiểu 128 KB mỗi object. Một triệu file 5 KB chuyển sang IA có thể đắt hơn để yên. Lifecycle hiện nay mặc định không chuyển object dưới 128 KB.

### 4.3. Khi không biết nhiệt độ: Intelligent-Tiering

Nếu không đoán được mẫu truy cập, S3 tự theo dõi từng object và chuyển tầng giúp bạn. Bạn trả một khoản phí theo dõi nhỏ cho mỗi object, đổi lại không có phí lấy ra. Đây giống như mua bảo hiểm: khi đã biết chắc dữ liệu nóng hay lạnh thì tự chọn lớp sẽ rẻ hơn.

### 4.4. Lifecycle: viết sẵn cuộc đời của dữ liệu

Khi *biết* dữ liệu nguội đi thế nào, bạn viết thành luật:

```
Ngày 0      Standard                     log mới, đọc liên tục
Ngày 30     Standard-IA                  thỉnh thoảng tra cứu
Ngày 90     Glacier Flexible Retrieval   gần như chỉ để lưu
Ngày 365    Xóa                          hết giá trị
```

Lifecycle chỉ đi **một chiều, từ nóng xuống lạnh**. Muốn đưa object lạnh về nóng thì phải tự khôi phục và copy lại.

Nếu bật versioning, hãy thêm luật cho **các phiên bản cũ**. Không có luật này, mỗi lần ghi đè để lại một bản nữa và hóa đơn cứ tăng dù số file nhìn thấy không đổi.

EFS dùng cùng tư duy với các lớp Standard, IA và Archive: file lâu không đụng tới sẽ tự chuyển xuống lớp rẻ hơn.

### 4.5. Trả tiền cho chỗ đã đặt hay cho phần đã dùng

Với **S3 và EFS**, bạn trả cho lượng dữ liệu thật sự có. Với **EBS thông thường** (gp3, io2, st1...), bạn trả cho **dung lượng đã đặt**: tạo ổ 1 TB mà dùng 50 GB vẫn trả 1 TB, kể cả khi ổ không gắn vào máy nào. Vì thế ổ EBS bị bỏ quên là một trong những khoản lãng phí phổ biến nhất.

---

## Phần V. Ai được đọc, ai được xóa

### 5.1. Quyền truy cập S3: hai phía cùng có tiếng nói

- **IAM policy** gắn vào người: "người này được làm gì?"
- **Bucket policy** gắn vào kho: "kho này cho ai vào?"

Trong **cùng tài khoản**, một bên cho phép là đủ. **Khác tài khoản** thì cả hai bên phải đồng ý, giống như vào công ty khác: sếp bạn cử đi, và bên kia cho vào. Trong mọi trường hợp, một lệnh **Deny** rõ ràng luôn thắng.

**Block Public Access** là cầu dao tổng: khi bật, mọi policy hay ACL mở bucket ra công cộng đều bị vô hiệu. Nó tồn tại vì quá nhiều vụ lộ dữ liệu bắt nguồn từ một dòng cấu hình sai. Nó chỉ chặn truy cập *công cộng*, không ảnh hưởng quyền của người dùng nội bộ.

Khi một bucket phục vụ nhiều nhóm và bucket policy dài đến mức không ai dám sửa, dùng **Access Points**: mỗi nhóm một cửa riêng với policy riêng.

### 5.2. Mã hóa: câu hỏi thật là "ai giữ chìa khóa?"

S3 mặc định mã hóa mọi object mới. Vì vậy câu hỏi không còn là "có mã hóa không" mà là bạn muốn kiểm soát chìa khóa tới đâu:

| Cách | Ai giữ khóa | Chọn khi |
|---|---|---|
| **SSE-S3** | AWS lo hết | Chỉ cần dữ liệu được mã hóa |
| **SSE-KMS** | Nằm trong KMS, bạn đặt quyền | Cần biết ai dùng khóa, lúc nào, và cần thu hồi được |
| **SSE-C** | Bạn gửi khóa kèm mỗi yêu cầu | Buộc phải tự giữ khóa nhưng vẫn để S3 mã hóa |
| **Client-side** | Bạn, mã hóa trước khi gửi | AWS không được thấy dữ liệu gốc |

SSE-KMS còn tạo ra lớp bảo vệ thứ hai: đọc được bucket mà không có quyền dùng khóa thì vẫn không đọc được nội dung. Cái giá là mỗi lần đọc ghi có thể phải gọi KMS, vừa tốn phí vừa có giới hạn tốc độ. **S3 Bucket Keys** giảm số lần gọi này.

### 5.3. Bốn nấc bảo vệ khỏi việc xóa

Mỗi nấc chống một đối thủ mạnh hơn:

1. **Versioning** chống **lỡ tay**. Xóa chỉ đặt một *delete marker* che file đi, bản cũ còn nguyên. Ghi đè cũng giữ bản cũ.
2. **MFA Delete** chống **kẻ lấy được mật khẩu**. Xóa vĩnh viễn một phiên bản cần thêm mã xác thực.
3. **Object Lock, chế độ Governance** chống **nhân viên thông thường**. Chỉ người có quyền đặc biệt mới vượt qua được.
4. **Object Lock, chế độ Compliance** chống **tất cả**, kể cả root. Chưa hết hạn thì không ai xóa được phiên bản đó.

Đề nói "quy định pháp lý, không ai được xóa trong 7 năm" thì là nấc 4. Đề nói "tránh xóa nhầm" thì nấc 1 là đủ. **Legal hold** là khóa không có ngày hết hạn, dùng khi có tranh chấp và chưa biết phải giữ đến bao giờ.

### 5.4. Đường đi của dữ liệu cũng cần riêng tư

EC2 ở private subnet muốn đọc S3 mà không ra Internet thì dùng **Gateway Endpoint**, miễn phí. Cơ chế có ở Phần IV của [tiểu luận về mạng](TIEU-LUAN-mang-aws.md).

Với website tĩnh, có hai cách. Cách cũ là bật static website hosting và mở bucket ra công cộng. Cách nên dùng là **giữ bucket riêng tư, đặt CloudFront phía trước và dùng OAC** để chỉ CloudFront đọc được. Cách này còn cho bạn HTTPS với tên miền riêng, thứ mà website endpoint của S3 không hỗ trợ.

---

## Phần VI. Đưa dữ liệu vào AWS

### 6.1. Hỏi trước: chuyển nhà hay sống ở hai nơi?

- **Chuyển nhà**: dữ liệu sang AWS rồi ở luôn. Bạn cần một công cụ **vận chuyển**: DataSync hoặc Snow.
- **Sống ở hai nơi**: ứng dụng vẫn chạy tại công ty nhưng muốn dùng kho trên AWS lâu dài. Bạn cần một **cây cầu**: Storage Gateway.

Phân biệt được hai điều này là trả lời được phần lớn câu hỏi hybrid.

### 6.2. Vận chuyển qua mạng hay bằng xe?

Làm một phép chia trước khi chọn:

```
Thời gian = Dữ liệu (bit) / Băng thông (bit/giây)

100 TB qua 1 Gbps    ≈ 9 ngày    → qua mạng được
500 TB qua 100 Mbps  ≈ 463 ngày  → không thể qua mạng
```

Đó là khi dùng hết 100% đường truyền, thực tế sẽ lâu hơn.

- **DataSync**: chuyển qua mạng, có lịch chạy, giới hạn băng thông và kiểm tra toàn vẹn. Khi nguồn ở on-premises thì cài một agent tại đó. Chuyển giữa các dịch vụ lưu trữ AWS thì thường không cần agent.
- **Snow Family**: AWS gửi thiết bị tới, bạn chép vào rồi gửi trả. Đường truyền quá chậm thì xe tải nhanh hơn cáp.
- **Transfer Family**: đối tác vẫn gửi bằng SFTP/FTPS như cũ, file rơi thẳng vào S3 hoặc EFS.

> **Thực tế hiện nay:** Snow đã ngừng nhận khách mới. AWS hướng sang DataSync hoặc **Data Transfer Terminal** (mang ổ cứng của bạn đến điểm của AWS để tải lên). Đề thi vẫn có thể hỏi Snow, nên logic "dữ liệu lớn, mạng yếu thì chọn Snowball" vẫn cần nhớ.

### 6.3. Storage Gateway: phiên dịch viên đặt tại công ty

Ứng dụng cũ chỉ biết nói NFS, SMB, iSCSI hoặc băng từ. AWS thì nói bằng API. Storage Gateway đứng giữa, dịch lại và giữ một phần dữ liệu hay dùng tại chỗ cho nhanh. Tên từng loại chính là ngôn ngữ mà ứng dụng đang nói:

| Ứng dụng đang dùng | Loại | Dữ liệu chính nằm ở |
|---|---|---|
| Thư mục chia sẻ (NFS, SMB) | **S3 File Gateway** | S3, mỗi file là một object |
| Ổ đĩa (iSCSI), muốn bớt ổ cứng tại chỗ | **Volume Gateway, Cached** | AWS, tại chỗ chỉ giữ phần hay dùng |
| Ổ đĩa (iSCSI), cần toàn bộ dữ liệu tại chỗ | **Volume Gateway, Stored** | Công ty, AWS giữ bản backup |
| Phần mềm backup ra băng từ | **Tape Gateway** | S3 và Glacier, giả làm băng từ |

Cached và Stored hay bị nhầm. Hãy hỏi: **đứt mạng thì còn đủ dữ liệu không?** Stored thì đủ. Cached thì chỉ còn phần trong cache.

---

## Phần VII. Ghép lại: một website bán hàng

Công ty X mở website cho người bán đăng ảnh sản phẩm. Hãy đi qua từng loại dữ liệu bằng năm câu hỏi ban đầu.

```
                     Người dùng
                         │
                    CloudFront ──(OAC)──► S3: ảnh sản phẩm (bucket riêng tư)
                         │                 │
                        ALB                ├─ sự kiện ─► Lambda ─► S3: thumbnail
                    ┌────┴────┐            ├─ lifecycle ► lớp rẻ hơn
                 EC2 (AZ-a) EC2 (AZ-b)     └─ CRR ─────► Region dự phòng
                  │  │         │  │
      EBS gp3 ◄───┘  └── EFS ──┘  └───► EBS gp3
   (ổ khởi động)   (thư mục chung)    (ổ khởi động)

   Văn phòng: file server ── S3 File Gateway ──► S3: tài liệu nội bộ
```

| Dữ liệu | Suy luận | Chọn |
|---|---|---|
| Hệ điều hành của EC2 | Cần ổ đĩa, đọc ghi nhỏ, mức vừa phải | EBS gp3 |
| Thư mục plugin mà mọi web server cùng đọc | Nhiều máy, nhiều AZ, Linux | EFS |
| Ảnh gốc sản phẩm | Ghi một lần, đọc nhiều, không được mất | S3 Standard, sau CloudFront |
| Thumbnail | Mất thì tạo lại từ ảnh gốc, nhưng vẫn được đọc nhiều | S3 Standard; nếu ít đọc mới xét One Zone-IA |
| Ảnh của sản phẩm đã ngừng bán | Không rõ còn ai xem | Intelligent-Tiering |
| Log truy cập | Nóng 30 ngày, sau đó nguội | S3 + lifecycle |
| Hóa đơn phải giữ 7 năm | Luật cấm xóa, hầu như không đọc | Glacier Deep Archive + Object Lock Compliance |
| File tạm khi xử lý ảnh | Mất cũng được, cần nhanh | Instance Store |
| File server ở văn phòng | Ứng dụng cũ vẫn chạy tại chỗ | S3 File Gateway |

Dòng thumbnail đáng chú ý. "Tạo lại được" khiến ta nghĩ ngay đến One Zone-IA, nhưng thumbnail được đọc liên tục nên phí lấy ra sẽ ăn hết phần tiết kiệm. Một điều kiện khớp chưa đủ, phải xét cả năm câu hỏi.

Kiến trúc này không có "kho tốt nhất". Mỗi loại dữ liệu nằm ở nơi có sự thỏa hiệp hợp với nó. **Đó là toàn bộ triết lý của lưu trữ trên AWS.**

### Bảy nguyên tắc rút ra

1. **Chọn theo cách ứng dụng đọc ghi trước**, rồi mới xét giá.
2. **S3 là điểm xuất phát mặc định.** Chỉ rời S3 khi ứng dụng cần ổ đĩa hoặc hệ thống file thật sự.
3. **Hỏi "cái gì hỏng thì mất?"** cho từng nơi chứa dữ liệu.
4. **Bản sao chống hỏng hóc, phiên bản chống sai lầm.** Thường cần cả hai.
5. **Dữ liệu nào cũng cần kế hoạch nguội đi và biến mất.**
6. **Mặc định là đóng.** Mở từng quyền một, và có lý do.
7. **Tính cả tiền lấy ra**, đừng chỉ nhìn tiền giữ.

---

## Phần VIII. Từ hiểu sang làm bài thi

### 8.1. Đọc đề theo ràng buộc

| Đề nói | Ràng buộc thật sự | Hướng đáp án |
|---|---|---|
| "Nhiều EC2 Linux ở nhiều AZ, dùng chung file" | File, nhiều AZ | EFS |
| "Windows, Active Directory" | Giao thức SMB | FSx for Windows |
| "HPC, dữ liệu nằm trong S3" | Đọc song song cực nhanh | FSx for Lustre |
| "IOPS cao nhất, dữ liệu tạm" | Nhanh, được phép mất | Instance Store |
| "Database, IOPS cao, không được mất" | Block, bền | io2 |
| "Ít truy cập, nhưng cần ngay lập tức" | Lạnh, không chờ được | Standard-IA hoặc Glacier Instant Retrieval |
| "Lưu 7 năm, chờ 12 giờ cũng được, rẻ nhất" | Rất lạnh, chờ được | Glacier Deep Archive |
| "Không biết mẫu truy cập" | Không đoán được nhiệt độ | Intelligent-Tiering |
| "Không ai được xóa, kể cả root" | Chống cả quản trị viên | Object Lock Compliance |
| "Ứng dụng on-premises tiếp tục chạy, lưu lên S3" | Sống ở hai nơi | Storage Gateway |
| "Chuyển NAS lên AWS theo lịch, qua mạng" | Chuyển nhà | DataSync |

### 8.2. Những chỗ trong file gốc nên hiểu kỹ hơn

- **"Tối thiểu 30 ngày ở Standard trước khi chuyển sang IA".** Đây là quy tắc quen thuộc trong tài liệu ôn thi. Trang hướng dẫn lifecycle hiện tại của AWS không còn liệt kê nó như một ràng buộc. Khi làm đề, cứ theo quy tắc 30 ngày. Khi làm thật, kiểm tra lại tài liệu. Phần chắc chắn vẫn còn là phí giữ tối thiểu 30 ngày *ở trong* IA.
- **"DataSync = continuous replication".** DataSync chạy theo lần hoặc theo lịch, không sao chép liên tục từng thay đổi.
- **"FSx for Lustre Persistent: replicated, HA".** Với loại SSD và HDD, dữ liệu được nhân bản *trong một AZ*. Nó chịu được hỏng máy chủ, không chịu được mất cả AZ.
- **"Static website: bucket phải public".** Chỉ đúng khi dùng website endpoint trực tiếp. Đi qua CloudFront với OAC thì bucket vẫn riêng tư.
- **"Database cần 50.000 IOPS → io2/io1".** Đúng theo đề cũ, khi gp3 dừng ở 16.000. Nay gp3 lên tới 80.000, nên io2 thắng nhờ độ trễ ổn định và độ bền 99,999%, không còn nhờ con số IOPS.

### 8.3. Tự kiểm tra

Hãy thử trả lời bằng lời của mình trước khi mở đáp án.

1. Vì sao EBS không gắn được sang AZ khác, còn EFS thì dùng được ở nhiều AZ?
2. S3 bền 11 số 9, vậy vì sao vẫn cần versioning?
3. Có 10 triệu file, mỗi file 10 KB, ít khi đọc. Chuyển sang Standard-IA có rẻ hơn không?
4. Vì sao st1 đạt 500 MB/s mà vẫn không hợp với database?
5. Văn phòng thường mất mạng nhưng ứng dụng phải luôn đọc được toàn bộ dữ liệu. Cached hay Stored?

<details>
<summary>Đáp án</summary>

1. EBS giữ dữ liệu trong một AZ để ghi thật nhanh. EFS Regional chép dữ liệu ra nhiều AZ và có điểm truy cập ở từng AZ, đổi lại độ trễ cao hơn.
2. Độ bền chống hỏng phần cứng. Versioning chống việc con người hoặc phần mềm xóa, ghi đè nhầm.
3. Không. Mỗi file bị tính như 128 KB, tức gần 13 lần dung lượng thật, trong khi giá mỗi GB chỉ rẻ hơn khoảng một nửa. Nên gộp file lại hoặc để ở Standard.
4. Database đọc từng mẩu nhỏ ở vị trí ngẫu nhiên nên bị chặn bởi 500 IOPS. Với mẩu 16 KB chỉ còn khoảng 8 MB/s.
5. Stored, vì toàn bộ dữ liệu nằm tại chỗ.

</details>

---

## Lời kết

Khi gặp một dịch vụ lưu trữ mới, đừng hỏi "nó có tính năng gì" trước. Hãy hỏi: **nó đặt dữ liệu ở đâu, và đã hy sinh điều gì để được như vậy?** EBS hy sinh việc dùng chung và phạm vi nhiều AZ để lấy tốc độ. S3 hy sinh khả năng sửa từng phần để lấy quy mô và giá rẻ. Glacier Deep Archive hy sinh thời gian chờ để lấy mức giá thấp nhất. Trả lời được câu đó, bạn tự suy ra được khi nào nên dùng nó.

**Đọc tiếp:**
- [02-storage-services.md](02-storage-services.md): các con số và giới hạn cụ thể
- [D-kien-truc-luu-tru.md](D-kien-truc-luu-tru.md): cây quyết định và ví dụ cấu hình
- [TIEU-LUAN-mang-aws.md](TIEU-LUAN-mang-aws.md): dữ liệu di chuyển qua mạng thế nào
- [TIEU-LUAN-triet-hoc-kien-truc-dam-may.md](TIEU-LUAN-triet-hoc-kien-truc-dam-may.md): khung tư duy chung cho cả kỳ thi
