# Triết học của kiến trúc đám mây

### Một tiểu luận để hiểu (chứ không chỉ để nhớ) nội dung kỳ thi AWS SAA-C03

---

## Lời mở: Kỳ thi này thực ra hỏi gì?

Người mới ôn SAA-C03 thường thấy mình đứng trước khoảng hai trăm dịch vụ, mỗi dịch vụ một cái tên, một bảng giá, vài con số giới hạn. Họ học thuộc: S3 có bao nhiêu lớp lưu trữ, Lambda chạy tối đa bao lâu, ALB khác NLB chỗ nào. Học như thế thì kiến thức rời rạc, vì nó đúng là rời rạc: một danh mục hàng hóa không có chủ đề.

Nhưng kỳ thi không hỏi danh mục. Gần như câu nào cũng có cùng một dạng:

> *Có một tình huống. Có một ràng buộc quan trọng nhất. Trong bốn cách làm "đều chạy được", cách nào **phù hợp nhất** với ràng buộc đó?*

Như vậy bản chất kỳ thi là một bài kiểm tra về **sự đánh đổi**. Kiến trúc sư không phải người biết nhiều dịch vụ nhất. Kiến trúc sư là người hiểu rằng **không có giải pháp tốt nhất, chỉ có giải pháp tốt nhất *đối với một mục đích***. Giải pháp rẻ nhất thường không nhanh nhất. Giải pháp an toàn nhất thường không đơn giản nhất. Giải pháp bền bỉ nhất thường không rẻ nhất.

Bài tiểu luận này đi qua toàn bộ nội dung trong thư mục theo tinh thần đó. Mỗi dịch vụ sẽ được nhìn như **câu trả lời cho một câu hỏi triết học cụ thể**: tồn tại là gì, ký ức là gì, ranh giới là gì, niềm tin là gì, thời gian là gì, sụp đổ là gì, và cái giá của mọi thứ là gì. Khi đã thấy câu hỏi đằng sau dịch vụ, bạn sẽ không phải nhớ dịch vụ nữa mà sẽ tự *suy ra* được nó.

---

## Phần I. Từ sở hữu sang thuê: bước ngoặt bản thể của đám mây

Trước đám mây, một công ty muốn chạy phần mềm phải **sở hữu** máy chủ: mua, lắp, đi dây, làm mát, rồi dự đoán ba năm tới cần bao nhiêu máy. Đoán thiếu thì hệ thống sập vào ngày cao điểm. Đoán thừa thì tiền nằm chết trong những cỗ máy chạy 10% công suất.

Đám mây đảo ngược quan hệ này. Bạn không sở hữu máy nữa mà **thuê năng lực**, theo giây, theo lần gọi, theo gigabyte. Hầu hết nguyên tắc thiết kế mà kỳ thi kiểm tra đều bắt nguồn từ sự đảo ngược ấy:

- **"Ngừng đoán dung lượng"** (*stop guessing capacity*): đã có thể thuê thêm trong vài phút thì không cần đoán trước ba năm. Từ đây sinh ra Auto Scaling.
- **"Coi hạ tầng là thứ dùng một lần"**: máy chủ không còn là tài sản quý cần chăm sóc, nó chỉ là một bản sao có thể hủy và tạo lại. Từ đây sinh ra AMI, Launch Template, Infrastructure as Code.
- **"Trả tiền cho cái mình dùng"**: chi phí trở thành một biến số thiết kế chứ không còn là hằng số mua sắm. Từ đây sinh ra cả một trụ cột Cost Optimization.

Có một ẩn dụ quen thuộc trong ngành: **thú cưng và gia súc** (*pets vs cattle*). Máy chủ truyền thống là thú cưng. Nó có tên riêng, khi ốm thì được chữa. Máy chủ trên đám mây là gia súc: được đánh số, ốm thì thay con khác. Ẩn dụ nghe tàn nhẫn, nhưng đó là gốc rễ của độ tin cậy trên đám mây: **hệ thống bền vững không phải vì từng thành phần không bao giờ hỏng, mà vì không thành phần nào là không thể thay thế.**

### Không gian của đám mây: Region, Availability Zone, Edge

Đám mây tuy được gọi là "mây" nhưng có địa lý rất cụ thể, và địa lý này là nền móng cho mọi quyết định về độ tin cậy:

- **Region** là một vùng địa lý (Tokyo, Singapore, Virginia...). Các Region độc lập với nhau. Dữ liệu không tự rời Region nếu bạn không cho phép, và đó là lý do các câu hỏi về *chủ quyền dữ liệu* hay *tuân thủ pháp lý* luôn liên quan đến việc chọn Region.
- **Availability Zone (AZ)** là một hoặc nhiều trung tâm dữ liệu trong cùng Region, cách nhau đủ xa để không cùng chịu một trận lũ hay một sự cố mất điện, nhưng đủ gần để nối với nhau bằng mạng độ trễ rất thấp.
- **Edge Location** là các điểm hiện diện rải khắp thế giới, gần người dùng cuối, phục vụ CloudFront, Route 53, Global Accelerator.

Ba tầng này ứng với ba **phạm vi của thảm họa**. Một máy hỏng thì máy khác gánh. Một AZ sập thì AZ khác trong cùng Region gánh. Một Region sập (hiếm, nhưng có) thì Region khác gánh. Khi đề hỏi "highly available", câu trả lời gần như luôn có chữ **Multi-AZ**. Khi đề hỏi "disaster recovery" với yêu cầu chống chịu mất cả vùng, câu trả lời có chữ **cross-Region**. Bạn đang chọn **bán kính của thảm họa mà mình muốn sống sót qua.**

### Ranh giới của trách nhiệm: Shared Responsibility Model

Thuê thì phải hỏi: hỏng thì ai chịu? AWS trả lời bằng **mô hình trách nhiệm chia sẻ**:

- AWS chịu trách nhiệm **về** đám mây (*security OF the cloud*): tòa nhà, phần cứng, mạng vật lý, lớp ảo hóa.
- Khách hàng chịu trách nhiệm **trong** đám mây (*security IN the cloud*): dữ liệu, quyền truy cập, cấu hình, mã hóa, hệ điều hành nếu bạn tự quản.

Điểm tinh tế, và là chỗ kỳ thi hay khai thác, là **ranh giới này dịch chuyển theo mức độ "được quản lý" của dịch vụ**. Với EC2, bạn vá hệ điều hành. Với RDS, AWS vá hệ điều hành và engine, còn bạn lo dữ liệu và quyền. Với Lambda hay DynamoDB, bạn gần như chỉ còn lo mã nguồn, dữ liệu và quyền.

Từ đây có một quy luật đọc đề rất mạnh: **càng giao nhiều cho AWS, gánh nặng vận hành của bạn càng nhẹ.** Vì vậy cụm từ *"least operational overhead"* trong đề gần như luôn chỉ về dịch vụ managed hoặc serverless: Fargate thay vì EC2 tự dựng cụm, RDS thay vì cài MySQL trên EC2, Lambda thay vì một máy chủ cron.

---

## Phần II. Sáu trụ cột: một lý thuyết về sự đánh đổi

**AWS Well-Architected Framework** (file A) thường được dạy như một danh sách cần học thuộc. Thực ra nó là thứ gần với một **hệ thống đạo đức** của kiến trúc: sáu giá trị mà một hệ thống tốt phải cân bằng.

| Trụ cột | Câu hỏi nền tảng | Tỉ trọng đề thi (domain tương ứng) |
|---|---|---|
| **Security** | Ai được làm gì, và làm sao biết họ đã làm gì? | ~30% |
| **Reliability** | Khi hỏng, hệ thống có tự đứng dậy được không? | ~26% |
| **Performance Efficiency** | Có dùng đúng công cụ cho đúng việc không? | ~24% |
| **Cost Optimization** | Có đang trả tiền cho thứ không dùng không? | ~20% |
| **Operational Excellence** | Có vận hành được bằng quy trình và mã, thay vì bằng trí nhớ con người? | (rải rác) |
| **Sustainability** | Có lãng phí tài nguyên của thế giới không? | (ít) |

Điều quan trọng nhất ở đây: **các trụ cột kéo nhau theo những hướng ngược nhau.** Multi-Region làm tăng Reliability nhưng tốn Cost. Mã hóa mọi thứ bằng khóa do khách hàng quản lý làm tăng Security nhưng nặng Operational. Spot Instance rẻ đến 90% nhưng có thể bị thu hồi bất cứ lúc nào.

Vì thế đề thi luôn có một **tính từ quyết định**: *most cost-effective, least operational overhead, highest availability, lowest latency, most secure*. Tính từ đó cho biết trụ cột nào đang được ưu tiên trong câu hỏi. Bốn đáp án thường đều "chạy được"; chỉ một đáp án tôn trọng đúng thứ bậc giá trị mà đề đặt ra. **Đọc đề là đọc ra thứ bậc giá trị.**

---

## Phần III. Niềm tin và danh tính: triết học của bảo mật

### IAM: câu hỏi "ai?"

Mọi hệ thống bảo mật bắt đầu bằng một câu hỏi rất cổ: **"Ngươi là ai, và ngươi được phép làm gì?"** IAM (Identity and Access Management) là câu trả lời của AWS, gồm vài khái niệm:

- **User**: một danh tính lâu dài, thường là một con người, có mật khẩu hoặc access key.
- **Group**: tập hợp user để gán quyền chung. Group không phải danh tính, không ai "đăng nhập bằng group".
- **Role**: một danh tính **tạm thời**, được "khoác lên" bởi một thực thể khác (EC2, Lambda, user ở tài khoản khác, người dùng đăng nhập qua SSO). Khoác lên thì nhận được credential ngắn hạn do STS cấp.
- **Policy**: văn bản JSON mô tả quyền: *Effect* (Allow/Deny), *Action*, *Resource*, *Condition*.

Ý quan trọng nhất ở đây là **danh tính tạm thời luôn an toàn hơn danh tính vĩnh viễn.** Một access key dán trong mã nguồn là một bí mật bất tử: lộ một lần là lộ mãi. Một Role chỉ trao credential sống vài giờ rồi tự hết hạn. Vì thế câu trả lời gần như chuẩn cho "ứng dụng trên EC2/Lambda cần truy cập S3" là **gán IAM Role**, không bao giờ là nhúng access key. Truy cập chéo tài khoản cũng vậy: **assume role**, không chia sẻ key.

### Logic của quyền: mặc định là từ chối

IAM đánh giá quyền theo một logic nên hiểu đến mức thuộc lòng:

1. **Mặc định mọi thứ bị từ chối** (implicit deny).
2. Một **Allow** tường minh mở ra quyền.
3. Một **Deny** tường minh **luôn thắng**, bất kể có bao nhiêu Allow.

Đây là nguyên tắc **đặc quyền tối thiểu** (*least privilege*) được viết thành thuật toán: không ai được gì trừ khi được trao rõ ràng, và một lệnh cấm rõ ràng thì không gì vượt qua được.

Trên logic ấy là nhiều **tầng giới hạn chồng lên nhau**:

- **SCP (Service Control Policy)** của AWS Organizations là **trần** của cả một tài khoản. SCP không cấp quyền, nó chỉ đặt giới hạn tối đa. Kể cả root của tài khoản con cũng không vượt được SCP. Khi đề hỏi "ngăn *mọi* tài khoản trong tổ chức làm X" (ví dụ dùng Region ngoài danh sách cho phép), đáp án là SCP.
- **Permissions Boundary** là trần cho một user hoặc role cụ thể, dùng khi bạn muốn cho người khác tự tạo role nhưng không cho họ tự phong quyền vượt mình.
- **Resource-based policy** (bucket policy của S3, key policy của KMS, queue policy của SQS) là cách tài nguyên tự nói "ai được chạm vào tôi". Đây là cánh cửa chính cho truy cập chéo tài khoản.

Với hai tầng trần, quyền thực tế bằng **giao** của trần và phần quyền được cấp. Resource-based policy thì khác, nó là một nguồn cấp quyền: trong cùng tài khoản chỉ cần nó hoặc policy của danh tính cho phép, còn chéo tài khoản thì cả hai bên đều phải cho phép. Một hành động chỉ được phép khi có nơi cấp quyền và không tầng nào nói "không".

### Danh tính cho số đông: Federation, IAM Identity Center, Cognito

Khi số người dùng vượt quá mức tạo user IAM cho từng người, ta **mượn danh tính từ nơi khác**:

- **IAM Identity Center** (trước đây là AWS SSO): nhân viên đăng nhập một lần bằng Active Directory hoặc IdP của công ty, rồi vào nhiều tài khoản AWS. Đây là câu trả lời cho "workforce identity, nhiều tài khoản".
- **Amazon Cognito**: danh tính cho **người dùng cuối của ứng dụng** (khách hàng đăng ký trên app di động). *User Pool* lo đăng ký, đăng nhập. *Identity Pool* đổi danh tính đó lấy credential AWS tạm thời để app gọi thẳng S3 hay DynamoDB.

Nhận diện nhanh: *nhân viên công ty → Identity Center; khách hàng của app → Cognito.*

### Bí mật và chìa khóa: KMS, Secrets Manager, Parameter Store

Bảo mật dữ liệu quy về hai trạng thái: **dữ liệu nằm yên** (*at rest*) và **dữ liệu di chuyển** (*in transit*).

- **In transit**: TLS. Chứng chỉ do **ACM** cấp miễn phí, gắn vào ALB hoặc CloudFront.
- **At rest**: mã hóa bằng khóa trong **KMS**.

Triết lý của KMS là **tách người giữ dữ liệu khỏi người giữ chìa khóa**. Dữ liệu ở S3, chìa khóa ở KMS, và quyền dùng chìa khóa được kiểm soát bằng key policy riêng. Kẻ lấy được file mà không có quyền với khóa thì chỉ cầm một đống byte vô nghĩa. Vài lựa chọn kỳ thi hay hỏi:

- **SSE-S3**: AWS lo hết, đơn giản nhất.
- **SSE-KMS**: dùng khóa KMS, có **audit trong CloudTrail** về việc ai đã dùng khóa, và có thể tự quản key policy. Khi đề nói "cần audit việc sử dụng khóa" hoặc "kiểm soát ai được giải mã", chọn SSE-KMS.
- **SSE-C / client-side**: khách hàng tự giữ khóa. Với SSE-C, AWS chỉ dùng khóa trong lúc xử lý request rồi bỏ đi; với client-side, AWS không bao giờ thấy.
- **CloudHSM**: phần cứng chuyên dụng một khách hàng thuê riêng, khi quy định yêu cầu HSM riêng không dùng chung (single-tenant, FIPS 140 Level 3) hoặc toàn quyền kiểm soát khóa.

Với bí mật (mật khẩu database, API key):

- **Secrets Manager**: có **xoay vòng tự động** (*automatic rotation*), tích hợp sẵn với RDS. Thấy chữ "rotate" là chọn nó.
- **SSM Parameter Store**: lưu cấu hình và bí mật đơn giản, rẻ hoặc miễn phí, nhưng không tự xoay vòng như Secrets Manager.

### Quan sát và ngăn chặn: hai loại dịch vụ bảo mật

Các dịch vụ bảo mật dễ nhầm vì tên na ná nhau. Chúng rõ ra ngay khi chia theo **động từ**:

| Động từ | Dịch vụ | Ý nghĩa |
|---|---|---|
| **Ghi lại** ai đã gọi API nào | **CloudTrail** | Nhật ký hành động: *who did what, when* |
| **Ghi lại** cấu hình đã thay đổi thế nào, có tuân thủ quy tắc không | **AWS Config** | Lịch sử trạng thái tài nguyên |
| **Phát hiện** hành vi bất thường | **GuardDuty** | Học máy trên CloudTrail, VPC Flow Logs, DNS logs |
| **Phát hiện** dữ liệu nhạy cảm (PII) trong S3 | **Macie** | |
| **Quét** lỗ hổng phần mềm trên EC2, container image, Lambda | **Inspector** | |
| **Chặn** tấn công tầng ứng dụng (SQLi, XSS, rate limit) | **WAF** | Gắn vào ALB, CloudFront, API Gateway |
| **Chặn** DDoS | **Shield** (Standard miễn phí; Advanced có đội hỗ trợ và bảo vệ chi phí) | |
| **Tổng hợp** các phát hiện về một chỗ | **Security Hub** | |

Có một sự phân biệt quan trọng ẩn ở đây: **biết** (CloudTrail, Config) khác với **hiểu** (GuardDuty, Macie, Inspector), và hiểu khác với **hành động** (WAF, Shield). Hệ thống an toàn cần cả ba. Đề thi thường kiểm tra xem bạn có lẫn "ghi nhật ký" với "phát hiện mối đe dọa" hay không.

---

## Phần IV. Lãnh thổ và biên giới: triết học của mạng

### VPC: một lãnh thổ riêng trong đám mây chung

Đám mây là hạ tầng dùng chung, nhưng mỗi khách hàng cần một **lãnh thổ riêng** với biên giới do mình vẽ. Đó là **VPC**: một mạng ảo riêng, có dải địa chỉ IP riêng (CIDR), chia thành các **subnet**, mỗi subnet nằm trọn trong **một AZ**.

Một điều nhiều người hiểu sai: **subnet "public" hay "private" không phải thuộc tính bạn bật lên.** Nó là *hệ quả* của bảng định tuyến (route table):

- Subnet có route `0.0.0.0/0 → Internet Gateway` là **public subnet**.
- Subnet không có route đó là **private subnet**.

Nói cách khác, "công khai" không phải bản chất của một vùng đất mà là việc vùng đất ấy **có đường dẫn ra biển hay không**. Hiểu như vậy thì các mẫu kiến trúc tự nhiên trở nên dễ hiểu:

- Load balancer đặt ở public subnet, vì nó phải đón khách từ Internet.
- Máy chủ ứng dụng và database đặt ở private subnet, không ai từ ngoài gõ cửa trực tiếp được.
- Máy ở private subnet cần đi ra Internet (tải bản vá chẳng hạn) thì đi qua **NAT Gateway** đặt ở public subnet: **đi ra được, nhưng không ai đi vào được**. NAT Gateway nằm trong một AZ, nên muốn chịu lỗi thì mỗi AZ cần một NAT Gateway.

### Hai loại tường: Security Group và NACL

VPC có hai lớp kiểm soát lưu lượng, và sự khác biệt của chúng là một bài học về **trí nhớ**:

| | Security Group | Network ACL |
|---|---|---|
| Gắn vào | Network interface (từng máy) | Subnet |
| Trạng thái | **Stateful**: đã cho đi thì tự cho về | **Stateless**: chiều đi và chiều về phải khai báo riêng |
| Quy tắc | **Chỉ Allow** | Allow **và Deny** |
| Đánh giá | Tất cả quy tắc | Theo thứ tự số, khớp quy tắc đầu tiên là dừng |

Security Group **có trí nhớ**: nó nhớ ai đã đi ra để cho người đó quay về. NACL **không có trí nhớ**: mỗi gói tin là một người lạ. Hệ quả thực tế: với NACL bạn phải mở cả dải **ephemeral port** (1024–65535) cho lưu lượng trả về, điều mà đề thi rất hay đánh đố.

Và vì Security Group chỉ có Allow, **muốn chặn một địa chỉ IP cụ thể thì phải dùng NACL** (hoặc WAF ở tầng ứng dụng). Đây là một câu hỏi kinh điển.

Security Group còn một khả năng đẹp: quy tắc có thể tham chiếu **Security Group khác** thay vì địa chỉ IP. "Cho phép lưu lượng từ SG của tầng web vào SG của tầng app" là cách diễn đạt quan hệ tin cậy giữa các *vai trò*, không phụ thuộc IP cụ thể vốn thay đổi liên tục khi Auto Scaling thêm bớt máy.

### Kết nối các lãnh thổ: Peering, Transit Gateway, Endpoint

Khi có nhiều VPC, câu hỏi thành ra là **ngoại giao giữa các lãnh thổ**:

- **VPC Peering**: nối thẳng hai VPC. Đặc điểm cần nhớ là nó **không bắc cầu** (*non-transitive*): A nối B, B nối C, không có nghĩa A nói chuyện được với C. Với N VPC, muốn đầy đủ thì cần khoảng N² kết nối, và nhanh chóng trở nên không quản nổi.
- **Transit Gateway**: một **trung tâm** (hub) mà mọi VPC và kết nối on-premises cùng nối vào. Đây là lời giải cho "hàng chục, hàng trăm VPC", "kiến trúc hub-and-spoke", "đơn giản hóa định tuyến".
- **VPC Endpoint**: đi tới dịch vụ AWS mà **không ra Internet**.
  - **Gateway Endpoint**: chỉ cho **S3 và DynamoDB**, **miễn phí**, hoạt động bằng cách thêm route vào route table.
  - **Interface Endpoint** (PrivateLink): cho hầu hết dịch vụ khác, là một network interface có IP riêng trong subnet, tính phí theo giờ và theo dữ liệu.

  Khi đề nói "EC2 trong private subnet cần đọc S3 mà không đi qua Internet, chi phí thấp nhất", đáp án là **Gateway Endpoint**, không phải NAT Gateway (vốn tốn phí xử lý dữ liệu).
- **PrivateLink** còn dùng để **cung cấp một dịch vụ của bạn cho VPC khác** mà không phải peering toàn mạng: chỉ lộ đúng một dịch vụ, không lộ cả lãnh thổ.

### Nối với thế giới cũ: VPN và Direct Connect

Doanh nghiệp hiếm khi chuyển hết lên mây trong một đêm. Họ cần **cây cầu** giữa trung tâm dữ liệu cũ và AWS:

- **Site-to-Site VPN**: đường hầm mã hóa qua Internet công cộng. **Dựng nhanh (vài phút đến vài giờ), rẻ**, nhưng băng thông và độ trễ phụ thuộc Internet.
- **Direct Connect**: đường truyền vật lý riêng. **Ổn định, băng thông lớn, độ trễ đều**, nhưng **mất hàng tuần đến hàng tháng để thiết lập**, và **mặc định không mã hóa** (muốn mã hóa thì chạy VPN trên Direct Connect hoặc dùng MACsec).

Kết hợp kinh điển: **Direct Connect làm đường chính, VPN làm đường dự phòng.** Khi đề nói "cần kết nối ngay trong tuần này" thì Direct Connect bị loại, vì thời gian là một ràng buộc vật lý không thể mua được.

### Định hướng người dùng: Route 53, CloudFront, Global Accelerator

**Route 53** là DNS, nghĩa là dịch vụ trả lời câu hỏi "tên này ở đâu?". Điều thú vị là câu trả lời có thể **tùy người hỏi và tùy hoàn cảnh**, qua các *routing policy*:

- **Simple**: một câu trả lời.
- **Weighted**: chia tỉ lệ, dùng cho canary hay A/B testing.
- **Latency-based**: gửi người dùng đến Region có độ trễ thấp nhất với họ.
- **Failover**: active-passive, chính sập thì chuyển sang phụ (dựa trên health check).
- **Geolocation**: theo vị trí của người dùng, phục vụ yêu cầu pháp lý hay nội dung bản địa hóa.
- **Geoproximity**: theo khoảng cách, có thể "nắn" vùng ảnh hưởng bằng bias.
- **Multivalue answer**: trả nhiều IP khỏe mạnh.

Lưu ý phân biệt: *latency-based* tối ưu **tốc độ**, *geolocation* tuân theo **địa giới** (chẳng hạn người dùng ở Đức phải vào máy chủ ở EU). Hai thứ này nghe giống nhau nhưng xuất phát từ hai mục đích khác hẳn.

**CloudFront** và **Global Accelerator** đều dùng mạng Edge của AWS để đến gần người dùng, nhưng triết lý khác nhau:

- **CloudFront** là CDN: **giữ bản sao nội dung** ở rìa mạng (cache). Hợp với nội dung HTTP/HTTPS, đặc biệt là nội dung tĩnh hoặc có thể cache. Đi với **OAC** (Origin Access Control) để S3 bucket chỉ nhận truy cập từ CloudFront.
- **Global Accelerator** **không cache gì cả**. Nó cho người dùng một cặp **IP anycast tĩnh**, đón lưu lượng ở Edge gần nhất rồi chở qua mạng xương sống của AWS. Hợp với **TCP/UDP** (game, VoIP), với nhu cầu **IP tĩnh**, và với failover giữa các Region nhanh hơn DNS.

Tóm lại: **CloudFront mang dữ liệu đến gần người dùng; Global Accelerator mang người dùng đến gần dữ liệu.**

---

## Phần V. Sự tồn tại: triết học của tính toán

Có thể xếp các dịch vụ compute trên một trục duy nhất: **bạn muốn sở hữu bao nhiêu phần của sự tồn tại?**

```
Kiểm soát nhiều ◄────────────────────────────────────────────► Kiểm soát ít
Vận hành nặng                                                   Vận hành nhẹ

EC2  →  ECS/EKS trên EC2  →  ECS/EKS trên Fargate  →  Lambda
(máy)   (container, bạn lo máy)  (container, AWS lo máy)   (chỉ còn hàm)
```

Đi về phía phải, bạn đánh đổi quyền kiểm soát lấy sự nhẹ nhàng. Đi về phía trái, bạn giành lại kiểm soát và gánh thêm trách nhiệm.

### EC2: tồn tại liên tục

EC2 là một máy ảo, **tồn tại liên tục** cho đến khi bạn tắt nó. Những điều cần hiểu:

- **Loại instance** phản ánh hình dáng của công việc: *General purpose* (M, T) cân bằng; *Compute optimized* (C) cho tính toán nặng; *Memory optimized* (R, X) cho database trong bộ nhớ; *Storage optimized* (I, D) cho I/O cục bộ cao; *Accelerated* (P, G, Inf) cho GPU và ML. Dòng **Graviton** (ARM) cho giá trên hiệu năng tốt hơn và tiêu thụ ít năng lượng hơn.
- **Placement Group** phản ánh **quan hệ không gian** giữa các máy:
  - **Cluster**: gom sát nhau trong một AZ, cho độ trễ mạng cực thấp (HPC), nhưng chung số phận nếu phần cứng gặp sự cố.
  - **Spread**: mỗi máy trên một phần cứng riêng (tối đa 7 instance mỗi AZ), cho các máy *quan trọng không được chết cùng nhau*.
  - **Partition**: chia thành nhóm phân vùng tách biệt, cho hệ phân tán lớn như Hadoop, Cassandra, Kafka.

  Đây là bài học muôn thuở về **gần nhau thì nhanh, xa nhau thì an toàn**.

### Quan hệ với thời gian: mô hình định giá

Mô hình định giá EC2 thực chất là **các kiểu cam kết khác nhau với tương lai**:

| Mô hình | Lời hứa | Phần thưởng | Phù hợp |
|---|---|---|---|
| **On-Demand** | Không hứa gì | Linh hoạt tuyệt đối, giá cao nhất | Tải không đoán trước, ngắn hạn |
| **Reserved Instances / Savings Plans** | Hứa dùng 1 hoặc 3 năm | Giảm đến ~72% | Tải ổn định, chạy liên tục |
| **Spot** | Chấp nhận bị thu hồi bất cứ lúc nào (báo trước 2 phút) | Giảm đến ~90% | Batch, xử lý ảnh, CI, bất cứ việc gì **chịu được gián đoạn** |
| **Dedicated Host** | Thuê nguyên máy chủ vật lý | Đáp ứng **license theo socket/core** (BYOL) và tuân thủ | |
| **Dedicated Instance** | Phần cứng không chia sẻ với khách khác | Cách ly | |

Có một sự công bằng gần như đạo đức trong bảng này: **ai cam kết nhiều với tương lai thì được trả công bằng giá rẻ; ai chấp nhận bất định thì được giảm giá nhiều nhất.** Savings Plans linh hoạt hơn RI (cam kết theo *số tiền mỗi giờ* chứ không theo loại máy), nên thường là đáp án khi đề nói "linh hoạt đổi loại instance, Region, thậm chí sang Lambda hay Fargate".

Khi đề có cụm **"fault-tolerant / can be interrupted / stateless batch"** cùng với **"most cost-effective"**, gần như chắc chắn đáp án là **Spot**. Khi đề có **"steady-state / 24/7 / 1–3 years"**, đáp án là **RI hoặc Savings Plans**.

### Auto Scaling và Load Balancer: cơ thể tự điều tiết

Một hệ thống sống phải **tự co giãn** theo nhu cầu như một cơ thể tự điều hòa thân nhiệt. **Auto Scaling Group (ASG)** làm việc đó:

- Duy trì số máy trong khoảng *min–max*, thay máy hỏng (dựa trên health check của EC2 hoặc của ELB).
- **Target tracking**: "giữ CPU trung bình ở 50%", đơn giản và thường là đáp án tốt nhất.
- **Step / Simple scaling**: phản ứng theo ngưỡng CloudWatch Alarm.
- **Scheduled**: biết trước giờ cao điểm (8h sáng thứ Hai chẳng hạn).
- **Predictive**: dùng học máy để đoán trước theo chu kỳ.

**Elastic Load Balancer** là **cửa ngõ duy nhất** giấu đi sự thay đổi liên tục của các máy phía sau:

- **ALB** (tầng 7, HTTP/HTTPS): hiểu được *nội dung* yêu cầu nên định tuyến theo **path** (`/api`, `/images`), **host**, header; hợp với microservices và container.
- **NLB** (tầng 4, TCP/UDP/TLS): không đọc nội dung, chỉ chuyển gói tin, nên **cực nhanh, hàng triệu request mỗi giây, có IP tĩnh hoặc Elastic IP**.
- **GWLB** (tầng 3): dành cho việc chèn **thiết bị bảo mật bên thứ ba** (firewall, IDS/IPS) vào luồng mạng.

Quy tắc nhớ: **cần hiểu yêu cầu → ALB; cần tốc độ thô và IP tĩnh → NLB; cần kiểm tra gói tin bằng thiết bị ảo → GWLB.**

Một chi tiết nhỏ mà có ý nghĩa: nếu ứng dụng lưu phiên đăng nhập trong bộ nhớ của từng máy thì phải dùng **sticky session**, nhưng đó là dấu hiệu của thiết kế yếu. Thiết kế tốt **đẩy trạng thái ra ngoài** (ElastiCache, DynamoDB) để mọi máy đều thay thế được cho nhau. Đây là nguyên lý **stateless**, và nó chính là điều kiện để triết lý "gia súc chứ không phải thú cưng" vận hành được.

### Container: đóng gói sự tồn tại

Container đóng gói ứng dụng cùng mọi phụ thuộc của nó thành một khối chạy giống nhau ở mọi nơi.

- **ECS**: bộ điều phối container của riêng AWS, đơn giản và tích hợp sâu.
- **EKS**: Kubernetes được quản lý. Chọn khi đề nói "đã dùng Kubernetes", "open-source", "tránh lock-in", "chuyển từ K8s on-premises".
- **Fargate**: **chế độ chạy không cần quản máy** cho cả ECS và EKS. Bạn khai báo CPU/RAM cho task, AWS lo phần còn lại.
- **ECR**: kho lưu container image.

### Lambda: tồn tại chỉ khi được gọi

Lambda là điểm tận cùng của trục: **mã chỉ tồn tại trong khoảnh khắc nó được cần đến.** Không có sự kiện thì không có máy, không có chi phí. Có sự kiện (file vào S3, request qua API Gateway, tin nhắn vào SQS, lịch hẹn của EventBridge) thì hàm thức dậy, làm việc, rồi biến mất.

Tồn tại phù du thì có giới hạn:

- **Thời gian chạy tối đa 30 phút** (trước tháng 11/2026 là 15 phút, đề thi có thể vẫn dùng mốc cũ). Việc dài hơn → Step Functions (chia nhỏ), ECS/Fargate, hoặc AWS Batch.
- Bộ nhớ có giới hạn (tối đa 10 GB), và CPU tăng theo bộ nhớ.
- **Cold start**: lần gọi đầu phải khởi tạo môi trường. Giải pháp là **Provisioned Concurrency** (giữ sẵn môi trường nóng) hoặc SnapStart (Java, Python, .NET).
- Mặc định Lambda chạy ngoài VPC của bạn. Cho vào VPC để truy cập RDS thì nên dùng **RDS Proxy** để không làm cạn kết nối database khi Lambda co giãn ồ ạt.

Khi đề có **"serverless", "event-driven", "pay per invocation", "không muốn quản lý server"** và tác vụ ngắn, Lambda là câu trả lời tự nhiên. Khi đề có **"chạy hàng giờ"**, Lambda bị loại ngay.

---

## Phần VI. Ký ức: triết học của lưu trữ

Một hệ thống không có ký ức chỉ là phản xạ. Lưu trữ là **ký ức** của hệ thống, và AWS phân biệt **ba cách nhớ** khác nhau về bản chất.

### Ba hình thức của ký ức

| Hình thức | Bản chất | Dịch vụ | Ẩn dụ |
|---|---|---|---|
| **Block** | Dãy khối thô, hệ điều hành tự định dạng | **EBS**, Instance Store | Ổ cứng gắn vào một cơ thể |
| **File** | Cây thư mục, nhiều máy cùng mở | **EFS**, **FSx** | Tủ hồ sơ chung của văn phòng |
| **Object** | Đối tượng + metadata + khóa, truy cập qua HTTP | **S3** | Kho lưu trữ khổng lồ, gọi tên là lấy ra |

**EBS** là ổ đĩa mạng gắn vào một EC2, và **thuộc về một AZ**. Muốn mang sang AZ khác thì phải chụp **snapshot** (lưu ở S3, có thể copy sang Region khác) rồi khôi phục. Đây là một ràng buộc địa lý mà đề thi rất hay dùng. Các loại EBS phản ánh hai loại hiệu năng:

- **IOPS** (số thao tác nhỏ mỗi giây, quan trọng với database): **gp3** cân bằng và cho phép chỉnh IOPS độc lập với dung lượng; **io2 / io2 Block Express** khi cần IOPS rất cao và ổn định. io1/io2 hỗ trợ **Multi-Attach** (một volume gắn nhiều instance trong cùng AZ).
- **Throughput** (MB/s, quan trọng với đọc ghi tuần tự lớn như log hay big data): **st1** (HDD); **sc1** cho dữ liệu lạnh, rẻ nhất.

**Instance Store** là đĩa vật lý gắn liền máy chủ: **nhanh nhất nhưng phù du**. Máy dừng là dữ liệu mất. Đó là **ký ức ngắn hạn**, hợp với cache, buffer, dữ liệu tạm có thể tái tạo.

**EFS** là hệ thống file NFS dùng chung cho **nhiều EC2 ở nhiều AZ** (Linux), tự co giãn. Khi đề nói "nhiều instance cần chia sẻ cùng file", chọn EFS. **FSx** là họ hệ thống file chuyên biệt:

- **FSx for Windows File Server**: SMB, Active Directory, cho ứng dụng Windows.
- **FSx for Lustre**: hiệu năng cực cao cho **HPC và ML**, tích hợp với S3.
- **FSx for NetApp ONTAP / OpenZFS**: khi chuyển từ hệ NAS sẵn có.

### S3: ký ức gần như bất tử

S3 được thiết kế với độ bền **11 số 9** (99,999999999%): lưu 10 triệu object thì trung bình 10.000 năm mới mất một cái. Đó là thứ gần nhất với **ký ức bất tử** mà kỹ thuật tạo ra được. Bản chất của S3 là: **dữ liệu không nằm trong cây thư mục mà nằm trong một không gian phẳng khổng lồ, mỗi object được gọi bằng một khóa.**

Ký ức thì có **nhiệt độ**. Thứ ta nghĩ đến hằng ngày là ký ức nóng, thứ năm năm mới lục lại là ký ức lạnh. Các **lớp lưu trữ** của S3 chính là thang nhiệt độ đó:

| Lớp | Nhiệt độ | Đặc điểm cần nhớ |
|---|---|---|
| **Standard** | Nóng | Truy cập thường xuyên, nhiều AZ |
| **Intelligent-Tiering** | Tự điều chỉnh | Tự chuyển lớp theo mẫu truy cập, **không phí truy xuất**. Chọn khi **mẫu truy cập không đoán trước được** |
| **Standard-IA** | Ấm | Ít truy cập nhưng cần lấy **ngay lập tức**; có phí truy xuất; lưu tối thiểu 30 ngày |
| **One Zone-IA** | Ấm, mong manh | Như IA nhưng **chỉ một AZ**, rẻ hơn. Chỉ dùng cho dữ liệu **tái tạo được** |
| **Glacier Instant Retrieval** | Lạnh nhưng lấy ngay | Truy cập khoảng một lần mỗi quý, lấy ra trong mili giây |
| **Glacier Flexible Retrieval** | Lạnh | Lấy ra trong vài phút (expedited) đến vài giờ (standard, bulk) |
| **Glacier Deep Archive** | Băng giá | Rẻ nhất; lấy ra mất **12 đến 48 giờ**. Lưu trữ tuân thủ 7–10 năm |

Câu hỏi về S3 gần như luôn là bài toán ba biến: **tần suất truy cập**, **tốc độ cần lấy lại**, và **có chịu được mất mát khi một AZ sập không**. Nắm được ba biến này thì không cần thuộc bảng.

**Lifecycle policy** biến thang nhiệt độ thành quy trình tự động: "sau 30 ngày chuyển sang IA, sau 90 ngày sang Glacier, sau 7 năm thì xóa". Đó là **sự lãng quên có kế hoạch**, một khái niệm vừa kinh tế vừa có chút triết lý.

### Bảo vệ ký ức khỏi sai lầm và ác ý

- **Versioning**: mỗi lần ghi đè hay xóa đều giữ lại phiên bản cũ. Ký ức không bị ghi đè mà chỉ được **bồi thêm lớp**.
- **MFA Delete**: muốn xóa vĩnh viễn thì phải xác thực thêm.
- **Object Lock** (mô hình WORM, *write once read many*): ở chế độ **Compliance**, **không ai, kể cả root**, xóa được trước hạn. Ở chế độ **Governance**, người có quyền đặc biệt vẫn có thể gỡ. Đây là ký ức được **pháp luật đóng dấu**.
- **Replication** (CRR giữa các Region, SRR trong cùng Region): sao chép ký ức sang nơi khác để chống thảm họa, giảm độ trễ, hoặc tuân thủ quy định. Điều kiện bắt buộc là **cả hai bucket phải bật Versioning**.
- **Presigned URL**: cấp cho người không có tài khoản AWS một đường dẫn **tạm thời** để tải lên hoặc tải xuống một object. Lại là triết lý *quyền tạm thời an toàn hơn quyền vĩnh viễn*.

Về hiệu năng: **Transfer Acceleration** tăng tốc tải lên từ xa qua mạng Edge; **Multipart Upload** chia file lớn thành nhiều phần tải song song (khuyến nghị từ 100 MB, bắt buộc với file trên 5 GB).

### Di cư của ký ức: chuyển dữ liệu lên mây

Câu hỏi "chuyển 500 TB lên AWS bằng cách nào" thực chất là bài toán **vật lý**: băng thông nhân thời gian. 500 TB qua đường 1 Gbps mất hơn một tháng *nếu dùng hết băng thông*. Khi đó **chở ổ cứng bằng xe tải lại nhanh hơn Internet**. Đó là lý do có **Snow Family**:

- **Snowcone**: nhỏ, vài TB, dùng ở vùng xa (edge).
- **Snowball Edge**: từ hàng chục đến khoảng 200 TB mỗi thiết bị, có thể tính toán tại chỗ.
- (Snowmobile, chiếc xe tải chở cả container ổ cứng cho quy mô exabyte, đã ngừng cung cấp. Snowcone và Snowball Edge cũng lần lượt ngừng vào cuối 2024 và cuối 2025, nhưng Snow Family vẫn nằm trong phạm vi đề thi.)

Khi có đủ băng thông:

- **DataSync**: đồng bộ dữ liệu (NFS, SMB, HDFS, S3...) lên S3, EFS, FSx một cách **trực tuyến, tự động, có lịch**.
- **Storage Gateway**: **cây cầu lâu dài** để ứng dụng on-premises dùng lưu trữ đám mây như ổ đĩa cục bộ: *File Gateway* (NFS/SMB → S3), *Volume Gateway* (iSCSI), *Tape Gateway* (thay hệ băng từ backup).
- **Transfer Family**: SFTP/FTPS/FTP vào S3 hoặc EFS, cho các đối tác vẫn quen gửi file kiểu cũ.

Phân biệt cốt lõi: **DataSync là di chuyển, Storage Gateway là chung sống.**

Về di cư ứng dụng và database: **Application Migration Service (MGN)** "nhấc và đặt" (lift-and-shift) máy chủ lên EC2; **DMS** chuyển database, có thể kèm **SCT** khi đổi engine (Oracle sang Aurora chẳng hạn), và có CDC để giữ đồng bộ liên tục trong lúc chuyển.

---

## Phần VII. Tri thức có cấu trúc: triết học của cơ sở dữ liệu

Nếu lưu trữ là ký ức thì cơ sở dữ liệu là **tri thức có cấu trúc**: ký ức đã được sắp xếp để trả lời câu hỏi. Mà mỗi kiểu câu hỏi cần một kiểu sắp xếp khác nhau. Đây là triết lý **purpose-built database** của AWS: **không có một database cho mọi thứ.**

### Quan hệ hay không quan hệ: hai thế giới quan

- **Database quan hệ** (RDS, Aurora) tin rằng thế giới có thể mô tả bằng **bảng và quan hệ**, với giao dịch ACID, JOIN và lược đồ chặt chẽ. Mạnh ở tính nhất quán và truy vấn phức tạp. Yếu ở chỗ khó mở rộng ngang khi lượng ghi khổng lồ.
- **NoSQL** (DynamoDB) tin rằng **bạn phải biết trước mình sẽ hỏi gì**. Dữ liệu được tổ chức quanh mẫu truy cập (partition key, sort key), đổi lại là khả năng **mở rộng gần như vô hạn với độ trễ mili giây ổn định**. Yếu ở truy vấn tùy biến và JOIN.

Từ khóa đề thi: *"complex queries, joins, transactions, existing SQL app"* → quan hệ. *"Massive scale, key-value, millisecond latency, unpredictable traffic, serverless"* → DynamoDB.

### RDS: hai bản sao, hai mục đích

Đây là **chỗ phân biệt quan trọng nhất** về database trong đề thi, và cũng là nơi hiểu bản chất giúp nhiều nhất:

| | **Multi-AZ** | **Read Replica** |
|---|---|---|
| **Mục đích** | **Sống sót** (High Availability) | **Hiệu năng** (mở rộng đọc) |
| Sao chép | **Đồng bộ** (synchronous) | **Bất đồng bộ** (asynchronous) |
| Bản sao có phục vụ đọc không? | Với Multi-AZ instance truyền thống thì **không**: standby chỉ chờ để thay thế (*) | **Có**: chia tải đọc |
| Khi primary chết | **Tự động failover**, giữ nguyên endpoint | Phải **promote thủ công** |
| Phạm vi | Trong Region | Trong Region **hoặc khác Region** |

(*) Kiểu triển khai mới hơn, *Multi-AZ DB cluster*, có hai standby đọc được. Nhưng trong tư duy đề thi, ý chính vẫn là: **Multi-AZ để không chết, Read Replica để chạy nhanh.**

Vì sao Multi-AZ phải đồng bộ? Vì mục đích của nó là **không mất dữ liệu khi thay thế**: một giao dịch chỉ được coi là xong khi cả hai bên đã ghi. Vì sao Read Replica được phép bất đồng bộ? Vì mục đích của nó là **chia tải**, và chậm vài giây (*replication lag*) là cái giá chấp nhận được để không làm chậm primary. **Mục đích quyết định cơ chế.** Hiểu câu này rồi thì bạn không cần học thuộc bảng trên.

Cũng thuộc nhóm này:

- **RDS Proxy**: gom kết nối, giảm tải cho database khi có quá nhiều kết nối ngắn (rất hay đi cùng Lambda), và rút ngắn thời gian failover.
- **Backup tự động** (point-in-time recovery, giữ tối đa 35 ngày) và **snapshot thủ công** (giữ vô thời hạn).
- **Mã hóa RDS phải bật lúc tạo.** Muốn mã hóa một database đang chạy chưa mã hóa thì phải: snapshot → copy snapshot có mã hóa → khôi phục từ bản copy.

### Aurora: database quan hệ được nghĩ lại cho đám mây

Aurora tách **tầng tính toán** khỏi **tầng lưu trữ**. Lưu trữ là một khối phân tán tự co giãn, **6 bản sao trên 3 AZ**, chịu được mất 2 bản mà vẫn ghi được, mất 3 bản mà vẫn đọc được. Từ thiết kế đó sinh ra:

- Tối đa **15 Aurora Replica** chia chung lớp lưu trữ, độ trễ sao chép rất thấp, failover nhanh.
- **Aurora Global Database**: sao chép sang Region khác với độ trễ thường dưới 1 giây, và promote Region phụ trong khoảng một phút. Đây là câu trả lời cho **"DR liên vùng với RPO/RTO rất thấp cho database quan hệ"**.
- **Aurora Serverless v2**: tự co giãn năng lực tính toán theo tải, hợp với tải bất định hoặc gián đoạn.
- Các endpoint: *writer* (cluster endpoint), *reader* (cân bằng tải đọc), và *custom endpoint* (nhóm replica riêng, ví dụ cho analytics).

### DynamoDB: quy mô như một bản chất

- **On-Demand** (trả theo request, cho tải không đoán trước) hoặc **Provisioned** (đặt trước năng lực, kèm auto scaling, rẻ hơn khi tải ổn định). Đây lại là bài toán "cam kết với tương lai".
- **DAX**: cache trong bộ nhớ đặt trước DynamoDB, đưa độ trễ đọc từ **mili giây xuống micro giây**. Thấy chữ "microsecond" là nghĩ đến DAX.
- **Global Tables**: nhân bản nhiều Region, **active-active**, ghi được ở mọi nơi.
- **DynamoDB Streams**: mỗi thay đổi thành một sự kiện, kích hoạt Lambda. Database bắt đầu **kể lại lịch sử của chính nó**.
- **TTL**: tự xóa item hết hạn, lại là sự lãng quên có kế hoạch.
- Backup point-in-time (PITR) và export sang S3.

### ElastiCache: trí nhớ làm việc

Nếu database là trí nhớ dài hạn thì cache là **trí nhớ làm việc**: nhỏ, nhanh, và dễ quên. ElastiCache có hai engine:

- **Redis** (và Valkey, nhánh mã nguồn mở tương thích): cấu trúc dữ liệu phong phú, **sao lưu, nhân bản, Multi-AZ failover**, pub/sub, sorted set (bảng xếp hạng). Chọn khi cần **bền và sẵn sàng**.
- **Memcached**: đơn giản, đa luồng, **không** sao lưu hay nhân bản. Chọn khi chỉ cần cache thuần túy và đơn giản nhất.

Dùng cache để **giảm tải đọc cho database** và **lưu session** (để máy ứng dụng trở nên stateless). Hai chiến lược: *lazy loading* (chỉ cache khi có người hỏi) và *write-through* (ghi vào cache mỗi khi ghi vào database).

### Những database chuyên biệt

Mỗi cái trả lời một **dạng câu hỏi** riêng của thế giới:

| Câu hỏi | Dịch vụ |
|---|---|
| "Tổng doanh thu theo vùng 5 năm qua?" (phân tích, OLAP, petabyte) | **Redshift** |
| "Bạn của bạn của tôi là ai?" (quan hệ, đồ thị) | **Neptune** |
| "Nhiệt độ cảm biến biến thiên theo thời gian ra sao?" | **Timestream** (bản LiveAnalytics ngừng nhận khách mới từ 06/2025) |
| "Tài liệu JSON có cấu trúc linh hoạt" (tương thích MongoDB) | **DocumentDB** |
| "Dữ liệu dạng cột rộng" (tương thích Cassandra) | **Keyspaces** |
| "Lịch sử bất biến, kiểm chứng được bằng mật mã" | **QLDB** (đã ngừng hẳn từ 31/07/2025, nhưng vẫn có thể xuất hiện trong tài liệu và đề cũ) |
| "Tìm kiếm toàn văn, phân tích log" | **OpenSearch** |

Bảng này cho thấy một điều sâu hơn: **hình dạng của dữ liệu đi theo hình dạng của câu hỏi.** Chọn sai database chẳng phải vì nó yếu, mà vì nó được dựng để trả lời một câu hỏi khác.

---

## Phần VIII. Thời gian và giao tiếp: triết học của sự tách rời

### Đồng bộ và bất đồng bộ

Khi dịch vụ A gọi dịch vụ B và **chờ** B trả lời, hai bên bị **trói số phận vào nhau**. B chậm thì A chậm. B sập thì A sập. Giờ cao điểm, B quá tải kéo theo A quá tải, rồi kéo theo cả hệ thống. Đó là **sự ràng buộc chặt** (*tight coupling*).

Lời giải đã có từ lâu trong đời sống con người: **hộp thư**. Bạn không cần người nhận có mặt lúc bạn gửi thư. Thư nằm trong hộp, người nhận đọc khi họ sẵn sàng. Đó là **tách rời** (*decoupling*), và đây là một trong những ý tưởng mạnh nhất của kiến trúc phân tán. Khi đề nói *"decouple", "spiky traffic overwhelms the backend", "don't lose orders during peak"*, lời giải gần như luôn có một hàng đợi hoặc một bus sự kiện.

### SQS: hàng đợi, một người gửi đến một người xử lý

**SQS** là hộp thư. Producer bỏ tin vào, consumer **kéo** (*poll*) ra xử lý theo nhịp của mình. Hàng đợi **hấp thụ cú sốc**: lưu lượng tăng vọt thì tin nhắn chờ trong hàng thay vì làm sập backend, và ASG có thể co giãn số consumer theo **độ dài hàng đợi**.

Các khái niệm cần hiểu bản chất:

- **Visibility timeout**: khi một consumer nhận tin, tin đó **tạm biến mất** với người khác. Xử lý xong thì consumer xóa tin. Nếu consumer chết giữa chừng, hết timeout tin sẽ **hiện lại** để người khác xử lý. Đây là cách hệ thống **tự chữa lành mà không cần ai giám sát**.
- **Dead-Letter Queue (DLQ)**: tin thất bại quá số lần quy định thì bị đưa ra hàng riêng để phân tích, thay vì kẹt mãi trong vòng lặp. Đây là **nơi cách ly những thứ độc hại**.
- **Standard vs FIFO**: Standard cho thông lượng gần như vô hạn, nhưng **có thể trùng lặp** (at-least-once) và **không đảm bảo thứ tự**. **FIFO** đảm bảo **đúng thứ tự** và **đúng một lần**, đổi lại thông lượng có giới hạn. Đề nói "thứ tự giao dịch quan trọng" hay "không được xử lý trùng" → FIFO.
- **Long polling**: chờ đến khi có tin thay vì hỏi liên tục, giảm request rỗng và giảm chi phí.
- Tin nhắn được giữ tối đa 14 ngày.

### SNS: loa phát thanh, một người nói, nhiều người nghe

**SNS** là mô hình **pub/sub**: publisher gửi tới một *topic*, mọi subscriber (SQS, Lambda, HTTP, email, SMS) đều nhận được, theo kiểu **đẩy** (*push*).

Mẫu kinh điển **fan-out**: **SNS → nhiều SQS**. Một đơn hàng mới được phát một lần, rồi hàng đợi thanh toán, hàng đợi kho và hàng đợi email mỗi bên nhận một bản và xử lý độc lập. Mỗi hệ thống con có nhịp riêng, không ai chờ ai. Đây là sự kết hợp giữa **loa phát thanh** và **hộp thư**.

### EventBridge: hệ thần kinh định tuyến theo ý nghĩa

**EventBridge** là bus sự kiện có **luật định tuyến theo nội dung**: "sự kiện nào có `status = FAILED` từ dịch vụ X thì gửi tới Lambda Y". Nó nhận sự kiện từ chính các dịch vụ AWS, từ ứng dụng SaaS bên thứ ba và từ ứng dụng của bạn. Nó còn có **Scheduler** (thay cho cron), *archive và replay* sự kiện, và *Pipes* để nối nguồn với đích.

Phân biệt nhanh: **SQS để đệm và chia việc; SNS để phát tán; EventBridge để định tuyến theo ý nghĩa và tích hợp đa nguồn.**

### Kinesis: dòng sông dữ liệu

Hàng đợi chứa những **lá thư rời**, mỗi lá xử lý xong là bỏ. **Kinesis** chứa một **dòng chảy liên tục** với thứ tự trong mỗi shard, và **nhiều consumer có thể đọc lại cùng một dòng** trong thời gian lưu giữ (mặc định 24 giờ, kéo dài được đến 365 ngày).

- **Kinesis Data Streams**: dòng dữ liệu thời gian thực, bạn tự viết consumer. Năng lực tính theo **shard** (hoặc chế độ on-demand). Đề nói "real-time", "clickstream", "IoT telemetry", "nhiều ứng dụng cùng đọc một luồng" → Data Streams.
- **Amazon Data Firehose** (tên cũ Kinesis Data Firehose): **giao hàng gần thời gian thực** (near real-time, có buffer) tới S3, Redshift, OpenSearch, Splunk. **Không cần viết code**, tự co giãn, có thể biến đổi dữ liệu bằng Lambda. Đề nói "load streaming data into S3/Redshift với ít vận hành nhất" → Firehose.
- **Managed Service for Apache Flink** (trước là Kinesis Data Analytics): phân tích trên dòng chảy bằng SQL hoặc Flink.
- **MSK**: Kafka được quản lý, khi đã dùng Kafka sẵn.

Sự khác biệt giữa SQS và Kinesis cũng là sự khác biệt giữa **việc cần làm** (*task*) và **sự thật đã xảy ra** (*event log*). Việc làm xong thì xóa. Sự thật thì ai cũng có quyền đọc lại.

### Step Functions: nhạc trưởng

Khi một quy trình có nhiều bước (kiểm tra → thanh toán → giao hàng → thông báo), có rẽ nhánh, thử lại, chờ con người phê duyệt, thì cần một **nhạc trưởng** giữ trạng thái của cả bản nhạc. **Step Functions** là máy trạng thái trực quan: mỗi bước là một Lambda hay một lời gọi dịch vụ, còn lỗi thì có retry và catch được khai báo rõ ràng.

Đây là cặp đối lập kinh điển của kiến trúc phân tán: **choreography** (các dịch vụ tự phản ứng với sự kiện, như EventBridge/SNS) và **orchestration** (một nhạc trưởng điều phối, như Step Functions). Cái trước linh hoạt, cái sau dễ hiểu và dễ theo dõi.

### API Gateway: mặt tiền

**API Gateway** là **mặt tiền** của hệ thống serverless: nhận HTTP request, xác thực (Cognito, Lambda authorizer, IAM), giới hạn tốc độ (*throttling*), cache, rồi chuyển tới Lambda hay dịch vụ phía sau. Bộ ba **API Gateway + Lambda + DynamoDB** là kiến trúc serverless "chuẩn mực" mà đề thi rất yêu thích. Ngoài REST và HTTP API, nó còn hỗ trợ **WebSocket** cho giao tiếp hai chiều thời gian thực. Với GraphQL thì có **AppSync**.

---

## Phần IX. Sự sụp đổ: triết học của độ tin cậy

> *"Everything fails, all the time."* (Werner Vogels, CTO của Amazon)

Đây có lẽ là câu quan trọng nhất của cả bộ tài liệu. Kiến trúc tin cậy **không phủ nhận sự hỏng hóc mà chấp nhận nó như một quy luật tự nhiên**, rồi thiết kế để **hỏng một phần mà không hỏng toàn bộ**.

### Đơn điểm chết và tính dư thừa

Câu hỏi đầu tiên khi nhìn vào bất kỳ sơ đồ kiến trúc nào: **"Nếu cái này chết thì sao?"** Thứ gì mà chết kéo theo cả hệ thống thì đó là **single point of failure**. Cách chữa luôn là **dư thừa** (*redundancy*) cộng **tự động phát hiện và thay thế**:

- Một EC2 → ASG trải trên nhiều AZ, phía sau ELB.
- Một database → RDS Multi-AZ hoặc Aurora.
- Một NAT Gateway → mỗi AZ một NAT Gateway.
- Một đường kết nối → Direct Connect + VPN dự phòng.
- Một Region → chiến lược DR liên vùng.

Ở mọi cấp độ, câu trả lời có cùng cấu trúc: **có bản thay thế, và có cơ chế tự động chuyển sang bản thay thế.**

### Hai con số của thảm họa: RPO và RTO

- **RPO** (*Recovery Point Objective*): **chấp nhận mất bao nhiêu dữ liệu?** Nhìn về quá khứ: "lần sao lưu gần nhất cách đây bao lâu?"
- **RTO** (*Recovery Time Objective*): **chấp nhận ngừng hoạt động bao lâu?** Nhìn về tương lai: "bao lâu nữa thì chạy lại?"

Hai con số này đo **giá trị của thời gian** đối với doanh nghiệp, và chúng **tỉ lệ nghịch với chi phí**. RPO/RTO càng gần 0 thì càng đắt. Bốn chiến lược DR là bốn điểm trên đường cong đó:

| Chiến lược | Hình ảnh | RPO/RTO | Chi phí |
|---|---|---|---|
| **Backup & Restore** | Chỉ giữ bản sao lưu; thảm họa xảy ra mới dựng lại từ đầu | Giờ | Thấp nhất |
| **Pilot Light** | **Ngọn lửa mồi**: dữ liệu luôn được sao chép (database chạy), nhưng tầng ứng dụng tắt, khi cần mới bật và scale | Hàng chục phút | Thấp–vừa |
| **Warm Standby** | Một **bản thu nhỏ** của toàn hệ thống luôn chạy; khi cần thì phóng to | Phút | Vừa–cao |
| **Multi-Site Active/Active** | Hai (hoặc nhiều) hệ thống đầy đủ cùng phục vụ | Gần 0 | Cao nhất |

Ẩn dụ "ngọn lửa mồi" rất đúng: bếp ga lúc nào cũng giữ một ngọn lửa nhỏ để khi cần thì bùng lên ngay, chứ không phải đi tìm diêm. Phân biệt Pilot Light với Warm Standby bằng một câu hỏi: **tầng ứng dụng có đang chạy không?** Pilot Light chỉ giữ phần lõi (dữ liệu). Warm Standby giữ mọi thứ, chỉ là ở quy mô nhỏ.

Đề thi sẽ cho một RPO/RTO và một ràng buộc chi phí. Việc của bạn là chọn **chiến lược rẻ nhất mà vẫn thỏa RPO/RTO**, chứ không phải chiến lược tốt nhất.

Công cụ hỗ trợ: **AWS Backup** (quản lý tập trung chính sách sao lưu cho nhiều dịch vụ, nhiều tài khoản, sao chép chéo Region, và *Vault Lock* chống xóa); **Elastic Disaster Recovery** (sao chép liên tục máy chủ để khôi phục nhanh); cùng các cơ chế sao chép có sẵn như S3 CRR, Aurora Global Database, DynamoDB Global Tables.

### Thiết kế để thất bại một cách duyên dáng

Ngoài dư thừa, kiến trúc tin cậy còn có những thói quen mang tính khôn ngoan hơn là kỹ thuật:

- **Tách rời** bằng hàng đợi, để một thành phần chậm không lây sang thành phần khác.
- **Thử lại có giãn cách** (*exponential backoff with jitter*), để không biến một sự cố nhỏ thành cơn bão request.
- **Giới hạn tốc độ** (*throttling*), để bảo vệ hệ thống khỏi chính người dùng của nó.
- **Kiểm thử thất bại có chủ đích** (*chaos engineering*, với **AWS Fault Injection Service**): không đợi thảm họa đến để biết mình có chịu nổi không.

---

## Phần X. Cái giá: triết học của chi phí

Trụ cột Cost Optimization có thể gói vào một câu: **mọi đồng tiền phải đổi được lấy giá trị.** Lãng phí trên đám mây có vài hình dạng quen thuộc, và mỗi hình dạng có một liều thuốc:

| Hình dạng lãng phí | Liều thuốc |
|---|---|
| Máy quá to so với việc (*over-provisioning*) | **Right-sizing**, với gợi ý từ **Compute Optimizer** |
| Máy chạy khi không ai dùng (ban đêm, cuối tuần) | **Auto Scaling**, lên lịch tắt, **serverless** |
| Trả giá On-Demand cho tải ổn định nhiều năm | **Savings Plans / Reserved Instances** |
| Trả giá đầy đủ cho việc chịu được gián đoạn | **Spot** |
| Dữ liệu lạnh nằm trong lớp lưu trữ nóng | **S3 Lifecycle, Intelligent-Tiering** |
| Lưu lượng ra Internet hoặc qua NAT không cần thiết | **VPC Gateway Endpoint**, CloudFront |
| Tự vận hành thứ không tạo khác biệt cho doanh nghiệp | **Dịch vụ managed** |
| Không biết tiền đi đâu | **Cost Explorer, Budgets, Cost Allocation Tags, CUR** |

Có một sự thật ít được nói ra: **chi phí dữ liệu truyền đi** (*data transfer*) thường là chi phí ẩn lớn nhất. Dữ liệu **vào** AWS thường miễn phí. Dữ liệu **ra** Internet và **giữa các Region** thì tốn phí, và giữa các AZ cũng tốn phí. Đó là lý do những đáp án giữ lưu lượng trong mạng AWS (endpoint, đặt tài nguyên cùng AZ khi hợp lý, CloudFront) thường là đáp án "cost-effective".

Còn một lớp chi phí nữa không hiện trên hóa đơn mà hiện trên **bảng lương**: thời gian kỹ sư vá hệ điều hành, nâng cấp database, canh chừng máy chủ. AWS gọi đó là *undifferentiated heavy lifting*: việc nặng nhọc mà không tạo lợi thế cạnh tranh. Một dịch vụ managed có thể đắt hơn EC2 trên hóa đơn mà vẫn rẻ hơn tính trên **tổng chi phí sở hữu**. Đề thi phân biệt điều này qua hai cụm từ khác nhau: *"most cost-effective"* và *"least operational overhead"*.

---

## Phần XI. Tự nhận thức: quan sát và vận hành

Một hệ thống trưởng thành phải **biết về chính nó**. Đây là phần nhận thức luận của kiến trúc:

- **CloudWatch**: các giác quan. **Metrics** (số đo), **Logs** (lời kể), **Alarms** (phản xạ, có thể kích hoạt Auto Scaling, SNS, hành động EC2), **Dashboards**. Một chi tiết kinh điển: **bộ nhớ (RAM) và dung lượng đĩa bên trong EC2 không phải metric mặc định**; phải cài **CloudWatch Agent** mới thấy, vì AWS chỉ nhìn được máy từ bên ngoài lớp ảo hóa.
- **CloudTrail**: **ký ức về hành động**, ghi các lời gọi API quản trị (thao tác trên dữ liệu như đọc, xóa object S3 thì phải bật *data events*). Câu hỏi "ai đã xóa bucket này?" có câu trả lời ở đây.
- **AWS Config**: **ký ức về trạng thái**, kèm luật kiểm tra tuân thủ ("bucket nào đang public?") và khả năng tự sửa (*remediation*).
- **X-Ray**: lần theo một request qua nhiều dịch vụ để tìm nút cổ chai.
- **Systems Manager**: bàn tay vận hành. **Session Manager** cho vào máy **không cần SSH, không cần mở cổng 22, không cần bastion host**, và có thể ghi lại toàn bộ phiên vào S3 hoặc CloudWatch Logs. **Patch Manager** vá hàng loạt. **Run Command** chạy lệnh trên cả đội máy. **Parameter Store** giữ cấu hình.
- **Trusted Advisor**: người cố vấn chỉ ra chỗ lãng phí, lỗ hổng bảo mật và giới hạn sắp chạm.

Và trên tất cả là ý tưởng **Infrastructure as Code**: **CloudFormation** (và CDK sinh ra CloudFormation) mô tả toàn bộ hạ tầng bằng văn bản có phiên bản, tái tạo được, kiểm duyệt được. Hạ tầng thôi là **kết quả của các thao tác tay** và trở thành **hệ quả của một văn bản**. Nhờ vậy cả một môi trường có thể dựng lại ở Region khác trong vài phút, và DR không còn là chuyện cầu may. Ở quy mô tổ chức, **AWS Organizations** (gom tài khoản, SCP, thanh toán hợp nhất) và **Control Tower** (dựng sẵn một *landing zone* nhiều tài khoản có rào chắn) đưa cùng triết lý đó lên tầm quản trị.

Có thể tóm như sau: **CloudWatch trả lời "đang thế nào?"; CloudTrail trả lời "ai đã làm gì?"; Config trả lời "đã từng thế nào và có đúng luật không?".**

---

## Phần XII. Những vùng còn lại: phân tích dữ liệu và trí tuệ nhân tạo

Các phần này chiếm tỉ trọng nhỏ trong đề, nhưng vẫn theo cùng một logic: **chọn mức trừu tượng phù hợp**.

**Phân tích dữ liệu** có một hình mẫu chung là **data lake trên S3**:

- Dữ liệu thô đổ vào S3 (qua Firehose, DMS, DataSync).
- **Glue** khám phá lược đồ (*crawler*), lập danh mục (*Data Catalog*) và biến đổi dữ liệu (ETL serverless).
- **Athena** truy vấn SQL **trực tiếp trên S3**, serverless, trả tiền theo lượng dữ liệu quét. Dùng định dạng cột (**Parquet/ORC**) và phân vùng (*partition*) để quét ít hơn, tức là rẻ hơn và nhanh hơn.
- **Redshift** cho kho dữ liệu hiệu năng cao (và **Redshift Spectrum** để truy vấn sang S3).
- **EMR** khi cần Hadoop/Spark với toàn quyền kiểm soát.
- **QuickSight** để trực quan hóa.
- **Lake Formation** để quản trị quyền truy cập chi tiết trên data lake.

Đề nói "phân tích ad-hoc dữ liệu trong S3, không muốn quản lý hạ tầng" → **Athena**. "Truy vấn phức tạp, lặp lại thường xuyên trên dữ liệu có cấu trúc lớn" → **Redshift**.

**AI/ML** cũng phân tầng theo mức trừu tượng: các dịch vụ **dùng ngay** cho một nhiệm vụ cụ thể (**Rekognition** nhìn ảnh, **Transcribe** nghe, **Polly** nói, **Translate** dịch, **Comprehend** hiểu văn bản, **Textract** đọc tài liệu, **Lex** hội thoại, **Kendra** tìm kiếm thông minh, **Personalize** gợi ý, **Forecast** dự báo, **Fraud Detector** phát hiện gian lận; riêng Kendra, Forecast và Fraud Detector nay không còn nhận khách mới); tầng **tự xây mô hình** là **SageMaker**; và tầng **mô hình nền tảng** là **Bedrock**. Quy tắc quen thuộc: **có dịch vụ chuyên biệt thì dùng nó, đừng tự huấn luyện mô hình**, vì đó là đáp án "least operational overhead".

---

## Phần XIII. Phương pháp: biện chứng của việc đọc đề

Đến đây ta có một **tư duy** thay cho một danh mục. Tư duy ấy chuyển thành phương pháp giải đề gồm năm bước.

**Bước 1: Tìm tình huống thật.** Bỏ phần trang trí của câu chuyện ("một công ty thương mại điện tử đang phát triển nhanh...") để thấy bài toán thật: lưu trữ? kết nối? tách rời? phục hồi?

**Bước 2: Tìm ràng buộc tuyệt đối.** Những điều kiện **phải** thỏa: "không được đi qua Internet", "dữ liệu phải ở EU", "xử lý trong 2 giờ", "phải giữ thứ tự", "không được sửa mã ứng dụng". Ràng buộc tuyệt đối **loại đáp án**.

**Bước 3: Tìm tính từ quyết định.** *Most cost-effective / least operational overhead / highest availability / lowest latency / most secure*. Tính từ này **xếp hạng các đáp án còn lại**.

**Bước 4: Loại trừ bằng nguyên lý.** Hầu hết đáp án sai vi phạm một nguyên lý đã bàn trong tiểu luận này:

- Nhúng access key thay vì dùng Role → vi phạm *quyền tạm thời*.
- Lambda cho tác vụ chạy hàng giờ → vi phạm *giới hạn của sự phù du*.
- Read Replica để đạt HA → nhầm *hiệu năng* với *sống sót*.
- VPC Peering cho hàng trăm VPC → vi phạm tính *không bắc cầu*.
- Direct Connect cho nhu cầu "ngay tuần này" → vi phạm *thời gian vật lý*.
- One Zone-IA cho dữ liệu không tái tạo được → vi phạm *bán kính thảm họa*.
- Dựng EC2 tự quản khi có dịch vụ managed và đề yêu cầu ít vận hành → vi phạm *undifferentiated heavy lifting*.
- Security Group để chặn một IP → vi phạm bản chất *chỉ có Allow*.

**Bước 5: Chọn đáp án "vừa đủ".** Giữa hai đáp án đều đúng, chọn cái **đơn giản hơn, managed hơn, và khớp chính xác với yêu cầu, không thừa**. Đề thi thưởng cho sự **tiết chế**: một đáp án multi-Region active-active cho bài toán chỉ cần Multi-AZ là sai, vì nó tốn kém vô ích.

Có thể gọi đây là **dao cạo Occam của kiến trúc**: *không thêm thành phần vào kiến trúc khi không cần thiết.*

---

## Kết luận: từ danh mục đến thế giới quan

Nhìn lại, hai trăm dịch vụ AWS không phải hai trăm thứ rời rạc. Chúng là câu trả lời cho một số ít câu hỏi lâu đời:

- **Tồn tại là gì?** Từ EC2 tồn tại liên tục đến Lambda tồn tại trong khoảnh khắc.
- **Ký ức là gì?** Block, file, object; nóng, ấm, lạnh, băng giá; nhớ và quên có kế hoạch.
- **Tri thức được tổ chức thế nào?** Bảng hay khóa, đồ thị hay chuỗi thời gian. Hình dạng của câu hỏi quyết định hình dạng của dữ liệu.
- **Ranh giới ở đâu?** VPC, subnet, Security Group. "Công khai" chỉ là có đường ra biển.
- **Tin ai?** IAM: mặc định từ chối, Deny luôn thắng, quyền tạm thời an toàn hơn quyền vĩnh viễn.
- **Giao tiếp ra sao?** Gọi trực tiếp hay để thư trong hộp, một người nghe hay cả quảng trường cùng nghe.
- **Sụp đổ thì sao?** Không có gì bất tử, nên không gì được phép là duy nhất.
- **Cái giá là gì?** Cam kết với tương lai được thưởng, sự bất định được giảm giá, còn lãng phí thì luôn có cách chữa.

Người kiến trúc sư giỏi không phải người thuộc lòng mọi con số. Đó là người, khi đứng trước một bài toán, **thấy được những câu hỏi ấy** và biết rằng mọi câu trả lời đều phải trả giá bằng một thứ khác. Nếu sau tiểu luận này bạn đọc một câu hỏi SAA-C03 và tự hỏi *"ràng buộc thật ở đây là gì, và mình đang đánh đổi cái gì lấy cái gì?"*, thì bạn đã nắm được điều kỳ thi thực sự muốn kiểm tra.

---

## Phụ lục: bản đồ đối chiếu với các file trong thư mục

Dùng tiểu luận này làm **khung tư duy**, rồi quay lại các file chi tiết để bổ sung con số và ví dụ:

| Phần trong tiểu luận | File chi tiết nên đọc tiếp |
|---|---|
| I–II. Nền tảng, sáu trụ cột, trách nhiệm chia sẻ | `00-tong-quan-overview.md`, `A-nen-tang-kien-truc.md` |
| III. Bảo mật, IAM, KMS | `05-security-services.md`, `B-bao-mat-compliance.md` |
| IV. Mạng | `04-networking-services.md` |
| V. Tính toán | `01-compute-services.md`, `C-kien-truc-web-app.md` |
| VI. Lưu trữ và di chuyển dữ liệu | `02-storage-services.md`, `D-kien-truc-luu-tru.md`, `10-migration-transfer.md` |
| VII. Cơ sở dữ liệu | `03-database-services.md`, `E-kien-truc-database.md` |
| VIII. Tích hợp ứng dụng | `07-application-integration.md`, `11-api-integration.md` |
| IX. Độ tin cậy và DR | `A`, `D`, `E`, `P-architecture-diagrams.md` |
| X. Chi phí | `A` (Cost pillar), `R-performance-benchmarks.md` |
| XI. Vận hành và quản trị | `06-management-governance.md`, `08-developer-tools.md` |
| XII. Phân tích, ML và dịch vụ khác | `09-analytics-bigdata.md`, `12-ml-ai.md`, `13-other-services.md` |
| XIII. Phương pháp đọc đề | `K-kich-ban-thi.md`, `L-quyet-dinh-nhanh.md`, `M-keywords-mapping.md` |
| So sánh dịch vụ dễ nhầm | `14-so-sanh-services.md`, `Q-service-comparisons.md` |
| Luyện tập | `S-practice-exam.md`, `T-hands-on-labs.md` |

**Gợi ý cách học:** đọc tiểu luận một lượt liền mạch, không dừng để ghi chép. Sau đó làm đề trong `S-practice-exam.md`. Với mỗi câu sai, hãy hỏi **"mình đã vi phạm nguyên lý nào trong tiểu luận?"** thay vì chỉ ghi nhớ đáp án đúng. Lâu dần, những nguyên lý ấy sẽ trở thành trực giác.
