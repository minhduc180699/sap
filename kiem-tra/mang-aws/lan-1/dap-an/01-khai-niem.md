# Đáp án: Khái niệm: Mạng AWS

> Chỉ mở sau khi đã nộp bài. Số câu là mã câu (#) trên giao diện.

**Câu 1** (NAT Gateway; Nằm ở đâu trong kiến trúc). Public NAT Gateway loại zonal phải đặt ở đâu?

**B.** Trong public subnet, có tuyến ra Internet Gateway

NAT Gateway cần tự ra được Internet nên nằm ở public subnet. Đặt trong private subnet là lỗi hay gặp, vì khi đó chính nó cũng không có đường ra. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 2** (Subnet, route table, Internet Gateway; Nó như thế nào). EC2 có public IPv4 gửi gói tin ra Internet. Internet Gateway làm gì với địa chỉ của gói tin đó?

**A.** Đổi IP riêng của máy thành public IP gắn với chính máy đó

Internet Gateway thực hiện NAT một-một. Hệ điều hành trong EC2 chỉ biết IP riêng. Dùng chung một IP cho nhiều máy là cách làm của NAT Gateway. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html

*Hỏi:* Tại sao một EC2 nằm sau Internet Gateway lại có thể có public IP?

*Đáp:* Vì public IP không nằm trên EC2. Nó là **một dòng ánh xạ do AWS giữ**: public IP này ứng với IP riêng của máy kia. "EC2 có public IP" là cách nói tắt của "có một public IP được gán cho EC2 này".

**Ví dụ:** EC2 có IP riêng 10.0.1.25, được gán public IP 54.1.2.3.
- Chiều ra: máy gửi gói tin với nguồn 10.0.1.25. Internet Gateway đổi nguồn thành 54.1.2.3.
- Chiều vào: gói tin gửi tới 54.1.2.3. Internet Gateway đổi đích thành 10.0.1.25 rồi chuyển vào máy.
- Trong máy, lệnh `ip addr` chỉ thấy 10.0.1.25.

**Chỗ dễ nhầm:** router ở nhà có một public IP, cả nhà dùng chung, nên máy phía sau không có public IP riêng. Internet Gateway không làm vậy. Nó không có một IP chung cho cả VPC, mà dịch một-một: mỗi EC2 được gán một public IP riêng. Thứ hoạt động giống router ở nhà là **NAT Gateway**.

**Vì sao phương án "giữ nguyên địa chỉ" sai:** hệ điều hành không biết public IP, nên gói tin rời máy vẫn mang IP riêng. IP riêng không đi được trên Internet, nên phải có bước đổi.

Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html (mục IP addresses and NAT)

*Hỏi:* Thành phần nào của AWS giữ mapping giữa public IP và IP riêng?

*Đáp:* Tách làm hai việc:
- **Nơi ghi mapping: card mạng ảo (ENI) của EC2.** Public IP hoặc Elastic IP là thuộc tính của ENI, đi kèm IP riêng trên ENI đó.
- **Nơi dùng mapping để đổi địa chỉ: Internet Gateway.** Khi gói tin đi qua, nó đổi IP riêng thành public IP và ngược lại.

**Vì sao ENI có public IP mà trong máy không thấy:** đây là thông tin AWS quản lý về ENI, ở bên ngoài hệ điều hành. Hệ điều hành chỉ được cấp IP riêng.

**Tự xem mapping:**
`aws ec2 describe-network-interfaces --network-interface-ids eni-xxx --query "NetworkInterfaces[].PrivateIpAddresses[].[PrivateIpAddress,Association.PublicIp]"`

**Hệ quả:** Elastic IP gắn được vào ENI, nên chuyển ENI phụ sang máy khác thì địa chỉ đi theo. Public IP tự cấp thì bị thu hồi khi dừng máy, bật lại sẽ nhận IP mới.

**Giới hạn:** các trang tài liệu đã đọc không nói bảng mapping được lưu trên phần cứng nào bên trong AWS. Họ mô tả Internet Gateway làm NAT một-một "về mặt logic".

Nguồn: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html và https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-instance-addressing.html

*Hỏi:* ENI có do hệ điều hành quản lý không?

*Đáp:* Không. **ENI là tài nguyên của AWS trong VPC**, bạn quản lý nó bằng console, CLI hoặc API của AWS. Hệ điều hành chỉ nhìn thấy ENI như một card mạng cắm vào máy (tên như `eth0`, `ens5`).

**AWS quản lý (hệ điều hành không thấy):** public IP hoặc Elastic IP, Security Group, subnet chứa ENI, việc gắn ENI vào máy nào.
**Hệ điều hành quản lý:** cấu hình của card mạng bên trong máy, như bật tắt card, IP riêng đang dùng, bảng định tuyến nội bộ, tường lửa của hệ điều hành.
**Cả hai cùng thấy:** IP riêng và địa chỉ MAC. AWS cấp, hệ điều hành dùng theo.

**Hình dung:** ENI giống card mạng kèm hồ sơ do AWS giữ. Hệ điều hành dùng được card nhưng không đọc được hồ sơ, và public IP nằm trong hồ sơ đó.

**Hệ quả:** tự đặt public IP vào card mạng trong hệ điều hành không làm máy có public IP. Phải gán qua AWS.

Nguồn: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-eni.html

**Câu 3** (Subnet, route table, Internet Gateway; Vì sao cần nó). Vì sao VPC cần Internet Gateway, trong khi EC2 đã có public IPv4?

**B.** Vì public IP chỉ là địa chỉ, còn phải có cửa ra và tuyến dẫn tới cửa đó

Cần đủ cả địa chỉ và đường đi. Máy có public IP nhưng nằm trong subnet không có tuyến tới Internet Gateway vẫn không liên lạc được với Internet qua đó. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html

**Câu 4** (VPC Peering, Transit Gateway; Vì sao cần nó). Vì sao Transit Gateway cho phép VPC A tới được C trong khi chuỗi peering A-B-C thì không?

**A.** Vì nó là bộ định tuyến, tự tra bảng để chuyển gói tin giữa các kết nối

Transit Gateway có route table riêng và chuyển gói tin theo IP đích. Peering chỉ là liên kết giữa hai VPC, không có vai trò định tuyến trung gian. Nguồn: https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html

**Câu 5** (Subnet, route table, Internet Gateway; Nó là gì). Internet Gateway là gì?

**C.** Thành phần gắn vào VPC để lưu lượng đi lại giữa VPC và Internet

Internet Gateway là cửa nối VPC với Internet, không lọc gói tin và không cache. Việc lọc là của Security Group và NACL. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html

**Câu 6** (CloudFront, Global Accelerator; Vì sao cần nó). Vì sao CloudFront làm giảm tải cho máy chủ gốc?

**C.** Vì nhiều yêu cầu được trả lời ngay từ cache ở điểm biên

Yêu cầu trúng cache không cần về origin. Tự thêm máy là việc của Auto Scaling. Nguồn: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html

**Câu 7** (Security Group, NACL; Nằm ở đâu trong kiến trúc). Gói tin từ Internet đi vào EC2. Nó gặp NACL và Security Group theo thứ tự nào?

**B.** NACL ở ranh giới subnet trước, rồi Security Group của máy

NACL canh ranh giới subnet, Security Group canh ngay tại tài nguyên. Chiều đi vào nên gặp lớp ngoài trước. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html

**Câu 8** (Route 53; Nó như thế nào). Trình duyệt mở một trang web dùng Route 53. Dữ liệu của trang có đi qua Route 53 không?

**A.** Không, Route 53 chỉ trả địa chỉ, sau đó trình duyệt gọi thẳng máy chủ

Route 53 chỉ tham gia ở bước phân giải tên. Vì vậy sau khi client đã có địa chỉ, Route 53 không can thiệp được vào kết nối đang diễn ra. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html

**Câu 9** (Site-to-Site VPN, Direct Connect; Nó như thế nào). Mỗi kết nối Site-to-Site VPN được cung cấp hai đường hầm (tunnel). Hai đường hầm đó để làm gì?

**C.** Để còn đường dùng khi một đường hầm gặp sự cố

Hai đường hầm phục vụ tính sẵn sàng cao. Muốn hưởng lợi thì thiết bị phía bạn phải cấu hình cả hai. Nguồn: https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html

**Câu 10** (Security Group, NACL; Vì sao cần nó). Đã có Security Group, vì sao vẫn có thể cần thêm NACL?

**B.** Để có lớp chặn ở mức subnet, phòng khi máy bị gắn sai Security Group

NACL là lớp phòng thủ bổ sung phủ cả subnet. Việc tự cho phản hồi đi qua lại chính là đặc điểm của Security Group. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html

**Câu 11** (CloudFront, Global Accelerator; Dùng khi nào). Trang tin tức nhiều ảnh, người đọc ở nhiều nước, phần lớn nội dung giống nhau cho mọi người. Chọn gì?

**D.** CloudFront

Nội dung dùng lại cho nhiều người nên cache ở điểm biên có lợi nhất. Global Accelerator không cache nên origin vẫn phải trả mọi lượt tải. Nguồn: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html

**Câu 12** (API Gateway; Nó là gì). Trong API Gateway, WebSocket API khác REST API ở điểm nào?

**A.** Giữ kết nối hai chiều, máy chủ chủ động gửi tin cho client được

WebSocket cho giao tiếp hai chiều có trạng thái. Trả lời từng yêu cầu độc lập, không trạng thái là đặc điểm của REST. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html

**Câu 13** (VPC Peering, Transit Gateway; Nằm ở đâu trong kiến trúc). Trong mô hình nhiều VPC, Transit Gateway đứng ở vị trí nào?

**D.** Ở trung tâm, mỗi VPC nối vào nó như nan hoa vào trục

Đây là mô hình trục và nan hoa. Transit Gateway là tài nguyên cấp Region, không nằm trong VPC nào. Nguồn: https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html

**Câu 14** (Site-to-Site VPN, Direct Connect; Dùng khi nào). Nhu cầu nào là lý do rõ nhất để chọn Direct Connect thay vì VPN qua Internet?

**A.** Truyền khối dữ liệu lớn thường xuyên, cần độ trễ ổn định

Direct Connect cho trải nghiệm mạng ổn định hơn vì không đi qua Internet. Nó không triển khai trong ngày, không mã hóa sẵn và không dành cho từng người dùng. Nguồn: https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html

**Câu 15** (VPC Endpoint, PrivateLink; Dùng khi nào). Công ty bạn bán dịch vụ cho hàng trăm khách, mỗi khách có VPC riêng, nhiều VPC trùng dải IP. Khách chỉ được gọi đúng dịch vụ đó. Cách nào hợp nhất?

**B.** Công bố dịch vụ qua PrivateLink, khách tạo endpoint

PrivateLink chỉ mở đúng dịch vụ và khách gọi qua IP trong VPC của chính họ, nên trùng dải IP không thành vấn đề. Peering không cho dải IP trùng nhau và mở cả đường mạng. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html

**Câu 16** (Security Group, NACL; Nó như thế nào). NACL có luật 100 cho phép mọi lưu lượng và luật 200 chặn IP 203.0.113.5. Gói tin inbound từ IP này sẽ ra sao?

**B.** Được qua, vì khớp luật 100 trước nên không xét luật 200

NACL xét từ số nhỏ và dừng ở luật khớp đầu tiên. Muốn chặn thì luật chặn phải có số nhỏ hơn luật cho phép. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html

**Câu 17** (Route 53; Dùng khi nào). Cần cho tên miền gốc congty.vn (không có www) trỏ tới CloudFront. Dùng bản ghi nào?

**A.** Alias

Đỉnh vùng không đặt được CNAME, còn Alias thì được. MX dành cho thư điện tử, TXT chứa văn bản. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html

**Câu 18** (Route 53; Nằm ở đâu trong kiến trúc). Người dùng mở https://shop.vn, hệ thống có Route 53, CloudFront và ALB. Route 53 tham gia ở bước nào?

**B.** Đầu tiên, trước khi trình duyệt mở kết nối tới CloudFront

Phải phân giải tên thành địa chỉ trước thì mới mở được kết nối. Chọn máy xử lý là việc của ALB. Nguồn: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html

**Câu 19** (API Gateway; Nằm ở đâu trong kiến trúc). Trong kiến trúc serverless điển hình, API Gateway đứng ở đâu?

**C.** Giữa ứng dụng khách và các hàm Lambda

API Gateway là cửa trước nhận yêu cầu của client rồi gọi Lambda. Lambda tự gọi cơ sở dữ liệu. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html

**Câu 20** (Security Group, NACL; Dùng khi nào). Nhóm máy ứng dụng tự co giãn, IP thay đổi liên tục. Muốn cơ sở dữ liệu chỉ nhận kết nối từ nhóm máy này thì làm thế nào?

**C.** Cho phép nguồn là Security Group của nhóm máy ứng dụng

Luật tham chiếu Security Group đi theo vai trò của máy nên không phụ thuộc IP. Danh sách IP sẽ lỗi thời ngay khi nhóm co giãn. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html

**Câu 21** (CloudFront, Global Accelerator; Nằm ở đâu trong kiến trúc). Thành phần nào có thể là endpoint đứng ngay phía sau một standard accelerator của Global Accelerator?

**D.** Application Load Balancer trong một Region

Endpoint của standard accelerator gồm ALB, NLB, EC2 hoặc Elastic IP. Nguồn: https://docs.aws.amazon.com/global-accelerator/latest/dg/introduction-how-it-works.html

**Câu 22** (NAT Gateway; Nó là gì). Điểm khác nhau cốt lõi giữa NAT Gateway và Internet Gateway là gì?

**D.** NAT Gateway cho nhiều máy không có public IP đi chung một địa chỉ ra ngoài

Internet Gateway dịch một-một cho máy có public IP và cho cả hai chiều. NAT Gateway gom nhiều máy riêng tư ra chung địa chỉ, và public NAT Gateway vẫn cần Internet Gateway để ra Internet. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 23** (VPC Endpoint, PrivateLink; Nằm ở đâu trong kiến trúc). Interface Endpoint nằm ở đâu?

**B.** Trong các subnet bạn chọn, mỗi nơi một card mạng

Bạn chọn subnet và AWS tạo card mạng của endpoint ở đó. Dạng tuyến trong route table là Gateway Endpoint. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html

**Câu 24** (Site-to-Site VPN, Direct Connect; Nó là gì). AWS Site-to-Site VPN là gì?

**A.** Kết nối IPsec mã hóa giữa mạng on-premises và AWS

Site-to-Site VPN nối cả mạng bằng đường hầm IPsec. Đường vật lý riêng là Direct Connect, cho từng người dùng là Client VPN. Nguồn: https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html

**Câu 25** (Subnet, route table, Internet Gateway; Nằm ở đâu trong kiến trúc). Internet Gateway gắn vào cấp nào trong kiến trúc?

**A.** Cấp VPC

Internet Gateway gắn vào VPC, rồi các route table của subnet trỏ tới nó. Subnet nào không có tuyến đó thì không dùng nó. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html

**Câu 26** (VPC Peering, Transit Gateway; Dùng khi nào). Trường hợp nào VPC Peering là lựa chọn hợp lý hơn Transit Gateway?

**C.** Hai VPC cố định cần trao đổi dữ liệu trực tiếp với nhau

Ít VPC và quan hệ đơn giản thì Peering gọn hơn. Các trường hợp còn lại cần một điểm trung tâm có định tuyến, và Peering không cho dùng ké VPN của VPC khác. Nguồn: https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html

**Câu 27** (Elastic Load Balancing; Nó là gì). Khác biệt cốt lõi giữa Application Load Balancer (ALB) và Network Load Balancer (NLB) là gì?

**A.** ALB hiểu nội dung HTTP, NLB làm việc ở mức kết nối TCP, UDP

ALB hoạt động ở lớp 7, NLB ở lớp 4. Cả hai đều dùng được cho nội bộ hoặc Internet và nhiều loại đích. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html

**Câu 28** (Elastic Load Balancing; Dùng khi nào). Máy chủ game dùng UDP cần cân bằng tải trong một Region. Chọn loại nào?

**C.** Network Load Balancer

NLB hỗ trợ TCP và UDP cho ứng dụng. ALB dành cho HTTP và HTTPS. Gateway Load Balancer dành cho thiết bị mạng ảo như tường lửa. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html

**Câu 29** (Elastic Load Balancing; Nằm ở đâu trong kiến trúc). Load balancer (ALB, NLB) hoạt động trong phạm vi nào?

**B.** Một Region, trải trên các Availability Zone được bật

ELB tạo node ở từng AZ được bật trong một Region. Phân phối giữa các Region cần Route 53 hoặc Global Accelerator. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

**Câu 30** (VPC Peering, Transit Gateway; Nó là gì). VPC Peering là gì?

**D.** Kết nối mạng giữa đúng hai VPC, dùng IP riêng để liên lạc

Peering là liên kết một-một giữa hai VPC. Bộ định tuyến trung tâm là Transit Gateway. Hai VPC vẫn độc lập sau khi peering. Nguồn: https://docs.aws.amazon.com/vpc/latest/peering/what-is-vpc-peering.html

**Câu 31** (VPC Endpoint, PrivateLink; Dùng khi nào). Máy chủ on-premises nối vào VPC qua Direct Connect, cần gọi S3 bằng IP riêng của VPC. Dùng gì?

**D.** Interface Endpoint cho S3

Interface Endpoint có IP riêng nên mạng on-premises định tuyến tới được. Gateway Endpoint không cho phép truy cập từ on-premises. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html

**Câu 32** (API Gateway; Vì sao cần nó). Vì sao đặt API Gateway trước nhiều dịch vụ nhỏ, thay vì để client gọi thẳng từng dịch vụ?

**C.** Để xử lý xác thực, giới hạn tốc độ và theo dõi ở một chỗ

API Gateway gom các việc chung ở cửa trước và che cấu trúc bên trong. Dịch vụ phía sau vẫn cần tự kiểm tra dữ liệu nghiệp vụ. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html

**Câu 33** (Route 53; Nó là gì). Amazon Route 53 là gì?

**B.** Dịch vụ DNS, kèm đăng ký tên miền và kiểm tra sức khỏe

Ba chức năng chính là đăng ký tên miền, định tuyến DNS và kiểm tra sức khỏe. "Route" ở đây là trả lời DNS, không phải chuyển gói tin. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html

**Câu 34** (VPC Endpoint, PrivateLink; Vì sao cần nó). Vì sao chọn PrivateLink thay vì VPC Peering khi chỉ cần cho đối tác gọi một API?

**C.** Vì đối tác chỉ tới được dịch vụ đó, không thấy phần còn lại của VPC

PrivateLink mở quyền ở mức dịch vụ. Peering hỗ trợ khác tài khoản và dùng IP riêng, nhưng nối ở mức mạng nên rộng hơn mức cần. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html

**Câu 35** (Elastic Load Balancing; Nó như thế nào). Một máy đích không vượt qua health check. Load balancer làm gì?

**D.** Ngừng gửi lưu lượng tới máy đó, gửi lại khi máy khỏe trở lại

Load balancer chỉ quyết định nơi gửi lưu lượng. Thay máy hỏng là việc của Auto Scaling. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

**Câu 36** (Site-to-Site VPN, Direct Connect; Nằm ở đâu trong kiến trúc). Trong Site-to-Site VPN, thành phần nào nằm ở phía AWS, là điểm cuối của đường hầm?

**B.** Virtual private gateway hoặc Transit Gateway

Phía AWS là virtual private gateway (gắn một VPC) hoặc Transit Gateway. Customer gateway device là thiết bị ở phía bạn. Nguồn: https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html

**Câu 37** (NAT Gateway; Nó như thế nào). Máy chủ trên Internet nhìn thấy địa chỉ nguồn nào khi máy trong private subnet gọi tới qua public NAT Gateway?

**B.** Elastic IP gắn với NAT Gateway

NAT Gateway đổi nguồn thành IP riêng của nó, sau đó Internet Gateway đổi tiếp thành Elastic IP gắn với NAT Gateway. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 38** (VPC Endpoint, PrivateLink; Nằm ở đâu trong kiến trúc). Với endpoint service do bạn tự cung cấp qua PrivateLink, thành phần nào đứng trước ứng dụng ở phía nhà cung cấp để nhận yêu cầu?

**C.** Load balancer

Khi tạo endpoint service, nhà cung cấp phải chỉ định load balancer. Nó nhận yêu cầu từ endpoint của khách rồi chuyển tới ứng dụng. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html

**Câu 39** (NAT Gateway; Vì sao cần nó). Với NAT Gateway loại zonal, vì sao nên tạo một cái ở mỗi Availability Zone đang dùng?

**B.** Để một AZ hỏng không làm các AZ khác mất đường ra Internet

NAT Gateway loại zonal nằm trong một AZ. Dùng chung một cái thì AZ đó hỏng là mọi nơi mất đường ra. Loại regional mới hơn tự mở rộng qua nhiều AZ. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html

**Câu 40** (Elastic Load Balancing; Dùng khi nào). Khi nào cần Gateway Load Balancer?

**D.** Khi muốn đưa lưu lượng qua một cụm tường lửa ảo có thể co giãn

Gateway Load Balancer dùng để triển khai và co giãn thiết bị ảo như tường lửa, hệ thống phát hiện xâm nhập. Chia theo tên miền là việc của ALB. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html

**Câu 41** (Elastic Load Balancing; Nằm ở đâu trong kiến trúc). Ứng dụng web ba lớp điển hình: máy ứng dụng ở private subnet, phục vụ người dùng Internet. Load balancer công khai đặt ở đâu?

**C.** Ở public subnet, đứng giữa người dùng và máy ứng dụng

Load balancer công khai cần public subnet để Internet tới được, còn máy ứng dụng ở phía sau vẫn riêng tư. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

**Câu 42** (Elastic Load Balancing; Vì sao cần nó). Vì sao đặt load balancer trước nhóm máy ứng dụng thay vì cho người dùng gọi thẳng từng máy?

**C.** Để có một điểm vào cố định, thêm bớt hay hỏng máy không ảnh hưởng người dùng

Load balancer là điểm tiếp xúc duy nhất với client, che đi sự thay đổi phía sau. Vẫn cần chạy nhiều AZ và load balancer không đồng bộ dữ liệu. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html

**Câu 43** (VPC Endpoint, PrivateLink; Nó như thế nào). Sau khi tạo Gateway Endpoint cho S3 và chọn route table, thay đổi nào xuất hiện?

**B.** Route table có thêm tuyến tới dải IP của S3 đi qua endpoint

Gateway Endpoint hoạt động bằng định tuyến: thêm một tuyến có đích là prefix list của dịch vụ. Card mạng là của Interface Endpoint. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html

**Câu 44** (Site-to-Site VPN, Direct Connect; Nằm ở đâu trong kiến trúc). Đường cáp của Direct Connect nối router của bạn với router của AWS tại đâu?

**B.** Tại một Direct Connect location

Hai đầu cáp gặp nhau ở Direct Connect location, địa điểm này gắn với một Region. Từ đó mới tạo virtual interface để vào VPC hoặc dịch vụ công cộng. Nguồn: https://docs.aws.amazon.com/directconnect/latest/UserGuide/Welcome.html

**Câu 45** (Route 53; Vì sao cần nó). Vì sao dùng tên miền qua DNS thay vì để ứng dụng khách ghi cứng IP của máy chủ?

**D.** Để đổi máy chủ phía sau mà không phải sửa ứng dụng khách

Tên miền là lớp trung gian ổn định che địa chỉ thật. DNS không mã hóa dữ liệu ứng dụng, và máy chủ vẫn cần IP. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html

**Câu 46** (Subnet, route table, Internet Gateway; Nó là gì). Mô tả nào đúng về subnet?

**C.** Một dải địa chỉ IP trong VPC, nằm trọn trong một Availability Zone

Subnet là một phần dải địa chỉ của VPC và chỉ thuộc một AZ. VPC mới là thứ trải trên cả Region. Các subnet cùng VPC định tuyến được tới nhau nhờ tuyến local. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html

**Câu 47** (Security Group, NACL; Nó như thế nào). Security Group cho phép inbound cổng 443, nhưng đã xóa hết luật outbound. Phản hồi cho người dùng gọi vào cổng 443 sẽ ra sao?

**B.** Vẫn được gửi đi, vì đó là phản hồi của kết nối đã cho phép

Security Group là stateful nên phản hồi của lưu lượng đã được phép tự đi ra, bất kể luật outbound. Mở dải cổng tạm là yêu cầu của NACL. (Câu hỏi chỉ xét tác động của Security Group.) Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html

**Câu 48** (Subnet, route table, Internet Gateway; Dùng khi nào). Thành phần nào nên đặt trong public subnet?

**C.** Load balancer nhận truy cập trực tiếp từ người dùng Internet

Chỉ thứ cần Internet kết nối thẳng tới mới cần public subnet. Máy chỉ cần gọi ra ngoài thì ở private subnet và đi qua NAT Gateway. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html

**Câu 49** (CloudFront, Global Accelerator; Nó như thế nào). Người dùng yêu cầu một ảnh chưa có trong cache của CloudFront. Điều gì xảy ra?

**A.** CloudFront lấy ảnh từ origin, trả cho người dùng và giữ lại bản sao

Khi trượt cache, CloudFront tự gọi về origin, vừa trả vừa lưu cho lần sau. Bạn không cần đẩy file lên từng điểm biên. Nguồn: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html

**Câu 50** (VPC Peering, Transit Gateway; Nằm ở đâu trong kiến trúc). VPC đã gắn vào Transit Gateway. Để máy trong một subnet gửi được gói tin tới VPC khác, tuyến trỏ tới Transit Gateway phải có ở đâu?

**B.** Trong route table của subnet chứa máy đó

Gắn kết nối chưa đủ, route table của subnet vẫn phải dẫn lưu lượng tới Transit Gateway. Security Group chỉ cho phép hoặc không, không chọn đường. Nguồn: https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html

**Câu 51** (Elastic Load Balancing; Nó là gì). Elastic Load Balancing là gì?

**C.** Dịch vụ nhận lưu lượng vào và chia tới các đích đang khỏe

Load balancer phân phối lưu lượng và theo dõi sức khỏe của đích. Tự tăng giảm số máy là Auto Scaling, thường đi kèm nhưng là dịch vụ khác. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

**Câu 52** (NAT Gateway; Nó là gì). Mô tả nào đúng về public NAT Gateway?

**D.** Dịch vụ dịch địa chỉ, giúp máy trong private subnet gọi ra Internet

NAT Gateway thay địa chỉ nguồn để máy riêng tư gọi ra ngoài. Nó không phân phối kết nối vào như load balancer. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 53** (NAT Gateway; Nằm ở đâu trong kiến trúc). Để máy riêng tư dùng NAT Gateway, tuyến 0.0.0.0/0 trỏ tới NAT Gateway phải nằm trong route table nào?

**D.** Route table của private subnet chứa máy đó

Tuyến phải nằm ở nơi gói tin xuất phát. Route table của subnet chứa NAT Gateway thì trỏ tới Internet Gateway. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 54** (VPC Peering, Transit Gateway; Nó là gì). Transit Gateway là gì?

**B.** Bộ định tuyến ảo cấp Region, làm trung tâm nối các VPC và mạng on-premises

Transit Gateway là trung tâm định tuyến. Ba mô tả còn lại lần lượt là Peering, NAT Gateway và Global Accelerator. Nguồn: https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html

**Câu 55** (API Gateway; Dùng khi nào). Nhu cầu nào là lý do rõ nhất để dùng API Gateway thay vì chỉ dùng ALB?

**D.** Cần cấp API key và giới hạn số lần gọi theo từng khách hàng

Quản lý API key và giới hạn theo từng client là tính năng của REST API trong API Gateway. Ba nhu cầu còn lại ALB làm được. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html

**Câu 56** (CloudFront, Global Accelerator; Dùng khi nào). Ứng dụng thoại dùng UDP, người dùng toàn cầu, đối tác yêu cầu khai báo sẵn IP cố định. Chọn gì?

**D.** Global Accelerator

Global Accelerator hỗ trợ TCP và UDP, có IP tĩnh. CloudFront phục vụ nội dung web, còn ALB dành cho HTTP và HTTPS trong một Region. Nguồn: https://aws.amazon.com/global-accelerator/faqs/

**Câu 57** (CloudFront, Global Accelerator; Vì sao cần nó). Global Accelerator không cache nội dung, vậy vì sao nó vẫn giúp ứng dụng nhanh và ổn định hơn?

**A.** Vì phần lớn quãng đường đi trên mạng AWS thay vì Internet công cộng

Lưu lượng vào mạng AWS từ điểm biên gần người dùng rồi đi trên mạng toàn cầu của AWS. Yêu cầu vẫn phải tới ứng dụng để xử lý. Nguồn: https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html

**Câu 58** (Route 53; Nó là gì). Private hosted zone là gì?

**D.** Vùng chứa bản ghi DNS chỉ có hiệu lực trong các VPC được gắn

Private hosted zone quyết định cách trả lời truy vấn DNS bên trong các VPC đã liên kết. Che thông tin chủ sở hữu là tính năng khác của đăng ký tên miền. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html

**Câu 59** (VPC Peering, Transit Gateway; Vì sao cần nó). Vì sao dùng Peering cho số lượng lớn VPC cần nối đầy đủ với nhau lại khó quản lý?

**A.** Vì mỗi cặp VPC cần một kết nối riêng, nên số kết nối tăng rất nhanh

Không bắc cầu nghĩa là phải nối từng cặp, n VPC cần n(n-1)/2 kết nối. AWS nêu rõ peering không phải điểm nghẽn, hỗ trợ khác tài khoản, và một VPC có thể có nhiều peering. Nguồn: https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html

**Câu 60** (CloudFront, Global Accelerator; Nó là gì). Amazon CloudFront là gì?

**D.** Mạng phân phối nội dung, phục vụ qua các điểm biên toàn cầu

CloudFront là CDN. Bản gốc nằm ở origin như S3. Tường lửa ứng dụng là AWS WAF, có thể gắn vào CloudFront. Nguồn: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html

**Câu 61** (VPC Peering, Transit Gateway; Nó như thế nào). Hai VPC đều dùng dải 10.0.0.0/16. Tạo VPC Peering giữa chúng thì điều gì xảy ra?

**D.** Không tạo được, vì dải địa chỉ bị trùng

Peering yêu cầu dải địa chỉ không chồng lấn, bất kể Region. AWS không tự đổi địa chỉ hộ. Nguồn: https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html

**Câu 62** (Subnet, route table, Internet Gateway; Dùng khi nào). Khi nào bạn cần tạo thêm một route table riêng thay vì dùng chung một bảng?

**A.** Khi có nhóm subnet cần đường đi khác với các subnet còn lại

Route table quyết định đường đi, nên tách bảng khi đường đi khác nhau, ví dụ public và private. Các subnet cùng VPC vốn đã liên lạc được nhờ tuyến local, còn mở cổng là việc của Security Group. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html

**Câu 63** (API Gateway; Vì sao cần nó). Vì sao nên giới hạn tốc độ gọi (throttling) tại API Gateway?

**C.** Để lượng gọi tăng đột biến không làm quá tải phần xử lý phía sau

Throttling chặn lượng gọi vượt mức ngay ở cửa trước. Nó không bảo đảm thứ tự và không thay việc xác thực. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html

**Câu 64** (VPC Endpoint, PrivateLink; Nó như thế nào). Bật private DNS cho Interface Endpoint của SQS. Ứng dụng trong VPC gọi tên miền mặc định của SQS thì điều gì xảy ra?

**B.** Tên miền phân giải ra IP riêng của endpoint, mã nguồn giữ nguyên

Private DNS khiến tên mặc định trỏ về IP riêng của endpoint trong VPC, nên ứng dụng không cần sửa. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html

**Câu 65** (Subnet, route table, Internet Gateway; Nó như thế nào). Một subnet không được gắn rõ với route table nào. Lưu lượng của nó được định tuyến ra sao?

**B.** Theo main route table của VPC

Main route table áp dụng cho mọi subnet không gắn rõ với bảng khác. Vì vậy thêm tuyến ra Internet vào main route table có thể vô tình biến nhiều subnet thành public. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html

**Câu 66** (Route 53; Vì sao cần nó). Vì sao cần gắn health check với định tuyến failover của Route 53?

**C.** Để Route 53 biết khi nào ngừng trả địa chỉ của máy chủ chính

Health check cung cấp tín hiệu để đổi câu trả lời DNS. Nó không sửa máy, không sao chép dữ liệu và không tác động tới kết nối đang mở. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html

**Câu 67** (API Gateway; Dùng khi nào). Bạn cần một API đơn giản gọi Lambda, không cần API key, request validation hay tích hợp WAF, và ưu tiên chi phí thấp. Chọn loại nào?

**C.** HTTP API

HTTP API có ít tính năng hơn với giá thấp hơn. REST API đáng chọn khi cần các tính năng vừa loại ra. WebSocket dành cho giao tiếp hai chiều. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html

**Câu 68** (Site-to-Site VPN, Direct Connect; Vì sao cần nó). Vì sao nhiều hệ thống dùng Direct Connect vẫn cấu hình thêm Site-to-Site VPN làm dự phòng?

**A.** Vì đường vật lý có thể đứt, còn VPN đi theo đường Internet độc lập

VPN là đường dự phòng chi phí thấp khi đường chính hỏng. Direct Connect truyền hai chiều và vào được VPC qua private virtual interface. Nguồn: https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_network_topology_ha_conn_private_networks.html

**Câu 69** (Subnet, route table, Internet Gateway; Vì sao cần nó). Vì sao nên đặt cơ sở dữ liệu trong private subnet, dù Security Group đã chặn truy cập từ ngoài?

**B.** Vì không có đường đi thẳng từ Internet, kể cả khi luật bị mở nhầm

Đây là phòng thủ nhiều lớp: lớp định tuyến vẫn bảo vệ khi lớp luật bị cấu hình sai. Private subnet không tự mã hóa và không nhanh hơn. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html

**Câu 70** (Security Group, NACL; Dùng khi nào). Cần chặn một địa chỉ IP cụ thể đang quét cổng các máy trong subnet. Giữa Security Group và NACL, dùng cái nào?

**C.** NACL, vì nó có luật chặn

Security Group chỉ có luật cho phép nên không thể loại riêng một IP khi cổng đang mở cho mọi người. NACL có luật chặn, nhưng không nhớ kết nối. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html

**Câu 71** (Security Group, NACL; Nằm ở đâu trong kiến trúc). Hai EC2 nằm trong cùng một subnet gọi nhau. Lớp nào kiểm soát lưu lượng này?

**A.** Chỉ Security Group, vì gói tin không ra khỏi subnet

NACL chỉ xét khi lưu lượng vào hoặc ra khỏi subnet. Security Group nằm ở từng tài nguyên nên vẫn áp dụng. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html

**Câu 72** (VPC Endpoint, PrivateLink; Nó là gì). Interface Endpoint thực chất là gì?

**A.** Card mạng có IP riêng trong subnet, đại diện cho dịch vụ

Interface Endpoint tạo card mạng trong subnet. Tuyến trong route table là cách làm của Gateway Endpoint. Dịch vụ vẫn chạy ở phía AWS. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/create-interface-endpoint.html

**Câu 73** (VPC Endpoint, PrivateLink; Vì sao cần nó). Vì sao dùng endpoint cho S3 khi máy riêng tư vẫn tới được S3 qua NAT Gateway?

**A.** Để không phụ thuộc đường ra Internet và bớt phí xử lý của NAT

Endpoint bỏ được sự phụ thuộc vào NAT và Internet Gateway. S3 vẫn nhận yêu cầu qua NAT, và quyền IAM vẫn cần như cũ. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html

**Câu 74** (API Gateway; Nó như thế nào). API Gateway cần gọi tới một ALB nội bộ nằm trong private subnet. Cách nào đúng?

**C.** Dùng private integration thông qua VPC link

VPC link cho API Gateway tới tài nguyên riêng tư mà không phải công khai chúng. NAT Gateway không nhận kết nối từ ngoài vào, còn API Gateway không nằm trong subnet của bạn. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-private.html

**Câu 75** (VPC Peering, Transit Gateway; Dùng khi nào). Trường hợp nào phù hợp với Transit Gateway?

**D.** Nhiều VPC và trung tâm dữ liệu cần nối qua một điểm quản lý chung

Transit Gateway là trung tâm nối VPC và on-premises. Ba nhu cầu còn lại thuộc về NAT Gateway, ALB và PrivateLink. Nguồn: https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html

**Câu 76** (NAT Gateway; Dùng khi nào). Nhu cầu nào phù hợp với public NAT Gateway?

**D.** Máy ứng dụng riêng tư cần tải bản vá từ kho phần mềm trên Internet

NAT Gateway dành cho chiều gọi ra. Chiều vào từ người dùng cần load balancer, văn phòng cần VPN, còn hai VPC dùng Peering. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 77** (Security Group, NACL; Nó là gì). Khi nói NACL là "stateless", điều đó có nghĩa là gì?

**D.** Nó không nhớ lưu lượng trước đó, nên xét riêng từng chiều

Stateless nói về việc không theo dõi lưu lượng đã qua. NACL có thứ tự luật rõ ràng, xét từ số nhỏ. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html

**Câu 78** (Route 53; Nằm ở đâu trong kiến trúc). Ứng dụng chạy ở hai Region, mỗi Region có một ALB. Route 53 có thể đứng ở vị trí nào?

**A.** Phía trên hai ALB, chọn Region để trả lời cho từng truy vấn

Route 53 chọn điểm đến ở mức DNS nên phù hợp để phân phối giữa các Region, ví dụ theo độ trễ hoặc failover. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html

**Câu 79** (NAT Gateway; Nó như thế nào). Một máy trên Internet chủ động mở kết nối tới địa chỉ của NAT Gateway để vào máy riêng tư phía sau. Kết quả là gì?

**C.** Không vào được, vì kết nối phải do phía trong khởi tạo

NAT Gateway chỉ cho phản hồi của kết nối do bên trong mở đi vào. Mở Security Group không thay đổi điều này. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 80** (API Gateway; Nó là gì). Amazon API Gateway là gì?

**A.** Dịch vụ tạo, công bố, bảo vệ và theo dõi API ở mọi quy mô

API Gateway là cửa trước của API. Chạy mã là Lambda, thường đứng sau API Gateway. Chữ "gateway" ở đây không liên quan tới định tuyến mạng như Transit Gateway hay NAT Gateway. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html

**Câu 81** (CloudFront, Global Accelerator; Nằm ở đâu trong kiến trúc). CloudFront đứng ở đâu trong một ứng dụng web dùng S3 chứa ảnh và ALB phục vụ API?

**C.** Giữa người dùng và các origin là S3 với ALB

CloudFront là lớp ngoài cùng nhận yêu cầu, rồi mới gọi về origin. Một distribution có thể có nhiều origin. Nó chạy ở điểm biên, không nằm trong VPC. Nguồn: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html

**Câu 82** (Site-to-Site VPN, Direct Connect; Nó như thế nào). Dữ liệu truyền qua Direct Connect có được mã hóa không?

**C.** Mặc định không, muốn mã hóa phải thêm MACsec hoặc VPN

Riêng tư không đồng nghĩa với mã hóa. AWS nêu rõ Direct Connect không mã hóa mặc định; có thể kết hợp VPN hoặc dùng MACsec ở nơi hỗ trợ. Nguồn: https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html

**Câu 83** (Site-to-Site VPN, Direct Connect; Dùng khi nào). Công ty cần nối văn phòng vào VPC ngay trong tuần này, lưu lượng ít và chấp nhận độ trễ dao động. Chọn gì?

**C.** Site-to-Site VPN

VPN chạy trên đường Internet có sẵn nên triển khai nhanh. Direct Connect cần lắp đặt đường vật lý. Hai lựa chọn còn lại không nối văn phòng vào VPC. Nguồn: https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html

**Câu 84** (Security Group, NACL; Nó là gì). Security Group là gì?

**D.** Tường lửa ảo gắn với tài nguyên, chỉ gồm các luật cho phép

Security Group gắn với tài nguyên (qua card mạng) và chỉ có luật cho phép. Tường lửa ở subnet có luật chặn là NACL, còn lọc nội dung HTTP là AWS WAF. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html

**Câu 85** (NAT Gateway; Vì sao cần nó). Vì sao dùng NAT Gateway thay vì gắn public IP cho từng máy ứng dụng?

**D.** Để các máy gọi ra ngoài được mà Internet không chủ động kết nối vào được

Lợi ích chính là giảm bề mặt tấn công: chỉ còn chiều đi ra. NAT Gateway không thay Security Group và không nhận yêu cầu từ ngoài vào. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html

**Câu 86** (Site-to-Site VPN, Direct Connect; Vì sao cần nó). Vì sao cần VPN hoặc Direct Connect, thay vì để máy on-premises gọi thẳng vào IP riêng của EC2?

**A.** Vì IP riêng của VPC không định tuyến được trên Internet công cộng

Mặc định máy trong VPC không liên lạc được với mạng on-premises qua IP riêng. Cần một kết nối đưa hai mạng riêng lại với nhau và tuyến đi qua kết nối đó. Nguồn: https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html

**Câu 87** (Elastic Load Balancing; Nó như thế nào). ALB nhận hai yêu cầu cùng tên miền: /api/don-hang và /hinh-anh/a.png. Nó có thể làm gì mà NLB không tự làm được?

**B.** Dựa vào đường dẫn để gửi tới hai nhóm đích khác nhau

Luật theo đường dẫn cần đọc được nội dung HTTP, tức lớp 7. Ba khả năng còn lại NLB cũng có. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html

**Câu 88** (NAT Gateway; Dùng khi nào). Máy trong private subnet chỉ cần gọi S3 cùng Region, không gọi gì khác ra ngoài. Lựa chọn nào hợp lý nhất?

**A.** Dùng Gateway Endpoint cho S3, không cần tới NAT Gateway

Gateway Endpoint đưa lưu lượng tới S3 mà không cần NAT hay Internet Gateway và không tính thêm phí. NAT Gateway chạy được nhưng tốn phí không cần thiết. S3 không có VPC để peering. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html

**Câu 89** (VPC Peering, Transit Gateway; Nó như thế nào). A peering với B, B peering với C. Máy ở A muốn gửi gói tin tới C thì sao?

**D.** Không tới được, vì peering không chuyển tiếp qua VPC thứ ba

Peering không có tính bắc cầu, và thêm tuyến ở B cũng không thay đổi được. Cần peering trực tiếp A-C hoặc dùng Transit Gateway. Nguồn: https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html

**Câu 90** (CloudFront, Global Accelerator; Nó là gì). AWS Global Accelerator là gì?

**B.** Dịch vụ cấp IP anycast cố định, đưa lưu lượng vào mạng AWS từ điểm biên

Global Accelerator cải thiện đường đi, không lưu nội dung và không tự nhân bản ứng dụng. Bạn phải tự triển khai ứng dụng ở các Region. Nguồn: https://docs.aws.amazon.com/global-accelerator/latest/dg/introduction-components.html

**Câu 91** (API Gateway; Nó như thế nào). Client gọi một API trên API Gateway, phần xử lý viết bằng Lambda. Trình tự nào đúng?

**D.** API Gateway nhận và kiểm tra yêu cầu, gọi Lambda, rồi trả kết quả

API Gateway đứng giữa client và phần xử lý, client không cần biết phía sau là gì. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html

**Câu 92** (Security Group, NACL; Vì sao cần nó). Vì sao khi tự viết NACL cho web server, người ta hay phải mở dải cổng tạm ở chiều outbound?

**D.** Vì phản hồi đi tới cổng tạm của client và không được tự cho qua

Client dùng cổng tạm làm cổng nguồn, nên gói phản hồi có đích là cổng đó. NACL không nhớ kết nối nên phải mở rõ ràng. Web server vẫn giữ cổng 443. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html

**Câu 93** (Site-to-Site VPN, Direct Connect; Nó là gì). AWS Direct Connect là gì?

**A.** Đường cáp vật lý nối mạng của bạn tới AWS, không qua nhà cung cấp Internet

Direct Connect là kết nối vật lý qua cáp quang tại Direct Connect location. Ba mô tả kia gần với VPN, Global Accelerator và Peering. Nguồn: https://docs.aws.amazon.com/directconnect/latest/UserGuide/Welcome.html

**Câu 94** (Route 53; Nó như thế nào). Bản ghi Alias trỏ tới một ALB. IP của ALB thay đổi thì sao?

**A.** Route 53 trả IP hiện tại của ALB, không cần sửa bản ghi

Alias liên kết với tài nguyên chứ không lưu IP cố định. Trả về một tên khác để client phân giải tiếp là cách của CNAME. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html

**Câu 95** (API Gateway; Nằm ở đâu trong kiến trúc). REST API loại edge-optimized đưa yêu cầu của client đi vào từ đâu?

**D.** Từ điểm hiện diện gần client của CloudFront

Loại edge-optimized thường đưa yêu cầu tới CloudFront POP gần nhất, hợp với client phân tán. Loại private mới được gọi qua Interface Endpoint trong VPC. Nguồn: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-endpoint-types.html

**Câu 96** (Elastic Load Balancing; Vì sao cần nó). Vì sao nên bật nhiều Availability Zone cho load balancer?

**A.** Để khi một AZ hỏng, lưu lượng vẫn tới được đích ở AZ khác

Nhiều AZ giúp chịu lỗi khi một AZ gặp sự cố. Load balancer hoạt động trong một Region, không thay được việc định tuyến giữa các Region. Nguồn: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html

**Câu 97** (Subnet, route table, Internet Gateway; Nằm ở đâu trong kiến trúc). Gói tin đi từ EC2 ra Internet. Route table tác động ở điểm nào?

**A.** Khi gói tin rời subnet, để chọn đích chuyển tiếp như Internet Gateway

Route table gắn với subnet và quyết định bước tiếp theo của gói tin theo địa chỉ đích. Cho vào máy hay không là việc của Security Group. Nguồn: https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html

**Câu 98** (VPC Endpoint, PrivateLink; Nó là gì). VPC Endpoint giải quyết việc gì?

**B.** Truy cập dịch vụ từ VPC mà không cần Internet Gateway hay NAT

Endpoint là lối đi riêng từ VPC tới dịch vụ. Nó không mở VPC ra Internet, không nối cả mạng và không cache dữ liệu. Nguồn: https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html

**Câu 99** (Route 53; Dùng khi nào). Muốn đưa phiên bản mới của ứng dụng ra cho khoảng 10% truy vấn trước. Chính sách định tuyến nào phù hợp?

**C.** Weighted

Weighted chia theo tỉ lệ bạn đặt. Failover là chính-phụ, Geolocation theo vị trí người dùng, Latency theo Region có độ trễ tốt nhất. Nguồn: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html

**Câu 100** (CloudFront, Global Accelerator; Nó như thế nào). Region chính của ứng dụng gặp sự cố. Với Global Accelerator đã khai báo hai Region, client cần làm gì?

**B.** Vẫn dùng IP cũ, lưu lượng được đưa sang endpoint còn khỏe

IP tĩnh không đổi, chỉ endpoint phía sau thay đổi theo sức khỏe. Nhờ vậy không phụ thuộc DNS cache ở client. Nguồn: https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html
