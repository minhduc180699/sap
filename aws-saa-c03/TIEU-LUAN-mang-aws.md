# Mạng trên AWS: hành trình của một gói tin

### Tiểu luận đi kèm [04-networking-services.md](04-networking-services.md): đọc để hiểu cơ chế, sau đó các con số trong file gốc sẽ dễ nhớ hơn

---

## Lời mở: Vì sao phần mạng khó hiểu, dù từng mảnh đều đơn giản

File [04-networking-services.md](04-networking-services.md) giống một tủ linh kiện được phân ngăn gọn gàng: VPC một ngăn, ELB một ngăn, Route 53 một ngăn, mỗi ngăn có vài gạch đầu dòng và một "exam tip". Mảnh nào đọc riêng cũng thấy đúng. Cái khó là file không nói các mảnh **ráp vào nhau thế nào**. Vì thế người đọc, kể cả người đã đi làm lâu năm, thường gặp tình trạng hiểu từng câu mà không trả lời được những câu hỏi như:

- "Public subnet" khác "private subnet" ở chỗ nào, về mặt vật lý?
- NAT Gateway nằm ở public subnet, sao lại phục vụ private subnet?
- Vì sao VPC Peering "không bắc cầu", trong khi Transit Gateway thì có?
- Global Accelerator và CloudFront đều "làm nhanh toàn cầu", vậy khác nhau ở đâu?

Các câu hỏi này cùng một gốc: mạng là thứ **không nhìn thấy được**. Khi không thấy dòng chảy thì ta chỉ còn cách học thuộc tên gọi. Tiểu luận này làm ngược lại: nó đi theo **một gói tin** từ lúc rời máy người dùng tới khi chạm vào cơ sở dữ liệu, và giới thiệu từng dịch vụ đúng ở chỗ gói tin cần đến nó.

Trước khi bắt đầu, hãy giữ trong đầu một khung tư duy gồm **ba câu hỏi**. Mọi thành phần mạng, trên AWS hay ở bất kỳ đâu, đều trả lời một trong ba câu này:

1. **Ở đâu?** Địa chỉ của nơi gửi và nơi nhận là gì? (CIDR, subnet, IP, DNS)
2. **Đi đường nào?** Gói tin đi qua những chặng nào? (route table, gateway, peering, Transit Gateway, VPN, Direct Connect)
3. **Có được phép không?** Ai được cho qua? (Security Group, NACL, endpoint policy)

Phía trên ba câu đó còn một tầng thứ tư dành cho trải nghiệm người dùng: **làm sao cho nhanh, rải đều và chịu lỗi tốt?** Đây là chỗ của Load Balancer, Route 53 routing policy, CloudFront và Global Accelerator.

Gặp dịch vụ nào, hãy hỏi trước: *nó trả lời câu hỏi nào trong bốn câu trên?* Trả lời được câu đó thì bạn đã hiểu được một nửa dịch vụ.

---

## Phần I. VPC: khoanh một mảnh đất và đánh số nhà

### 1.1. VPC là gì, nói cho đúng

Gọi VPC là "mạng ảo riêng" thì đúng nhưng chưa đủ để dùng. Cách hình dung có ích hơn: **VPC là một không gian địa chỉ IP do bạn tự chọn, đặt trong một Region, và AWS cam kết cách ly nó với mọi VPC khác.** Bên trong mảnh đất đó, bạn tự chia lô (subnet), tự làm đường (route table), tự lắp cổng (gateway) và tự đặt bảo vệ (Security Group, NACL).

Ba đặc điểm cần nhớ:

- **VPC thuộc về một Region** và trải qua tất cả AZ của Region đó.
- **Subnet thuộc về đúng một AZ.** Đây là chi tiết quan trọng nhất của toàn bộ phần thiết kế chịu lỗi: muốn hệ thống sống sót khi một AZ sập thì phải có subnet ở ít nhất hai AZ và đặt tài nguyên ở cả hai.
- **Mạng trong VPC là mạng định nghĩa bằng phần mềm.** Không có switch nào để bạn cắm dây, không có broadcast, không có ARP spoofing. Mọi gói tin đều đi qua lớp ảo hóa của AWS (Nitro), và lớp này áp dụng route table, Security Group, NACL lên từng gói. Hiểu điều này thì sẽ thấy hợp lý khi AWS "giữ lại" một số địa chỉ, hay khi Security Group gắn được vào từng card mạng.

### 1.2. CIDR: chọn kích thước mảnh đất

CIDR như `10.0.0.0/16` nghĩa là: 16 bit đầu của địa chỉ cố định (`10.0`), 16 bit còn lại tự do. 2^16 = 65.536 địa chỉ. Số sau dấu gạch chéo càng lớn thì mảnh đất càng nhỏ: `/24` là 256 địa chỉ, `/28` là 16 địa chỉ. AWS cho phép VPC từ `/16` (lớn nhất) đến `/28` (nhỏ nhất).

Ba dải địa chỉ riêng (RFC 1918) mà file gốc liệt kê, `10.0.0.0/8`, `172.16.0.0/12` và `192.168.0.0/16`, là những dải **không bao giờ được định tuyến trên Internet công cộng**. Dùng chúng thì không lo đụng địa chỉ của ai ngoài Internet.

Điều file gốc chưa nói rõ, và cũng là bài học đắt giá nhất ngoài thực tế: **chọn CIDR là quyết định khó sửa nhất trong cả thiết kế mạng.** CIDR chính của VPC không đổi được (chỉ thêm được CIDR phụ). Quan trọng hơn, hai mạng có dải địa chỉ chồng lấn sẽ **không bao giờ nối trực tiếp được với nhau**, dù bằng Peering, Transit Gateway hay VPN. Lý do đơn giản: nếu cả hai bên đều có `10.0.1.5`, router không biết gói tin gửi tới `10.0.1.5` nên đi về bên nào.

Hệ quả thực tế: nếu công ty có 30 VPC đều dùng `10.0.0.0/16` mặc định, đến ngày cần nối chúng lại thì phải dựng lại toàn bộ. Kiến trúc sư giỏi lập **kế hoạch IP** (IPAM) ngay từ đầu, chia dải lớn cho từng môi trường và từng tài khoản, và chừa chỗ cho mạng on-premise.

### 1.3. Năm địa chỉ bị giữ lại trong mỗi subnet

Subnet `10.0.0.0/24` có 256 địa chỉ nhưng chỉ dùng được 251. AWS giữ năm địa chỉ:

| Địa chỉ | Dùng cho | Vì sao |
|---|---|---|
| `.0` | Địa chỉ mạng | Quy ước IP chuẩn |
| `.1` | Router của VPC | Mỗi subnet có một "cổng mặc định" ảo |
| `.2` | DNS của AWS (Route 53 Resolver) | Máy trong VPC phân giải tên qua địa chỉ này. Thực ra DNS nằm ở địa chỉ "CIDR gốc của VPC + 2", nhưng AWS giữ `.2` ở mọi subnet |
| `.3` | Dự phòng | AWS để dành cho tương lai |
| `.255` | Broadcast | VPC **không hỗ trợ broadcast**, nhưng AWS vẫn giữ địa chỉ này để không ai dùng nhầm |

Câu thi hay gặp: "cần 29 IP cho một subnet, chọn kích thước nhỏ nhất". `/27` có 32 địa chỉ, trừ 5 còn 27, **không đủ**. Phải chọn `/26` (64 − 5 = 59).

### 1.4. Không có "subnet public" bẩm sinh

Đây là điểm mà trình bày dạng gạch đầu dòng dễ làm người đọc hiểu sai. Khi tạo subnet, không có ô nào để chọn "public" hay "private". **Một subnet trở thành "public" chỉ vì route table của nó có tuyến `0.0.0.0/0` trỏ tới Internet Gateway.** Bỏ tuyến đó đi thì subnet thành private. "Public" là **hệ quả của định tuyến**, không phải thuộc tính của subnet.

Nhưng có route tới IGW vẫn chưa đủ để một máy nói chuyện được với Internet. Máy đó còn cần **địa chỉ IP công cộng** (public IP tự cấp hoặc Elastic IP). Lý do nằm ở cách IGW hoạt động, sẽ nói ở phần sau. Như vậy một máy ra được Internet trực tiếp phải hội đủ ba điều kiện:

1. Subnet của nó có route `0.0.0.0/0 → igw-...`
2. Nó có public IP hoặc Elastic IP
3. Security Group và NACL cho phép lưu lượng đó đi qua

Thiếu một trong ba là không kết nối được. Khi xử lý sự cố mạng, hãy kiểm tra theo đúng ba câu hỏi ở Lời mở: *địa chỉ, đường đi, quyền.*

---

## Phần II. Định tuyến: con đường của gói tin

### 2.1. Route table hoạt động thế nào

Route table là danh sách các dòng "đích → đi qua đâu". Mỗi subnet gắn với đúng một route table (không gắn rõ thì dùng *main route table*). Khi gói tin rời một máy, router ảo của VPC tra bảng theo nguyên tắc **khớp tiền tố dài nhất** (*longest prefix match*): trong các dòng khớp với đích, chọn dòng cụ thể nhất.

```
Destination        Target
10.0.0.0/16        local          ← luôn có, không xóa được
10.1.0.0/16        pcx-abc        ← sang VPC khác qua peering
0.0.0.0/0          igw-xyz        ← mọi thứ còn lại ra Internet
```

Gói tin tới `10.1.5.9` khớp cả `10.1.0.0/16` lẫn `0.0.0.0/0`. Dòng `/16` cụ thể hơn nên thắng và gói tin đi qua peering. Gói tin tới `8.8.8.8` chỉ khớp `0.0.0.0/0` nên ra IGW.

Dòng `local` bảo đảm **mọi subnet trong cùng VPC luôn nói chuyện được với nhau về mặt định tuyến**. Muốn chặn giữa các subnet thì phải dùng NACL hoặc Security Group, không làm được bằng route table.

### 2.2. Internet Gateway: thực chất là một bộ dịch địa chỉ 1:1

File gốc mô tả IGW là "enables internet access, horizontally scaled, HA". Đúng, nhưng chưa nói IGW **làm gì** với gói tin.

Một EC2 có public IP `54.1.2.3` sẽ **không bao giờ thấy địa chỉ đó trên card mạng của mình**. Chạy `ip addr` trong máy chỉ thấy IP riêng `10.0.1.25`. Khi gói tin đi ra, IGW đổi địa chỉ nguồn `10.0.1.25` thành `54.1.2.3`. Khi gói tin quay về, IGW đổi ngược lại. Đây là **NAT một-một**, và IGW chỉ làm được việc này khi máy có public IP để đổi. Đó là lý do điều kiện thứ hai ở mục 1.4 là bắt buộc.

Mỗi VPC gắn tối đa một IGW. IGW không có băng thông giới hạn, không có AZ, không cần nhân đôi. Nó không phải một "máy" mà là một khả năng của nền tảng.

### 2.3. NAT Gateway: cửa một chiều

Máy trong private subnet (database, app server) đôi khi cần **đi ra** Internet, ví dụ để tải bản vá hay gọi API bên thứ ba, nhưng **không được để Internet gọi vào**. NAT Gateway giải quyết đúng nhu cầu "ra được, vào không được" này.

Cơ chế giải thích vì sao NAT Gateway phải nằm ở public subnet:

```
EC2 private (10.0.2.10)
   │  route table của private subnet: 0.0.0.0/0 → nat-gw
   ▼
NAT Gateway (nằm trong public subnet, có Elastic IP 3.4.5.6)
   │  đổi nguồn 10.0.2.10 → IP riêng của chính nó
   │  route table của public subnet: 0.0.0.0/0 → igw
   ▼
Internet Gateway: đổi IP riêng của NAT → 3.4.5.6
   ▼
Internet
```

NAT Gateway là **nhiều máy dồn về một địa chỉ** (NAT nhiều-một). Nó ghi nhớ kết nối nào do ai mở, nên gói tin trả lời được đưa về đúng máy. Còn kết nối do Internet chủ động mở vào thì NAT không có bản ghi nào để khớp, nên gói tin bị bỏ. Tính "một chiều" vì thế có sẵn trong cơ chế, không cần cấu hình thêm.

Bốn chi tiết dễ làm mất điểm hoặc mất tiền:

- **NAT Gateway chỉ sống trong một AZ.** "HA within AZ" trong file gốc nghĩa là AWS tự dự phòng phần cứng *bên trong* AZ đó. Nếu cả AZ sập thì NAT Gateway sập theo. Thiết kế chịu lỗi đúng là **mỗi AZ một NAT Gateway**, và route table của private subnet ở AZ nào trỏ tới NAT ở AZ đó. Làm vậy còn tránh được phí truyền dữ liệu chéo AZ. (Từ cuối 2025 AWS có thêm *Regional NAT Gateway*, một NAT tự trải qua nhiều AZ; đề thi phần lớn vẫn nói về loại mỗi AZ một cái.)
- **NAT Gateway tính tiền theo giờ và theo GB xử lý.** Một hệ thống kéo hàng TB từ S3 qua NAT có thể tốn tiền NAT nhiều hơn tiền EC2. Lời giải là Gateway Endpoint cho S3 (Phần IV).
- **NAT Instance** là EC2 tự chạy NAT: rẻ hơn nhưng phải tự vá lỗi, tự lo HA, và phải **tắt Source/Destination Check**. Bình thường EC2 chỉ nhận gói tin gửi đúng cho nó, còn NAT thì phải chuyển tiếp gói tin của máy khác. Hiện nay đây gần như chỉ còn là đáp án cho câu "rẻ nhất, chấp nhận tự quản lý".
- **IPv6 không cần NAT** vì địa chỉ IPv6 mà AWS cấp cho VPC mặc định đều là địa chỉ công cộng. Muốn "ra được, vào không được" với IPv6 thì dùng **Egress-only Internet Gateway**.

---

## Phần III. Kiểm soát: ai được phép đi qua

### 3.1. Hai lớp bảo vệ, hai triết lý khác nhau

AWS cho hai công cụ lọc lưu lượng. Muốn hiểu chúng thì nên bắt đầu từ ẩn dụ chứ không phải từ bảng so sánh:

> **NACL là bảo vệ ở cổng khu phố.** Ông ta đứng ở ranh giới subnet, cầm một danh sách đánh số, đọc từ trên xuống và dừng ở dòng khớp đầu tiên. Ông ta không có trí nhớ: người vừa đi ra lúc nãy, lúc quay về vẫn bị kiểm tra lại từ đầu.
>
> **Security Group là khóa cửa từng căn hộ.** Nó gắn vào từng card mạng (ENI). Nó chỉ có danh sách "những ai được vào", không có danh sách cấm. Và nó có trí nhớ: ai do chủ nhà mời ra ngoài thì lúc về được vào luôn.

Mọi dòng trong bảng so sánh của file gốc đều suy ra được từ ẩn dụ này.

### 3.2. "Stateful" và "stateless" thực chất nghĩa là gì

Một kết nối TCP có hai chiều. Khi trình duyệt (cổng `52814`) gọi web server (cổng `443`):

- Chiều đi: `client:52814 → server:443`
- Chiều về: `server:443 → client:52814`

Cổng `52814` là **cổng tạm** (*ephemeral port*). Hệ điều hành chọn ngẫu nhiên trong dải 1024–65535 cho mỗi kết nối.

**Security Group theo dõi kết nối.** Khi đã cho chiều đi qua, nó ghi nhớ bộ năm thông tin (IP nguồn, IP đích, cổng nguồn, cổng đích, giao thức) và tự cho chiều về qua mà không cần luật nào. Vì vậy chỉ cần viết "inbound 443 from 0.0.0.0/0".

**NACL không theo dõi gì cả.** Với NACL, gói tin chiều về chỉ là một gói tin bình thường từ cổng 443 tới cổng 52814. Nếu outbound của NACL không mở dải cổng tạm `1024-65535` thì phản hồi bị chặn và người dùng thấy lỗi *timeout*. Đây là lỗi kinh điển khi người ta tự viết NACL. Ví dụ NACL trong file gốc chỉ "Allow all outbound" nên chạy được, nhưng nếu siết outbound lại thì phải nhớ dải cổng tạm.

### 3.3. Những điều suy ra từ đó

- **Muốn chặn một IP cụ thể thì dùng NACL**, vì Security Group không có luật "deny". Security Group chỉ mở cửa chứ không đóng cửa riêng một người.
- **NACL xét luật theo thứ tự số**, dừng ở dòng khớp đầu tiên. Muốn chặn `1.2.3.4` mà vẫn mở port 80 cho mọi người thì luật deny phải có số nhỏ hơn luật allow.
- **Security Group xét toàn bộ luật cùng lúc**: chỉ cần một luật cho phép là gói tin được qua.
- **NACL mặc định** (tạo cùng VPC) cho phép tất cả. **NACL tự tạo mới** thì chặn tất cả cho đến khi bạn thêm luật. File gốc trước đây chỉ nhắc trường hợp đầu, nay đã bổ sung.
- **Security Group mới tạo** chặn mọi inbound và mở mọi outbound. Riêng *default Security Group* của VPC còn cho phép inbound từ chính các thành viên cùng nhóm.

### 3.4. Sức mạnh ít được nhắc: Security Group tham chiếu Security Group

Thay vì viết "DB cho phép port 3306 từ dải `10.0.1.0/24`", bạn có thể viết **"DB cho phép port 3306 từ `sg-app`"**. Nghĩa là bất kỳ máy nào mang Security Group `sg-app` đều được vào, không cần biết IP của máy đó là gì.

Ý nghĩa kiến trúc rất lớn: trong một hệ thống Auto Scaling, máy sinh ra rồi mất đi liên tục, IP thay đổi liên tục. Quy tắc theo IP sẽ không theo kịp. Quy tắc theo **danh tính** (máy này thuộc vai trò nào) thì luôn đúng. Đây là nền tảng của mô hình bảo mật nhiều tầng:

```
Internet → [sg-alb: mở 443 từ 0.0.0.0/0]
         → [sg-app: mở 8080 CHỈ từ sg-alb]
         → [sg-db : mở 3306 CHỈ từ sg-app]
```

Mỗi tầng chỉ tin tầng ngay trước nó. Kẻ tấn công vào được tầng web vẫn không chạm thẳng được database.

---

## Phần IV. Nói chuyện với dịch vụ AWS mà không ra Internet

### 4.1. Bài toán

S3, DynamoDB, SQS, Secrets Manager... đều là dịch vụ công cộng, có endpoint công cộng như `s3.ap-northeast-1.amazonaws.com`. Với một EC2 ở private subnet, tức subnet không có route tới IGW, có ba khả năng:

| Route table của private subnet | EC2 có đọc được S3 không? |
|---|---|
| Chỉ có `local` (không NAT, không endpoint) | **Không.** Gói tin tới IP công cộng của S3 không khớp dòng nào nên bị bỏ. Đây mới là trạng thái mặc định |
| `0.0.0.0/0 → nat-gw` | **Có, nhưng đi vòng**: EC2 → NAT Gateway (nằm ở public subnet) → IGW → endpoint công cộng của S3 |
| Có dòng Gateway Endpoint cho S3 | **Có, đi thẳng** tới S3 qua mạng nội bộ AWS |

Vì nhiều hệ thống đã có sẵn NAT Gateway để cài bản vá, đội vận hành thường để lưu lượng S3 đi theo đường thứ hai mà không để ý. Đường này có ba vấn đề:

1. **Tốn tiền**: mỗi GB qua NAT đều bị tính phí.
2. **Phụ thuộc**: NAT sập thì ứng dụng cũng không đọc được S3.
3. **Tuân thủ**: nhiều quy định yêu cầu dữ liệu "không bao giờ đi qua Internet". Thực ra lưu lượng NAT → S3 trong cùng Region vẫn nằm trong mạng AWS, nhưng đi qua địa chỉ công cộng nên kiểm toán viên khó chấp nhận.

VPC Endpoint giải quyết bài toán này theo hai cách rất khác nhau.

### 4.2. Gateway Endpoint: một dòng trong route table

Gateway Endpoint **không phải một thiết bị**. Tạo nó xong, AWS thêm vào route table một dòng đặc biệt:

```
pl-61a54008 (prefix list: toàn bộ dải IP của S3 trong Region)  →  vpce-...
```

Gói tin tới S3 khớp dòng này (cụ thể hơn `0.0.0.0/0`) và đi thẳng tới S3 qua đường nội bộ, không qua NAT. Vì chỉ là một quy tắc định tuyến nên nó **miễn phí** và không có giới hạn băng thông. Đổi lại:

- Chỉ dùng cho **S3 và DynamoDB** (vì lý do lịch sử).
- Chỉ dùng được **từ bên trong VPC đó**. Máy on-premise đi qua VPN hay Direct Connect không dùng ké được, vì route table của VPC không áp dụng cho lưu lượng đi vào từ bên ngoài.

### 4.3. Interface Endpoint: một card mạng đứng thay dịch vụ

Interface Endpoint tạo ra một **ENI có IP riêng** ngay trong subnet của bạn, đại diện cho dịch vụ AWS. Khi bật *Private DNS*, tên `sqs.ap-northeast-1.amazonaws.com` trong VPC được phân giải ra IP riêng đó thay vì IP công cộng. Mã ứng dụng không cần sửa gì.

Vì là một ENI thật nên Interface Endpoint:

- Gắn được Security Group (kiểm soát ai trong VPC được dùng)
- **Dùng được từ on-premise** qua VPN hoặc Direct Connect, vì nó có IP riêng định tuyến được
- **Tốn tiền** theo giờ mỗi AZ và theo GB
- Hỗ trợ hầu hết dịch vụ AWS, **kể cả S3** (S3 có cả hai loại endpoint)

Câu thi phân biệt: "S3 từ trong VPC, rẻ nhất" chọn Gateway Endpoint. "S3 từ on-premise qua Direct Connect, đi đường riêng" chọn Interface Endpoint cho S3.

Cả hai loại đều có **endpoint policy**, một lớp quyền thứ ba nằm ngoài IAM và bucket policy. Ví dụ: "qua endpoint này chỉ được truy cập bucket của công ty". Policy kiểu này chặn được việc nhân viên đẩy dữ liệu ra bucket cá nhân.

### 4.4. PrivateLink: biến dịch vụ của bạn thành "dịch vụ AWS"

Interface Endpoint chạy trên công nghệ có tên **AWS PrivateLink**, và bạn có thể dùng chính công nghệ đó cho dịch vụ của mình. Giả sử bạn là nhà cung cấp SaaS và muốn khách hàng gọi API của bạn mà không đi qua Internet:

```
VPC của bạn (provider)                 VPC của khách (consumer)
┌──────────────────────┐               ┌──────────────────────┐
│ App ← NLB            │ ◄─PrivateLink─│ Interface Endpoint   │ ← App của khách
│ (Endpoint Service)   │               │ (ENI, IP riêng)      │
└──────────────────────┘               └──────────────────────┘
```

PrivateLink khác Peering ở ba điểm, và đây là lý do nó được chọn trong các tình huống SaaS:

1. **Một chiều**: khách gọi được dịch vụ của bạn, nhưng bạn không thấy và không chạm được vào bất cứ thứ gì khác trong VPC của khách, và ngược lại.
2. **Không quan tâm CIDR chồng lấn**: khách dùng `10.0.0.0/16`, bạn cũng dùng `10.0.0.0/16`, vẫn chạy bình thường, vì khách chỉ nói chuyện với một IP riêng trong VPC của chính họ.
3. **Mở rộng tới hàng nghìn khách** mà không phải quản lý hàng nghìn kết nối peering.

---

## Phần V. Nối VPC với VPC

### 5.1. VPC Peering và chuyện "không bắc cầu"

Peering nối hai VPC như nối hai mạng LAN bằng một sợi cáp riêng: hai bên thêm route trỏ sang nhau, sau đó máy hai bên nói chuyện bằng IP riêng. Peering hỗ trợ khác tài khoản và khác Region, không có thiết bị trung gian, không giới hạn băng thông, và **không có phí giờ**, chỉ tính phí truyền dữ liệu.

"Không bắc cầu" (*non-transitive*) nghĩa là: A peering B, B peering C, **A vẫn không tới được C qua B**. Vì sao? Vì một kết nối peering chỉ nhận gói tin **có cả nguồn lẫn đích nằm trong chính hai VPC đó**. Gói tin từ A gửi tới C khi đến B không có đích thuộc B, nên AWS bỏ nó. B không phải một router; B chỉ là một VPC.

Cùng lý do đó, file gốc nhắc "no edge-to-edge routing": A peering B, B có VPN về on-premise hoặc có IGW, **A cũng không dùng ké được** đường VPN hay IGW đó.

Hậu quả là muốn nối đầy đủ *n* VPC thì cần *n(n−1)/2* kết nối: 10 VPC cần 45, 50 VPC cần 1.225. Con số này giải thích vì sao Peering hợp với số VPC ít và cố định, và vì sao cần đến Transit Gateway.

### 5.2. Transit Gateway: một router thật sự

Transit Gateway (TGW) là **router ảo cấp Region** do AWS quản lý. Mỗi VPC, VPN hay Direct Connect Gateway là một *attachment* cắm vào TGW, như cắm cáp vào cổng router. TGW có route table riêng nên nó thực sự **định tuyến**: gói tin từ A tới C vào TGW, TGW tra bảng rồi đẩy sang C. Tính "bắc cầu" ở đây không phải tính năng thêm vào mà là bản chất của một router.

Có hai điều làm TGW mạnh hơn mức "nối nhiều VPC":

- **Nhiều route table để phân vùng**: có thể cho "Prod nói chuyện với Shared Services, Dev nói chuyện với Shared Services, nhưng Prod và Dev không thấy nhau". Đây là cách thiết kế cách ly môi trường ở quy mô doanh nghiệp.
- **Điểm tập trung**: kéo một đường VPN hay Direct Connect về TGW thì mọi VPC dùng chung được. Có thể dựng một VPC "egress" chứa NAT Gateway dùng chung, hoặc một VPC "inspection" chứa tường lửa (kết hợp GWLB, Phần VII), cho toàn bộ lưu lượng đi qua.

Cái giá của TGW: tính phí theo giờ mỗi attachment và theo GB xử lý, và thêm một chặng (độ trễ tăng không đáng kể). Ra quyết định: **ít VPC, cần rẻ và nhanh nhất thì dùng Peering. Nhiều VPC, cần bắc cầu, cần quản lý tập trung thì dùng TGW.**

TGW thuộc về một Region. Nối TGW giữa các Region thì dùng *TGW peering*.

### 5.3. Cloud WAN: TGW cấp toàn cầu, quản lý bằng chính sách

Khi doanh nghiệp có TGW ở nhiều Region, cộng thêm văn phòng và trung tâm dữ liệu khắp nơi, việc nối và quản lý từng TGW bằng tay trở nên nặng nề. **Cloud WAN** cho phép mô tả cả mạng toàn cầu bằng một **chính sách** (ví dụ: "phân đoạn Prod gồm các VPC có tag `env=prod` ở mọi Region, được nói chuyện với nhau nhưng không với Dev"), sau đó AWS tự dựng và duy trì hạ tầng bên dưới. Trong đề SAA, Cloud WAN hiếm khi là đáp án. Chỉ cần nhận ra nó khi đề nói "mạng toàn cầu, nhiều Region, quản lý tập trung bằng policy".

---

## Phần VI. Nối AWS với trung tâm dữ liệu của bạn

### 6.1. Site-to-Site VPN: đường hầm mã hóa qua Internet

VPN dựng một **đường hầm IPsec** đi qua Internet công cộng. Gói tin được mã hóa, bọc trong gói tin khác, chạy trên Internet và được mở ra ở đầu bên kia. Hai đầu gồm:

- **Phía AWS**: Virtual Private Gateway (VGW, gắn vào một VPC) **hoặc Transit Gateway** (dùng chung cho nhiều VPC). Bản cũ của file gốc chỉ nhắc VGW, nhưng trong thiết kế hiện đại TGW là lựa chọn phổ biến hơn.
- **Phía bạn**: Customer Gateway, tức là bản khai báo trên AWS về router hoặc tường lửa thật đặt tại văn phòng.

Mỗi kết nối VPN luôn có **hai tunnel** tới hai điểm cuối AWS khác nhau. Lý do là AWS bảo trì từng điểm cuối theo lịch, và nếu chỉ cấu hình một tunnel thì sớm muộn bạn cũng bị mất kết nối. **Mỗi tunnel tối đa khoảng 1,25 Gbps** (loại tunnel băng thông lớn mới có thì tới 5 Gbps). Muốn vượt mức này thì dùng TGW kèm nhiều kết nối VPN và bật **ECMP** để chia tải qua nhiều tunnel. VGW không làm được việc này.

Ưu điểm của VPN: dựng trong vài phút, rẻ, mã hóa sẵn. Nhược điểm: chạy trên Internet nên **độ trễ và băng thông không ổn định**.

**Client VPN** là chuyện khác hẳn: từng *người dùng* (laptop của nhân viên làm từ xa) kết nối vào VPC bằng phần mềm OpenVPN, chứ không phải nối cả một mạng văn phòng.

### 6.2. Direct Connect: một sợi cáp thật

Direct Connect (DX) là **kết nối vật lý**. Tại một *DX location* (trung tâm dữ liệu trung lập nơi AWS đặt router), người ta đi một sợi cáp quang từ router của bạn, hoặc của nhà mạng đối tác, sang router của AWS. Lưu lượng **không đi qua Internet**, nên:

- **Băng thông ổn định, độ trễ thấp và đều.** Đây là giá trị chính, quan trọng hơn cả "nhanh".
- **Phí truyền dữ liệu ra ngoài rẻ hơn** so với đi qua Internet, nên với khối lượng lớn DX có thể rẻ hơn tổng thể.
- **Mất nhiều tuần đến nhiều tháng để triển khai**, vì có người phải kéo cáp thật. Đề có cụm "cần ngay trong tuần này" thì loại DX.

Trên sợi cáp đó, bạn tạo các **Virtual Interface (VIF)**, giống như chia làn trên một con đường:

- **Private VIF**: vào VPC (qua VGW hoặc Direct Connect Gateway)
- **Public VIF**: tới các endpoint công cộng của AWS như S3, nhưng đi bằng đường riêng
- **Transit VIF**: vào Transit Gateway (qua Direct Connect Gateway)

**Direct Connect Gateway** là một thực thể toàn cầu, cho phép một kết nối DX vào được VPC ở **nhiều Region khác nhau**.

**DX không mã hóa sẵn.** "Riêng tư" ở đây nghĩa là không đi qua Internet, không có nghĩa là được mã hóa. Có hai cách thêm mã hóa: chạy **VPN trên nền DX** (IPsec qua Public VIF hoặc Transit VIF), hoặc dùng **MACsec** (mã hóa ở tầng 2, chỉ có trên một số kết nối dedicated 10/100/400 Gbps). Bản cũ của file gốc chỉ nhắc cách đầu.

### 6.3. Thiết kế chịu lỗi cho kết nối hybrid

Một sợi DX là một điểm lỗi đơn: cáp đứt hoặc router hỏng thì mất kết nối. Các mức độ bền vững tăng dần:

1. **DX chính + VPN dự phòng**: rẻ, nhưng khi chuyển sang VPN thì băng thông giảm mạnh. Đây là đáp án quen thuộc cho câu "tiết kiệm chi phí và vẫn có dự phòng".
2. **Hai DX ở cùng một DX location** (khác thiết bị): chịu được hỏng thiết bị, không chịu được sự cố toàn bộ địa điểm.
3. **DX ở hai DX location khác nhau**: chịu được sự cố toàn địa điểm. Đây là mức AWS gọi là *maximum resiliency* khi mỗi location có hai kết nối.

Bảng VPN vs Direct Connect trong file gốc nên đọc như một câu hỏi về **ràng buộc**: thời gian triển khai (VPN thắng), độ ổn định (DX thắng), chi phí khởi đầu (VPN thắng), chi phí khi truyền khối lượng lớn (DX thường thắng), mã hóa sẵn có (VPN thắng).

---

## Phần VII. Rải tải: Elastic Load Balancing

### 7.1. "Layer 7, Layer 4, Layer 3" nghĩa là gì trong thực tế

Bảng so sánh ALB, NLB, GWLB trong file gốc dùng ký hiệu tầng OSI. Ký hiệu đó chỉ có ý nghĩa khi hiểu **mỗi loại load balancer làm gì với kết nối**:

**ALB (tầng 7) là một proxy.** Client mở kết nối TCP tới ALB và kết thúc ở đó. ALB giải mã TLS, đọc toàn bộ HTTP request (đường dẫn, host, header, cookie), quyết định gửi request tới đâu, rồi **mở một kết nối mới** tới target. Có hai kết nối tách biệt nên:

- ALB định tuyến được theo `/api/*`, theo `api.example.com`, theo header, theo query string
- Target **không thấy IP thật của client**, chỉ thấy IP của ALB. IP thật nằm trong header `X-Forwarded-For`
- ALB không có IP tĩnh. IP của nó thay đổi theo việc AWS co giãn hạ tầng bên dưới, nên phải truy cập qua tên DNS
- Target có thể là **Lambda**, vì ALB hiểu request đủ để chuyển thành một sự kiện

**NLB (tầng 4) chuyển tiếp luồng.** NLB không đọc nội dung. Nó nhìn bộ năm thông tin của kết nối, băm ra một target và chuyển nguyên luồng gói tin tới target đó. Vì không đọc và không mở kết nối mới nên:

- **Độ trễ cực thấp**, cỡ trăm micro giây, và chịu được hàng triệu request mỗi giây
- **Giữ nguyên IP nguồn** của client
- **Có IP tĩnh mỗi AZ** (gắn Elastic IP được). Đây là lý do NLB là đáp án cho câu "đối tác cần whitelist IP cố định"
- Hỗ trợ TCP, UDP và TLS, phù hợp cho game, IoT, giao thức tự định nghĩa

> **Đính chính file gốc (nay đã sửa):** con số "NLB ~100 ms, ALB ~400 ms" ở bản cũ là sai về đơn vị. Load balancer thêm độ trễ ở mức micro giây (NLB) đến vài mili giây (ALB), không phải hàng trăm mili giây. Trong đề thi chỉ cần nhớ thứ tự: **NLB nhanh hơn ALB**.

**GWLB (tầng 3) là "cục chặn trên đường ống".** GWLB không dùng để phục vụ người dùng mà để **ép lưu lượng đi qua một dàn thiết bị bảo mật** (tường lửa, IDS/IPS của Palo Alto, Fortinet...). Nó bọc nguyên gói tin IP gốc trong giao thức GENEVE (cổng 6081), gửi tới thiết bị kiểm tra, nhận lại và trả gói tin về đúng đường đi cũ. Hai đầu nguồn và đích không biết gì về chặng kiểm tra này, nên nó được gọi là "trong suốt". Dấu hiệu nhận diện trong đề: *"chèn tường lửa bên thứ ba vào luồng mạng"*, *"kiểm tra gói tin sâu"* thì chọn GWLB.

### 7.2. Những tính năng chung, đọc theo cơ chế

**Health check**: load balancer định kỳ "gõ cửa" từng target (ví dụ GET `/health`). Hỏng liên tiếp đủ ngưỡng thì loại target, khỏe lại đủ ngưỡng thì cho vào lại. Endpoint `/health` cần kiểm tra **thứ thật sự quan trọng**. Trả về 200 trong khi database đã chết thì không có ích gì. Ngược lại, kiểm tra quá sâu có thể khiến cả dàn bị loại cùng lúc chỉ vì một phụ thuộc chung chậm đi.

**Cross-zone load balancing**: mặc định mỗi node của load balancer (có một node ở mỗi AZ) chỉ chia tải cho target **trong AZ của nó**. Nếu AZ-a có 2 máy và AZ-b có 8 máy, DNS chia đều 50/50 giữa hai node, thì mỗi máy ở AZ-a gánh 25% tải còn mỗi máy ở AZ-b gánh 6,25%. Bật cross-zone thì mỗi máy gánh 10%. ALB bật sẵn và miễn phí. NLB và GWLB tắt sẵn, bật lên thì tính phí truyền chéo AZ.

**Deregistration delay (connection draining)**: khi một target bị gỡ ra (do scale-in hoặc deploy), load balancer ngừng gửi request mới nhưng **cho các request đang dở được chạy nốt** trong tối đa N giây (mặc định 300). Request ngắn thì nên giảm con số này để deploy nhanh hơn.

**Sticky session**: dùng cookie để gắn một client cố định với một target. Tính năng này **đi ngược tinh thần thiết kế đám mây**: target đó chết thì phiên mất, tải chia không đều, scale-in phải đợi. Lời giải đúng về lâu dài là **đưa trạng thái phiên ra ngoài** (ElastiCache, DynamoDB) để mọi target như nhau. Trong đề, sticky session là đáp án khi đề nói rõ "ứng dụng cũ lưu session trong bộ nhớ, không sửa được code".

**TLS termination và SNI**: giải mã TLS ở load balancer bằng chứng chỉ từ ACM (miễn phí, tự gia hạn), giúp target đỡ tốn CPU và việc quản lý chứng chỉ được tập trung một chỗ. SNI cho phép một listener 443 phục vụ nhiều tên miền, mỗi tên một chứng chỉ: client gửi kèm tên miền ngay trong lời chào TLS, và load balancer chọn đúng chứng chỉ để trả về.

---

## Phần VIII. Đặt tên: Route 53

### 8.1. DNS là tầng định tuyến đầu tiên

Trước khi gói tin đầu tiên được gửi đi, trình duyệt phải hỏi "`shop.example.com` là IP nào?". Câu trả lời của DNS quyết định người dùng sẽ đi tới đâu, nên **DNS chính là quyết định định tuyến đầu tiên, và nó nằm ngoài tầm kiểm soát của mọi thứ phía sau.**

Mỗi câu trả lời DNS kèm một **TTL**, tức là "hãy nhớ câu trả lời này trong N giây". Trình duyệt, hệ điều hành và DNS resolver của nhà mạng đều lưu lại. Hệ quả quan trọng: **khi bạn đổi bản ghi DNS, người dùng không thấy thay đổi ngay** mà phải đợi cache hết hạn. Đây là giới hạn cơ bản của mọi cơ chế failover bằng DNS, và cũng là lý do tồn tại của Global Accelerator (Phần IX).

### 8.2. CNAME và Alias

**CNAME** nói "tên này là bí danh của tên kia". Chuẩn DNS **cấm đặt CNAME ở đỉnh vùng** (*zone apex*, như `example.com` không có tiền tố). Lý do là đỉnh vùng bắt buộc phải có bản ghi SOA và NS, mà CNAME không được tồn tại chung với bất kỳ bản ghi nào khác cùng tên.

Rắc rối nảy sinh khi bạn muốn `example.com` trỏ tới ALB. ALB không có IP tĩnh nên không dùng bản ghi A được, mà CNAME lại bị cấm ở apex. **Alias** là cách AWS giải quyết: bên ngoài nó là bản ghi A hoặc AAAA bình thường, còn bên trong Route 53 tự tra IP hiện tại của ALB (hoặc CloudFront, S3 website, API Gateway...) và trả về. Alias dùng được ở apex, **không tính phí truy vấn** khi trỏ tới tài nguyên AWS, và theo dõi được tình trạng tài nguyên đích (khi bật *Evaluate Target Health*).

Quy tắc: **trỏ tới tài nguyên AWS thì luôn dùng Alias. Trỏ tới tên miền ngoài AWS ở subdomain thì dùng CNAME.**

### 8.3. Routing policy: cân tải bằng câu trả lời DNS

Bảy routing policy trong file gốc thực chất là bảy cách **chọn câu trả lời** khi có nhiều đích:

| Policy | Câu hỏi nó trả lời | Ví dụ |
|---|---|---|
| Simple | "Chỉ có một chỗ" | Website nhỏ |
| Weighted | "Chia theo tỷ lệ nào?" | 90% bản cũ, 10% bản mới (canary) |
| Latency | "Region nào nhanh nhất với người này?" | Người dùng Việt Nam đi Singapore, người dùng Mỹ đi Virginia |
| Failover | "Chỗ chính còn sống không?" | Primary ở Tokyo, DR ở Osaka |
| Geolocation | "Người này ở quốc gia nào?" | Người dùng EU phải vào hệ thống EU (GDPR) |
| Geoproximity | "Gần chỗ nào nhất, và có muốn kéo lệch không?" | Mở rộng vùng phục vụ của Region mới bằng *bias* |
| Multi-value | "Trả về vài IP còn sống" | Dàn máy nhỏ không có load balancer |

Hai cặp hay bị nhầm:

- **Latency và Geolocation**: Latency tối ưu **tốc độ** dựa trên đo đạc mạng thật, nên người ở biên giới có thể bị đưa sang nước láng giềng nếu ở đó nhanh hơn. Geolocation tuân theo **vị trí địa lý** của người dùng bất kể tốc độ, thường vì lý do pháp lý hoặc bản địa hóa. Với Geolocation nên luôn có một bản ghi *default*, nếu không người dùng ở vùng không khớp sẽ không nhận được câu trả lời nào.
- **Multi-value và load balancer**: Multi-value trả tối đa 8 IP còn sống, nhưng client tự chọn IP và tự cache. Nó không biết tải thực tế, không rút kết nối, không giải mã TLS. File gốc ghi đúng: nó **không thay thế ELB**.

### 8.4. Health check và private hosted zone

Health check của Route 53 chạy từ **các điểm kiểm tra phân tán khắp thế giới**, nên chỉ kiểm tra trực tiếp được endpoint công cộng. Muốn theo dõi tài nguyên trong private subnet thì tạo CloudWatch Alarm cho tài nguyên đó, rồi tạo health check dựa trên trạng thái của alarm. *Calculated health check* gộp nhiều health check bằng AND, OR hoặc "ít nhất N trên M".

**Private hosted zone** là vùng DNS chỉ phân giải được từ bên trong các VPC được gắn với nó, ví dụ `db.internal` → `10.0.3.20`. Khi kết hợp với **Route 53 Resolver endpoint** (inbound và outbound), mạng on-premise và VPC phân giải được tên của nhau. Đây là mảnh ghép hay bị quên trong các câu hỏi về mạng hybrid.

---

## Phần IX. Đến gần người dùng: CloudFront và Global Accelerator

Hai dịch vụ này hay bị nhầm vì cùng dùng mạng biên toàn cầu của AWS và cùng giúp "nhanh hơn". Nhưng chúng giải quyết hai vấn đề khác nhau về bản chất.

### 9.1. CloudFront: mang **dữ liệu** đến gần người dùng

CloudFront là CDN. Nó **lưu bản sao nội dung** tại hơn 750 điểm biên. Người dùng ở Hà Nội tải ảnh sản phẩm từ điểm biên gần đó, không phải vượt đường tới origin ở Tokyo. Nhanh hơn vì **quãng đường ngắn hơn và origin không phải làm lại việc cũ**.

Chuỗi xử lý: người dùng → **Edge Location** (có thì trả luôn) → **Regional Edge Cache** (bộ nhớ đệm lớn hơn, đặt ở cấp khu vực, để giảm số lần phải gọi về origin) → **Origin**.

Những khái niệm trong file gốc, đọc theo cơ chế:

- **Cache key và TTL**: CloudFront dùng cache key (mặc định là URL, có thể thêm query string, header, cookie) để quyết định hai request có "giống nhau" hay không. Đưa càng nhiều thành phần vào cache key thì tỷ lệ trúng cache càng thấp. Thiết kế cache key là đánh đổi giữa **độ chính xác và hiệu quả cache**.
- **Cache behavior** cho phép `/static/*` lấy từ S3 với TTL dài, còn `/api/*` lấy từ ALB với TTL 0 (không cache, chỉ dùng CloudFront như một đường đi nhanh có TLS ở biên). Một distribution phục vụ cả site.
- **Invalidation** xóa cache trước hạn. Cách bền vững hơn là **đặt phiên bản vào tên file** (`app.3f9a1c.js`): file mới có tên mới nên không bao giờ phải xóa cache.
- **OAC (Origin Access Control)** cho phép khóa bucket S3 để **chỉ CloudFront đọc được**, người dùng không đi vòng qua CDN được. OAC thay thế OAI. OAI là cơ chế cũ, không hỗ trợ SSE-KMS và các Region mới, nên đề mới sẽ nghiêng về OAC.
- **Custom origin** (ALB, EC2, server on-premise): bản cũ của file gốc ghi "must be publicly accessible". Điều này đúng trong phần lớn tài liệu ôn thi, nhưng từ cuối 2024 CloudFront đã có **VPC origins**, cho phép trỏ thẳng tới ALB, NLB hoặc EC2 nằm trong private subnet.
- **Signed URL và Signed Cookie**: cấp quyền tạm thời cho nội dung trả phí. Signed URL dùng cho một file. Signed Cookie dùng cho nhiều file, ví dụ cả một bộ video HLS gồm hàng trăm đoạn.
- **CloudFront Functions và Lambda@Edge**: Functions chạy ở **mọi Edge Location**, cực nhẹ (dưới 1 ms, chỉ JavaScript, không gọi mạng tùy ý được), dùng để sửa header, đổi URL, chuyển hướng. Lambda@Edge chạy ở **Regional Edge Cache**, nặng hơn, có thể gọi mạng và đọc body, dùng cho logic phức tạp như xác thực hay sinh nội dung.

CloudFront còn là **lá chắn**: AWS Shield Standard được bật sẵn, gắn được AWS WAF, và origin chỉ nhận lưu lượng từ CloudFront nên kẻ tấn công không biết địa chỉ thật của origin.

### 9.2. Global Accelerator: mang **người dùng** lên đường cao tốc

Global Accelerator **không cache gì cả**. Nó cấp cho bạn **hai địa chỉ IP anycast tĩnh**. "Anycast" nghĩa là cùng một IP được quảng bá từ hàng trăm điểm biên trên thế giới, và mạng Internet tự đưa gói tin của người dùng tới điểm biên **gần nhất**. Từ điểm biên đó, gói tin chạy trên **mạng xương sống riêng của AWS** tới ứng dụng (ALB, NLB, EC2, Elastic IP) ở Region phù hợp, thay vì chạy hàng chục chặng qua Internet công cộng với độ trễ thất thường.

Có thể so sánh như thế này: Internet công cộng là đường quốc lộ nhiều ngã tư, còn Global Accelerator đưa bạn vào đường cao tốc ngay từ lối vào gần nhà. Nội dung vẫn phải lấy từ origin; nó chỉ được chở nhanh hơn và ổn định hơn.

Những giá trị mà CloudFront không có, hoặc không có sẵn:

- **IP tĩnh toàn cầu**: đối tác whitelist hai IP này một lần là xong, dù phía sau bạn đổi Region hay thay load balancer (CloudFront nay cũng có *Anycast static IP*, nhưng phải đăng ký riêng)
- **Failover không phụ thuộc DNS**: IP không đổi, chỉ có đích phía sau thay đổi khi health check báo lỗi. Thời gian chuyển đổi tính bằng giây, không phải chờ TTL hết hạn trong cache của client
- **Mọi giao thức TCP và UDP**: game, VoIP, IoT, giao thức tự định nghĩa

### 9.3. Cách chọn

Hỏi một câu: **nội dung có dùng lại được cho nhiều người không?**

- Có (ảnh, video, JS, trang tĩnh, kể cả response API cache được): chọn **CloudFront**.
- Không (mỗi gói tin là duy nhất: trạng thái game, cuộc gọi, giao dịch), hoặc cần **IP tĩnh**, hoặc cần **failover nhanh hơn DNS**: chọn **Global Accelerator**.

Hai dịch vụ cũng không loại trừ nhau. Một nền tảng lớn có thể dùng CloudFront cho phần web và Global Accelerator cho phần realtime.

---

## Phần X. Cửa trước của API: API Gateway

API Gateway không phải dịch vụ mạng thuần túy, nó thuộc tầng ứng dụng. Nhưng nó thường đứng ở **cửa trước** của kiến trúc nên được xếp vào chương này. Trong khi ALB chỉ hỏi "gửi request này tới đâu?", API Gateway hỏi thêm: *người gọi là ai? có quyền không? gọi có quá nhiều không? request có đúng định dạng không? có cần đổi định dạng trước khi gửi đi không?*

- **REST API và HTTP API**: HTTP API rẻ hơn (khoảng 70%) và nhanh hơn, hỗ trợ JWT/OIDC sẵn. REST API đầy đủ hơn: API key, usage plan cho từng khách hàng, kiểm tra định dạng request, cache, gọi thẳng dịch vụ AWS, tích hợp WAF. Đề hỏi "rẻ, đơn giản" thì chọn HTTP API. Đề có "usage plan, API key cho đối tác, cache" thì chọn REST API.
- **WebSocket API**: giữ kết nối hai chiều lâu dài. Server đẩy được tin nhắn xuống client (chat, bảng điều khiển realtime).
- **Throttling** dùng thuật toán *token bucket*: mặc định **10.000 request mỗi giây** ở mức tài khoản mỗi Region, với **burst 5.000**. "Burst" là số token tối đa trong thùng, cho phép hấp thụ đột biến ngắn hạn. Vượt ngưỡng thì client nhận lỗi `429 Too Many Requests`.
- **Endpoint type**: *Edge-optimized* (đi qua CloudFront, cho client phân tán toàn cầu), *Regional* (client cùng Region), *Private* (chỉ gọi được từ VPC qua Interface Endpoint).
- **VPC Link**: cho API Gateway gọi vào tài nguyên trong private subnet (qua NLB hoặc ALB) mà không phải mở chúng ra Internet.

---

## Phần XI. Ghép lại: một request đi qua toàn bộ kiến trúc

Đến đây ta có đủ mảnh để ghép thành một bức tranh. Hãy theo một người dùng mở trang `shop.example.com`:

```
  Người dùng (Hà Nội)
      │ ① "shop.example.com là gì?"
      ▼
  Route 53 ── Alias ──► CloudFront distribution            [Đặt tên]
      │ ② HTTPS tới Edge Location gần nhất
      ▼
  CloudFront + WAF + Shield                                [Đến gần, che chắn]
      │ /static/*  ──► S3 (khóa bằng OAC)
      │ /api/*     ──► origin là ALB
      ▼
┌─ VPC 10.0.0.0/16 ─────────────────────────────────────────────────┐
│  Public subnet AZ-a           │  Public subnet AZ-c                │
│  [ALB node]  [NAT GW-a]       │  [ALB node]  [NAT GW-c]            │  ③ ALB: sg-alb mở 443
│        route: 0/0 → IGW       │        route: 0/0 → IGW            │
│ ──────────────────────────────┼─────────────────────────────────── │
│  Private subnet AZ-a          │  Private subnet AZ-c               │
│  [App EC2 / ECS]              │  [App EC2 / ECS]                   │  ④ sg-app: 8080 chỉ từ sg-alb
│     route: 0/0 → NAT GW-a     │     route: 0/0 → NAT GW-c          │
│     S3 prefix list → vpce-gw  │     S3 prefix list → vpce-gw       │  ⑤ S3 qua Gateway Endpoint
│ ──────────────────────────────┼─────────────────────────────────── │
│  DB subnet AZ-a               │  DB subnet AZ-c                    │
│  [RDS primary]  ◄── đồng bộ ─►│  [RDS standby]                     │  ⑥ sg-db: 3306 chỉ từ sg-app
└──────────────────────┬────────────────────────────────────────────┘
                       │ ⑦ Transit Gateway attachment
                       ▼
                Transit Gateway ── Direct Connect (chính) ──┐
                                └─ Site-to-Site VPN (dự phòng) ─┴─► Trung tâm dữ liệu
```

Đọc lại theo khung bốn câu hỏi ở Lời mở:

- **Ở đâu?** Route 53 và Alias trỏ tên tới CloudFront. VPC có kế hoạch CIDR không chồng lấn với on-premise. Mỗi tầng ứng dụng có subnet riêng ở hai AZ.
- **Đi đường nào?** Route table quyết định subnet nào public, subnet nào private. NAT cho phép đi ra một chiều, mỗi AZ một cái. Gateway Endpoint đưa lưu lượng S3 đi tắt khỏi NAT. TGW kèm DX và VPN là đường về trung tâm dữ liệu.
- **Có được phép không?** Ba Security Group tạo chuỗi tin cậy theo từng tầng. NACL được dùng nếu cần chặn dải IP cụ thể. OAC khóa S3. WAF lọc lưu lượng ở tầng ứng dụng.
- **Nhanh và bền thế nào?** CloudFront cache ở biên. ALB rải tải và health check trên hai AZ. RDS Multi-AZ. Hai đường về on-premise.

Mỗi dịch vụ trong file gốc đều có đúng một chỗ trong bức tranh này. Nhớ được bức tranh thì nhớ được dịch vụ.

---

## Phần XII. Từ hiểu sang làm bài thi

### 12.1. Đọc đề theo ràng buộc, không theo từ khóa

Các "exam tip" trong file gốc là ánh xạ **từ khóa → dịch vụ**. Chúng có ích, nhưng dễ làm sai khi đề cố tình gài hai từ khóa ngược nhau. Cách chắc chắn hơn là tìm **ràng buộc quyết định** rồi suy luận:

| Ràng buộc trong đề | Suy luận | Đáp án |
|---|---|---|
| "IP cố định để đối tác whitelist" | Cần IP tĩnh. ALB không có, NLB có, GA có và là IP toàn cầu | NLB (một Region) hoặc Global Accelerator (toàn cầu) |
| "Chặn một dải IP đang tấn công" | Cần luật deny. Chỉ NACL (và WAF ở tầng 7) có | NACL, hoặc WAF nếu đã có ALB hay CloudFront |
| "Private subnet tải nhiều dữ liệu từ S3, chi phí NAT cao" | Đi tắt khỏi NAT, chỉ trong VPC | Gateway Endpoint cho S3 |
| "On-premise truy cập S3 bằng đường riêng qua DX" | Gateway Endpoint không dùng được từ ngoài VPC | Interface Endpoint cho S3 |
| "Cung cấp dịch vụ cho hàng trăm khách, CIDR có thể trùng" | Một chiều, không quan tâm CIDR | PrivateLink (NLB + Endpoint Service) |
| "50 VPC, cần nói chuyện chéo, quản lý tập trung" | Cần bắc cầu | Transit Gateway |
| "2 VPC, chi phí thấp nhất" | Không phí giờ | VPC Peering |
| "Cần kết nối on-premise ngay trong tuần" | DX mất nhiều tuần | Site-to-Site VPN |
| "Băng thông ổn định, khối lượng lớn, lâu dài" | Đường riêng | Direct Connect (kèm VPN dự phòng nếu cần HA rẻ) |
| "DX phải được mã hóa" | DX không mã hóa sẵn | VPN trên nền DX (hoặc MACsec) |
| "Game UDP toàn cầu, failover nhanh" | Không cache được, không chờ DNS | Global Accelerator |
| "Chèn tường lửa bên thứ ba vào luồng" | Kiểm tra trong suốt ở tầng 3 | Gateway Load Balancer |
| "Trỏ `example.com` (apex) tới ALB" | CNAME bị cấm ở apex | Route 53 Alias |
| "Người dùng EU phải được phục vụ ở EU" | Pháp lý, không phải tốc độ | Geolocation routing |

### 12.2. Những chỗ đã đính chính trong file gốc

Các điểm dưới đây đã được sửa thẳng vào [04-networking-services.md](04-networking-services.md). Bảng được giữ lại làm ghi chú, vì nhiều tài liệu ôn thi khác vẫn còn viết theo cách cũ.

| Bản cũ của file gốc | Chính xác hơn |
|---|---|
| NLB ~100 ms, ALB ~400 ms | Độ trễ thêm vào ở mức micro giây (NLB) đến vài mili giây (ALB). Chỉ cần nhớ NLB nhanh hơn |
| Default NACL: allow all | Đúng cho NACL **mặc định**. NACL **tự tạo** chặn tất cả |
| Security Group default: deny all inbound | Đúng cho SG **tự tạo**. *Default SG* của VPC cho phép inbound từ chính các thành viên cùng nhóm |
| Site-to-Site VPN: phía AWS là VGW | VGW **hoặc Transit Gateway**. TGW cho phép ECMP để vượt giới hạn 1,25 Gbps |
| DX: chỉ mã hóa bằng VPN over DX | Còn có **MACsec** trên một số kết nối dedicated (10/100/400 Gbps) |
| CloudFront custom origin phải public | Từ cuối 2024 đã có **VPC origins** cho ALB, NLB, EC2 trong private subnet |
| Gateway Endpoint: S3, DynamoDB | Đúng, nhưng S3 **cũng có Interface Endpoint** (DynamoDB nay cũng vậy), cần khi truy cập từ on-premise |
| "HA NAT = NAT Gateway in multiple AZs" | Đúng, và vế quan trọng là route table của mỗi AZ phải trỏ tới NAT **cùng AZ** |

---

## Lời kết: mạng là ngôn ngữ của ranh giới

Nhìn lại toàn bộ chương, mọi dịch vụ mạng trên AWS chỉ làm một việc: **vẽ ranh giới, rồi mở cửa có kiểm soát trên ranh giới đó.**

- VPC vẽ ranh giới quanh hệ thống của bạn. Subnet vẽ ranh giới giữa các tầng và các AZ.
- IGW, NAT và Endpoint là những cánh cửa ra ngoài, mỗi cửa có một quy tắc riêng: hai chiều, một chiều, hoặc chỉ tới một dịch vụ.
- Peering, Transit Gateway, VPN và Direct Connect là cửa giữa các ranh giới lớn hơn: giữa các VPC, giữa đám mây và văn phòng.
- Security Group và NACL là người gác ở từng cửa.
- Load Balancer, Route 53, CloudFront và Global Accelerator quyết định người đứng ngoài cửa sẽ được dẫn tới đâu, nhanh đến mức nào, và nếu một căn phòng sập thì đi sang phòng nào.

Một kiến trúc mạng tốt không phải là kiến trúc dùng nhiều dịch vụ nhất. Nó là kiến trúc mà **mỗi cánh cửa đều có lý do để tồn tại, và mỗi gói tin đều trả lời được ba câu hỏi: nó ở đâu, nó đi đường nào, và ai cho phép nó đi.** Khi đọc lại [04-networking-services.md](04-networking-services.md) với ba câu hỏi này trong đầu, bạn sẽ thấy các gạch đầu dòng trong đó không còn rời rạc nữa: mỗi dòng là một cánh cửa, và bạn biết nó nằm ở đâu trong ngôi nhà.
