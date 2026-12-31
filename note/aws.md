# AWS Networking – Bảng tổng hợp thành phần mạng

> Hạn mức là giá trị mặc định, có thể thay đổi; kiểm tra lại ở Service Quotas khi thiết kế thật.

## 1. Nền tảng VPC

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **VPC** | Mạng ảo riêng, cô lập logic trong một Region | Chứa và cô lập tài nguyên, tự quản lý dải IP, định tuyến, bảo mật | Phạm vi Region, trải trên mọi AZ; CIDR IPv4 từ /16 đến /28; mặc định 5 CIDR/VPC (tăng tới 50); không sửa được CIDR chính, chỉ thêm CIDR phụ |
| **Subnet** | Dải IP con của VPC | Chia tầng mạng (public, private, isolated) | Nằm trọn trong 1 AZ; AWS giữ 5 IP mỗi subnet; là public khi route table có route tới IGW |
| **Route Table** | Tập luật định tuyến gắn với subnet hoặc gateway | Quyết định lưu lượng đi tới đích nào | Ưu tiên prefix dài nhất (longest prefix match); luôn có route `local`; mỗi subnet gắn 1 bảng, một bảng dùng được cho nhiều subnet |
| **ENI** | Card mạng ảo | Gắn IP, Security Group, MAC cho EC2, Lambda, endpoint… | Thuộc 1 AZ; gỡ và gắn sang instance khác cùng AZ được (trừ ENI chính), giữ nguyên IP và MAC |
| **ENA / EFA** | Card mạng hiệu năng cao cho EC2 | ENA: tăng băng thông, giảm độ trễ; EFA: thêm OS-bypass cho HPC/ML | OS-bypass của EFA không định tuyến được qua VPC khác; thường dùng cùng Cluster Placement Group |
| **Elastic IP** | IPv4 public tĩnh thuộc account | Giữ IP cố định, chuyển sang tài nguyên khác khi sự cố | Phạm vi Region; tính phí theo giờ như mọi IPv4 public, kể cả khi không dùng; hỗ trợ BYOIP |
| **Prefix List** | Nhóm CIDR có tên | Dùng chung trong Security Group và route table | Loại AWS-managed (S3, DynamoDB, CloudFront…) và customer-managed; chia sẻ qua RAM |
| **DHCP Option Set** | Bộ cấu hình DHCP của VPC | Cấp DNS server, domain name, NTP cho instance | Không sửa được, phải tạo bộ mới rồi gắn lại; mỗi VPC 1 bộ |
| **VPC IPAM** | Dịch vụ quản lý địa chỉ IP tập trung | Cấp phát, theo dõi CIDR, tránh trùng IP | Hoạt động đa Region, đa account qua Organizations |
| **VPC Sharing (RAM)** | Chia sẻ subnet cho account khác | Nhiều account dùng chung một VPC | Account sở hữu quản lý VPC, route table, NACL; account tham gia chỉ quản lý tài nguyên của mình; cùng Organization |

## 2. Ra vào Internet

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **Internet Gateway (IGW)** | Cổng nối VPC với Internet | Cho lưu lượng 2 chiều; NAT 1:1 giữa IP private và public | Mỗi VPC 1 IGW; tự co giãn, sẵn sàng cao; không tính phí riêng cho IGW |
| **NAT Gateway (zonal)** | Dịch vụ NAT do AWS quản lý | Cho subnet private đi ra ngoài, chặn kết nối khởi tạo từ ngoài | Theo AZ, nên đặt mỗi AZ một cái; 5 đến 100 Gbps; 55.000 kết nối đồng thời/đích cho mỗi IP; không gắn được Security Group; phí theo giờ và GB; có loại public và private |
| **NAT Gateway (regional)** | NAT Gateway phạm vi VPC, tự mở rộng qua các AZ | Dùng một NAT ID cho mọi AZ | Không cần public subnet; tự bám theo AZ có workload |
| **NAT Instance** | EC2 tự cấu hình làm NAT | Như NAT Gateway, thêm port forwarding, bastion | Phải tắt source/destination check; tự lo HA và vá lỗi; gắn được Security Group |
| **Egress-only IGW** | Cổng chỉ cho IPv6 đi ra | Cho IPv6 ra Internet, chặn kết nối từ ngoài vào | Chỉ IPv6; stateful; không NAT |

## 3. Bảo mật mạng

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **Security Group** | Tường lửa ảo mức ENI | Lọc lưu lượng vào/ra tài nguyên | Stateful; chỉ có Allow; tham chiếu được SG khác; mặc định 60 rule mỗi chiều, 5 SG/ENI |
| **Network ACL** | Tường lửa mức subnet | Lọc lưu lượng vào/ra subnet, chặn IP cụ thể | Stateless, phải mở ephemeral port chiều về; có Allow và Deny; xét theo số thứ tự nhỏ trước; mặc định 20 rule mỗi chiều |
| **AWS Network Firewall** | Tường lửa mạng được quản lý cho VPC | Lọc L3–L7, IPS/IDS, lọc domain | Rule tương thích Suricata; đặt endpoint ở subnet riêng từng AZ; định tuyến phải đối xứng |
| **AWS WAF** | Tường lửa ứng dụng web L7 | Chặn SQLi, XSS, bot, giới hạn tần suất request | Gắn vào CloudFront, ALB, API Gateway, AppSync, Cognito…; không gắn được vào NLB |
| **AWS Shield** | Dịch vụ chống DDoS | Standard chống L3/L4; Advanced thêm bảo vệ nâng cao và L7 (kết hợp WAF) | Standard miễn phí, tự bật; Advanced trả phí, có đội SRT và bảo vệ chi phí khi bị tấn công |
| **Firewall Manager** | Dịch vụ quản lý chính sách bảo mật tập trung | Áp WAF, Shield Advanced, SG, Network Firewall, DNS Firewall cho nhiều account | Cần AWS Organizations và AWS Config; tự áp cho tài nguyên mới |
| **Route 53 Resolver DNS Firewall** | Bộ lọc truy vấn DNS đi ra từ VPC | Chặn domain độc hại, chống rò rỉ dữ liệu qua DNS | Chỉ lọc truy vấn qua Resolver, không lọc theo IP |
| **VPC Block Public Access** | Công tắc chặn Internet cho VPC | Chặn lưu lượng qua IGW và Egress-only IGW | Áp theo account và Region; có chế độ hai chiều hoặc chỉ chiều vào; cho phép ngoại lệ theo VPC/subnet |
| **Verified Access** | Truy cập ứng dụng kiểu zero trust | Cho người dùng vào ứng dụng nội bộ không cần VPN | Xét danh tính và trạng thái thiết bị; policy viết bằng Cedar |

## 4. Kết nối VPC với VPC và dịch vụ

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **VPC Peering** | Kết nối riêng 1:1 giữa hai VPC | Định tuyến bằng IP private | Không bắc cầu (non-transitive); CIDR không được trùng; hỗ trợ khác Region, khác account; không phí theo giờ |
| **Transit Gateway (TGW)** | Router trung tâm theo mô hình hub-and-spoke | Nối nhiều VPC, VPN, Direct Connect | Phạm vi Region, nối Region khác bằng TGW peering; có bắc cầu; nhiều route table để phân đoạn; 5.000 attachment; tới 100 Gbps/AZ mỗi VPC attachment; ECMP với VPN dùng BGP; hỗ trợ multicast |
| **TGW Connect** | Attachment dùng GRE và BGP | Nối thiết bị SD-WAN với TGW | Tới 5 Gbps/Connect peer, 4 peer/attachment (20 Gbps) |
| **AWS Cloud WAN** | Mạng WAN toàn cầu được quản lý | Nối VPC, chi nhánh qua nhiều Region bằng một policy | Phân đoạn bằng segment; định tuyến liên Region động; hợp khi có nhiều Region |
| **Gateway Endpoint** | VPC endpoint dạng route | Truy cập S3, DynamoDB không qua Internet | Chỉ S3 và DynamoDB; miễn phí; không dùng được từ on-premises, peering hay TGW |
| **Interface Endpoint (PrivateLink)** | VPC endpoint dạng ENI có IP private | Truy cập dịch vụ AWS, SaaS, dịch vụ tự tạo | Gắn được SG; dùng được từ on-premises; 10 đến 100 Gbps/AZ; phí theo giờ và GB |
| **Endpoint Service** | Dịch vụ của bạn được công bố qua PrivateLink | Cho VPC/account khác dùng mà không mở cả mạng | Đứng sau NLB hoặc GWLB; một chiều từ consumer tới provider; CIDR trùng vẫn dùng được |
| **VPC Lattice** | Mạng tầng ứng dụng cho service-to-service | Kết nối, phân quyền, giám sát dịch vụ liên VPC/account | HTTP/HTTPS/gRPC và TCP; xác thực IAM; không cần peering/TGW; CIDR trùng vẫn dùng được |

## 5. Kết nối hybrid (on-premises)

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **Site-to-Site VPN** | Kết nối IPsec qua Internet | Nối on-premises với AWS | 2 tunnel mỗi kết nối; 1,25 Gbps/tunnel, loại large bandwidth tới 5 Gbps; định tuyến tĩnh hoặc BGP; dựng nhanh, độ trễ không ổn định |
| **Virtual Private Gateway (VGW)** | Cổng VPN/Direct Connect phía AWS | Nối 1 VPC với on-premises | Mỗi VPC 1 VGW; không hỗ trợ ECMP |
| **Customer Gateway (CGW)** | Tài nguyên mô tả thiết bị VPN phía khách hàng | Khai báo IP (hoặc certificate) và ASN | Thiết bị thật nằm ở on-premises |
| **Accelerated VPN** | Site-to-Site VPN đi qua Global Accelerator | Giảm độ trễ, tăng ổn định | Chỉ dùng với TGW, không dùng với VGW |
| **VPN CloudHub** | Nhiều chi nhánh VPN cùng một VGW | Cho các chi nhánh liên lạc với nhau | Dùng BGP; chi phí thấp; đi qua Internet |
| **AWS Client VPN** | VPN cho người dùng cuối | Truy cập từ xa vào VPC và on-premises | Dựa trên OpenVPN; xác thực bằng AD, SAML, certificate |
| **Direct Connect (DX)** | Đường truyền vật lý riêng tới AWS | Kết nối ổn định, băng thông lớn, giảm phí data transfer | Dedicated hoặc Hosted (qua partner); lắp đặt mất nhiều tuần; mặc định không mã hóa, cần thì dùng MACsec hoặc IPsec VPN; nên có đường dự phòng |
| **Virtual Interface (VIF)** | Kênh logic (VLAN) trên Direct Connect | Private VIF: vào VPC; Public VIF: dịch vụ public của AWS; Transit VIF: vào TGW | Dùng BGP; Private VIF nối VGW hoặc DXGW; Transit VIF phải qua DXGW |
| **Direct Connect Gateway (DXGW)** | Tài nguyên toàn cầu nối DX với nhiều VPC/TGW | Một đường DX tới nhiều Region, account | Tối đa 6 TGW/DXGW (cứng); không cho các VPC gắn vào nó liên lạc trực tiếp với nhau |
| **LAG** | Gộp nhiều đường DX thành một | Tăng băng thông | Dùng LACP; các đường phải cùng tốc độ, cùng thiết bị đầu cuối phía AWS, nên không thay cho dự phòng khác địa điểm |
| **DX SiteLink** | Tính năng của Direct Connect | Nối các site on-premises với nhau qua backbone AWS | Không đi qua Region; bật trên Private/Transit VIF |

## 6. DNS, phân phối nội dung và tăng tốc

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **Route 53** | Dịch vụ DNS có thẩm quyền | Đăng ký domain, phân giải tên, health check | Toàn cầu; SLA 100%; routing policy: simple, weighted, latency, failover, geolocation, geoproximity, multivalue, IP-based; Alias trỏ được từ zone apex |
| **Private Hosted Zone** | Vùng DNS nội bộ | Phân giải tên trong các VPC được gắn | VPC phải bật `enableDnsSupport` và `enableDnsHostnames`; gắn được VPC khác account |
| **Route 53 Resolver** | DNS resolver có sẵn trong VPC | Phân giải tên nội bộ và Internet | Ở địa chỉ VPC CIDR + 2 và 169.254.169.253; giới hạn 1.024 gói/giây mỗi ENI |
| **Resolver Endpoint** | ENI nối DNS giữa VPC và on-premises | Inbound: on-premises hỏi AWS; Outbound: VPC hỏi on-premises | Outbound cần forwarding rule, chia sẻ rule qua RAM; đi qua VPN hoặc DX |
| **CloudFront** | Mạng phân phối nội dung (CDN) | Cache và phân phối nội dung HTTP/HTTPS gần người dùng | Chạy tại edge toàn cầu; OAC khóa truy cập S3; signed URL/cookie; tích hợp WAF, Shield; certificate ACM phải ở us-east-1 |
| **CloudFront Functions / Lambda@Edge** | Mã chạy tại CloudFront | Sửa header, viết lại URL, xác thực, đổi origin | Functions: JavaScript, dưới 1 ms, chỉ viewer event; Lambda@Edge: Node.js/Python, tới 30 giây, cả viewer và origin event |
| **Global Accelerator** | Dịch vụ đưa lưu lượng vào backbone AWS | Tăng tốc và failover nhanh giữa các Region | 2 IP anycast tĩnh; TCP/UDP; không cache; đích là ALB, NLB, EC2, Elastic IP |
| **S3 Transfer Acceleration** | Upload/download S3 qua edge | Tăng tốc truyền file từ xa | Bật theo bucket; tên bucket không có dấu chấm; tính phí thêm |
| **Local Zones / Wavelength / Outposts** | Hạ tầng AWS mở rộng gần người dùng | Giảm độ trễ, giữ dữ liệu tại chỗ | Local Zones: gần thành phố lớn; Wavelength: trong mạng 5G, dùng Carrier Gateway; Outposts: đặt tại on-premises; đều mở rộng VPC bằng subnet |

## 7. Cân bằng tải và cổng API

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **Application Load Balancer (ALB)** | Load balancer L7 | Định tuyến theo host, path, header, query | HTTP/HTTPS/gRPC/WebSocket; đích là EC2, IP, Lambda; không có IP tĩnh; tích hợp WAF, Cognito/OIDC |
| **Network Load Balancer (NLB)** | Load balancer L4 | Phân phối TCP/UDP/TLS/QUIC độ trễ rất thấp | IP tĩnh mỗi AZ, gắn được Elastic IP; hàng triệu request/giây; giữ được IP nguồn; đích có thể là ALB |
| **Gateway Load Balancer (GWLB)** | Load balancer L3 cho thiết bị bảo mật ảo | Đưa lưu lượng qua cụm firewall, IDS/IPS bên thứ ba | GENEVE cổng 6081; trong suốt với nguồn và đích; dùng qua GWLB Endpoint trong route table |
| **Classic Load Balancer (CLB)** | Load balancer thế hệ cũ L4/L7 | Cân bằng tải cơ bản | Không nên dùng cho hệ thống mới |
| **Target Group** | Nhóm đích của ALB/NLB/GWLB | Nhận lưu lượng, kiểm tra sức khỏe đích | Loại đích: instance, IP, Lambda, ALB (tùy load balancer); hỗ trợ sticky session, deregistration delay |
| **API Gateway** | Dịch vụ quản lý API | Công bố, xác thực, giới hạn tần suất, giám sát API | REST, HTTP, WebSocket; endpoint edge-optimized, regional, private (REST); vào tài nguyên private qua VPC Link |

## 8. Giám sát và xử lý sự cố

| Thành phần | Khái niệm | Chức năng | Đặc tính |
|---|---|---|---|
| **VPC Flow Logs** | Nhật ký metadata lưu lượng IP | Điều tra kết nối, ACCEPT/REJECT | Mức VPC, subnet, ENI (có cả cho TGW); lưu ở CloudWatch Logs, S3, Firehose; không chứa nội dung gói tin, không phải thời gian thực |
| **Traffic Mirroring** | Sao chép gói tin từ ENI | Phân tích sâu nội dung, IDS, điều tra | Có cả payload; đích là ENI, NLB, GWLB Endpoint; lọc được lưu lượng |
| **Reachability Analyzer** | Công cụ phân tích đường đi theo cấu hình | Tìm điểm chặn giữa nguồn và đích | Không gửi gói tin thật; phí theo lần phân tích |
| **Network Access Analyzer** | Công cụ kiểm tra khả năng truy cập mạng | Phát hiện đường truy cập ngoài ý muốn | So cấu hình với phạm vi truy cập đã định; phục vụ tuân thủ |
| **Network Manager** | Bảng điều khiển mạng toàn cầu | Xem topology, sự kiện của TGW, Cloud WAN, DX, VPN | Quản lý nhiều Region, account và on-premises |
| **CloudWatch Network Monitoring** | Nhóm công cụ đo hiệu năng mạng | Internet Monitor: Internet tới AWS; Network Synthetic Monitor: AWS tới on-premises; Network Flow Monitor: giữa các workload | Đo độ trễ và mất gói; Flow Monitor cần cài agent |
| **Resolver Query Logs** | Nhật ký truy vấn DNS từ VPC | Điều tra DNS, phát hiện domain bất thường | Lưu ở CloudWatch Logs, S3, Firehose; chia sẻ cấu hình qua RAM |

## Phân biệt nhanh

| Cần gì | Chọn |
|---|---|
| Nối vài VPC, chi phí thấp | VPC Peering |
| Nối nhiều VPC và on-premises, cần bắc cầu | Transit Gateway |
| Chỉ mở một dịch vụ, hoặc CIDR bị trùng | PrivateLink / VPC Lattice |
| S3, DynamoDB từ subnet private, miễn phí | Gateway Endpoint |
| Kết nối on-premises nhanh, rẻ | Site-to-Site VPN |
| Kết nối on-premises ổn định, băng thông lớn | Direct Connect (dự phòng bằng VPN) |
| Tăng tốc nội dung HTTP có cache | CloudFront |
| Tăng tốc TCP/UDP, cần IP tĩnh | Global Accelerator |
| Chặn một IP cụ thể ở mức subnet | Network ACL |
