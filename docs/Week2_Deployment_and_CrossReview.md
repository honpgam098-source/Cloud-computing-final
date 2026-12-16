# Tuần 2 – Báo Cáo Triển Khai Ứng Dụng Flask trên ECS Fargate & Đối Chiếu Hai Tài Khoản Lab

> **Dự án:** `Cloud-computing-final` *(đổi tên chuẩn cuối kỳ thành `P<MaDeTai>_24110205_24110346`)*  
> **Đề tài:** Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)  
> **Phạm vi Tuần 2:** Đóng gói ứng dụng Flask ([app/app.py](../app/app.py), [app/Dockerfile](../app/Dockerfile)), đẩy image lên Amazon ECR, triển khai tầng ứng dụng Multi-AZ qua CloudFormation ([infrastructure/template.yaml](../infrastructure/template.yaml)) tái sử dụng hạ tầng Tuần 1, nghiệm thu kiểm thử và đối chiếu chéo giữa hai tài khoản AWS Academy Learner Lab.

---

## 1. Phân công công việc & Lý do điều chỉnh mô hình

### 1.1. Bảng phân công Tuần 2

| Thành viên | Tài khoản AWS Lab | Nhiệm vụ chính trong Tuần 2 | Trạng thái |
| --- | --- | --- | --- |
| **Thành viên 1:** Võ Thị Hồng Gấm (`24110205`) — *Infrastructure & Monitoring* | `0435-8699-1426` (`us-east-1`, `Owner=Vo Thi Hong Gam`) | Đẩy Flask image (`v1`/`latest`) lên ECR `043586991426`; cập nhật & triển khai Stack CloudFormation `ecs-fargate-week2` tái sử dụng VPC/Subnets/SGs/Cluster Tuần 1; kiểm thử Multi-AZ, `/health`, CloudWatch Logs, Failover; xóa Stack giữ ngân sách và lưu ảnh bằng chứng (`01`–`07`). | **Hoàn tất** (`DELETE_COMPLETE`) |
| **Thành viên 2:** Trần Ngọc Phương Thùy (`24110346`) — *Container & Automation* | `8517-2523-0142` (`us-east-1`, `Owner=TranNgocPhuongThuy`) | Build & push Flask image (`v1`, `v2`) lên ECR `851725230142` kèm kiểm tra `scanOnPush`; triển khai kiểm thử E2E bằng `infrastructure/template.yaml` trên tài khoản Lab cá nhân; đối chiếu kết quả và review chéo với TV1. | **Pending** *(chờ TV2 cập nhật)* |

### 1.2. Lý do chuyển sang mô hình chạy độc lập trên từng tài khoản Lab
Từ kết quả Review Tuần 1 của giảng viên và ràng buộc kỹ thuật của AWS Academy Learner Lab, nhóm thống nhất mỗi thành viên triển khai độc lập trên tài khoản Lab của mình vì 4 lý do sau:
1. **Góp ý từ Review Tuần 1:** Giảng viên yêu cầu tách bạch rõ Account ID cho từng tài nguyên và ảnh chụp bằng chứng khi hai thành viên dùng hai tài khoản Lab riêng biệt.
2. **Bắt buộc triển khai qua CloudFormation IaC:** Mọi tài nguyên tầng ứng dụng Tuần 2 (ALB, Target Group, Listener, Task Definition, ECS Service, LogGroup, Security Group Rule `:5000`) được tái lập thống nhất bằng cùng một template tham số hóa [infrastructure/template.yaml](../infrastructure/template.yaml).
3. **Giới hạn cross-account ECR trong Learner Lab:** Learner Lab chặn `iam:CreateRole` và không hỗ trợ cấp IAM/repository policy tùy biến để `LabRole` của tài khoản `0435-8699-1426` kéo image từ ECR của tài khoản `8517-2523-0142` (gây lỗi `CannotPullContainerError`). Vì vậy, tài khoản nào chạy CloudFormation Stack sử dụng ECR repository trên chính tài khoản đó.
4. **Đảm bảo Authorship Check cá nhân cuối kỳ:** Mỗi thành viên trực tiếp thực hành trọn vẹn quy trình container hóa, triển khai IaC, kiểm thử và đọc log trên Lab cá nhân để tự giải thích được trong buổi vấn đáp.

---

## 2. Kết quả triển khai & Kiểm thử của TV1 (`0435-8699-1426`)

### 2.1. Thông số triển khai đã xác minh

| Hạng mục | Giá trị thực tế trên tài khoản `0435-8699-1426` |
| --- | --- |
| **`ImageUri`** | `043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:v1` *(kèm tag `latest`, non-root `appuser`, `scanOnPush=true`)* |
| **`StackName`** | `ecs-fargate-week2` *(CloudFormation trạng thái lúc vận hành: `CREATE_COMPLETE`)* |
| **`EcsClusterName`** | `ecs-project-cluster` *(tái sử dụng từ Tuần 1)* |
| **`EcsServiceName`** | `ecs-fargate-week2-service` *(`FARGATE`, `DesiredCount=2`, `0.25 vCPU / 0.5 GB`, `AssignPublicIp=ENABLED`, `LabRole`)* |
| **`AlbDnsName`** | `ecs-fargate-week2-alb-1657880941.us-east-1.elb.amazonaws.com` *(HTTP `:80` → Target Group `ip` mode port `5000`)* |
| **`LogGroupName`** | `/ecs/ecs-project-app` *(CloudWatch Logs, `RetentionInDays=7`)* |
| **Security & Network** | Tái sử dụng `vpc-0660fe5fd4e6a5ff1`, 2 Public Subnets (`10.0.1.0/24`, `10.0.2.0/24`), `ecs-alb-sg` (`:80`), `ecs-task-sg` (bổ sung TCP `5000` chỉ nhận từ `ecs-alb-sg`) |

### 2.2. Tóm tắt kết quả 4 bài kiểm thử & Dọn dẹp cuối buổi

| Bài kiểm thử / Hạng mục | Kết quả nghiệm thu thực tế |
| --- | --- |
| **1. Multi-AZ Round-Robin (`us-east-1a` / `us-east-1b`)** | **Đạt:** Truy cập `http://ecs-fargate-week2-alb-1657880941.us-east-1.elb.amazonaws.com` trên trình duyệt và nhấn F5 (cùng `curl /?format=json`) ghi nhận **Hostname / Container ID**, **Container IP** (`10.0.1.x` ↔ `10.0.2.x`), **Availability Zone** (`us-east-1a` ↔ `us-east-1b`) và **Response Time (`ms`)** đổi luân phiên giữa 2 task. |
| **2. Health Check (`/health`)** | **Đạt:** ALB Target Group (cổng `5000`, path `/health`) ghi nhận **2/2 IP targets `Healthy`**; `curl /health` trả về HTTP `200` với payload JSON `{"status": "healthy", ...}`. |
| **3. CloudWatch Logs (`/ecs/ecs-project-app`)** | **Đạt:** Log Group `/ecs/ecs-project-app` tạo tự động theo Stack, ghi nhận đầy đủ log streams của 2 tasks và access log Gunicorn cho cả `/` lẫn `/health`. |
| **4. Failover tự phục hồi** | **Đạt:** Khi chủ động dừng 1 running task, ECS Service phát hiện số task thực tế nhỏ hơn `DesiredCount=2` và tự động khởi tạo task mới thay thế, khôi phục đủ `2/2` task khỏe trên 2 AZ. |
| **Dọn dẹp cuối buổi (Ngân sách Lab)** | **Hoàn tất (`DELETE_COMPLETE`):** Đã xóa Stack `ecs-fargate-week2` sau khi chụp đủ bằng chứng để ngắt chi phí ALB & Fargate theo giờ; giữ nguyên hạ tầng nền Tuần 1 với `ecs-project-cluster` ở trạng thái `Active` (`0` active services, `0` running tasks) và `0` Load Balancer đang chạy. |

### 2.3. Ánh xạ bằng chứng thực tế của TV1 (`evidence/week2/`)

| # | Tệp ảnh thực tế | Nội dung chứng minh trên ảnh |
| --- | --- | --- |
| 1 | `evidence/week2/01-ecr-build-push-scan.png` | Build image Flask non-root (`appuser`), push `v1`/`latest` lên ECR `043586991426` và kết quả `scanOnPush` |
| 2 | `evidence/week2/02-cfn-stack-create-complete.png` | CloudFormation Stack `ecs-fargate-week2` trạng thái `CREATE_COMPLETE` (Parameters & Outputs) |
| 3 | `evidence/week2/03-ecs-service-tasks-multiaz.png` | ECS Service `ecs-fargate-week2-service` (`2/2 Running`) phân bổ tại `us-east-1a` và `us-east-1b` |
| 4 | `evidence/week2/04-alb-targetgroup-healthy.png` | Target Group cổng `5000` (`/health`) ghi nhận 2/2 IP targets trạng thái `Healthy` |
| 5a | `evidence/week2/05a-browser-f5-az1.png` | Trình duyệt truy cập ALB DNS nhận phản hồi từ task thuộc **`us-east-1a`** |
| 5b | `evidence/week2/05b-browser-f5-az2.png` | Nhấn F5 trên trình duyệt thấy Hostname, Container IP và AZ chuyển sang **`us-east-1b`** |
| 5c | `evidence/week2/05c-cli-curl-endpoint-check.png` | Kiểm tra CLI `curl /health` (`200 OK`) và `curl /?format=json` luân phiên Multi-AZ |
| 6a | `evidence/week2/06a-cloudwatch-logs.png` | Log streams & access logs Gunicorn trong CloudWatch Logs `/ecs/ecs-project-app` |
| 6b | `evidence/week2/06b-ecs-failover-recovery.png` | Kết quả test Failover: stop 1 task, ECS Service tự động khởi tạo task thay thế về `2/2` |
| 7 | `evidence/week2/07-week2-cleanup-budget.png` | Stack `ecs-fargate-week2` xóa hoàn tất (`DELETE_COMPLETE`), `ecs-project-cluster` về `0` task & `0` ALB |

---

## 3. Kết quả triển khai độc lập của TV2 (`8517-2523-0142`)

> **Trạng thái:** `Pending` — Khung dưới đây dành cho Thành viên 2 (Trần Ngọc Phương Thùy) điền thông số thực tế sau khi build/push ECR (`v1`, `v2` + scan) và kiểm thử E2E trên tài khoản Lab `8517-2523-0142`.

### 3.1. Bảng thông số triển khai trên tài khoản `8517-2523-0142` (`Pending`)

| Hạng mục | Giá trị thực tế trên tài khoản `8517-2523-0142` | Trạng thái |
| --- | --- | --- |
| **`ImageUri` (`v1`, `v2`) & ECR Scan** | `851725230142.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:___` *(scan findings: `___`)* | `Pending` |
| **Hạ tầng nền TV2 (`VpcId`, `Subnets`, `SGs`)** | `VpcId=___`, `Subnet1=___`, `Subnet2=___`, `AlbSg=___`, `TaskSg=___` | `Pending` |
| **`StackName` & Trạng thái CloudFormation** | `StackName=___` (`CREATE_COMPLETE` → `DELETE_COMPLETE` sau cleanup) | `Pending` |
| **`EcsClusterName` & `EcsServiceName`** | `Cluster=___`, `Service=___` (`Desired=2`, `LabRoleArn=arn:aws:iam::851725230142:role/LabRole`) | `Pending` |
| **`AlbDnsName` & Kết quả `/health`** | `http://___` *(HTTP `200`, đổi Hostname/AZ khi F5)* | `Pending` |
| **`LogGroupName` & Failover / Cleanup** | `/ecs/ecs-project-app` *(Logs: `___` \| Failover: `___` \| Cleanup: `___`)* | `Pending` |

### 3.2. Danh sách bằng chứng của TV2 (`Pending`)

| # | Tệp ảnh dự kiến (`evidence/week2/`) | Nội dung xác minh | Trạng thái |
| --- | --- | --- | --- |
| 1 | `[Pending - điền tên ảnh ECR v1/v2 & scan]` | Build & push `v1`, `v2` lên ECR `851725230142` và kết quả `scanOnPush` | `Pending` |
| 2 | `[Pending - điền tên ảnh CFN Stack TV2]` | Triển khai `infrastructure/template.yaml` trên tài khoản `8517-2523-0142` (`CREATE_COMPLETE`) | `Pending` |
| 3 | `[Pending - điền tên ảnh E2E /health & F5]` | Truy cập ALB DNS kiểm tra `/`, `/health`, logs `/ecs/ecs-project-app` | `Pending` |
| 4 | `[Pending - điền tên ảnh cleanup TV2]` | Dọn dẹp Stack / scale service về `0` cuối buổi trên Lab `8517-2523-0142` | `Pending` |

---

## 4. Bảng đối chiếu tài nguyên & Review chéo giữa hai tài khoản Lab

### 4.1. Phân tách tài nguyên theo từng Account ID

| Thành phần kiến trúc | Account TV1 (`0435-8699-1426`) — Võ Thị Hồng Gấm | Account TV2 (`8517-2523-0142`) — Trần Ngọc Phương Thùy |
| --- | --- | --- |
| **Region & IAM Role** | `us-east-1` \| `arn:aws:iam::043586991426:role/LabRole` | `us-east-1` \| `arn:aws:iam::851725230142:role/LabRole` |
| **Tags quản trị** | `Project=ECS-Fargate-Advanced`, `Owner=Vo Thi Hong Gam` | `Project=ECS-Fargate-Advanced`, `Owner=TranNgocPhuongThuy` |
| **VPC & Subnets** | `vpc-0660fe5fd4e6a5ff1` (`10.0.0.0/16`), `subnet-028a9ee1e4d9d6fee` (`1a`), `subnet-0bbabd973a1fb6aed` (`1b`) — *Tuần 1* | `[Pending - ID VPC/Subnets Lab TV2]` |
| **IGW & Route Table** | `igw-00d54b49ededbf38e`, `rtb-06164a7978b9f0525` (`0.0.0.0/0 -> IGW`, không NAT) — *Tuần 1* | `[Pending - IGW/RT Lab TV2]` |
| **Security Groups** | `sg-068cb50bc215af22f` (`ecs-alb-sg`: `80`), `sg-0e56723b10d3f7971` (`ecs-task-sg`: `80` + rule `5000` từ stack) | `[Pending - SG IDs Lab TV2]` |
| **S3 Artifact Bucket** | *Không dùng ở Tuần 2* | `ecs-fargate-adv-artifacts-851725230142` *(Tuần 1)* |
| **Amazon ECR Repo** | `043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp` (`v1`, `latest`) | `851725230142.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp` (`Pending v1/v2`) |
| **ECS Cluster** | `ecs-project-cluster` *(Active, `0` service/task sau cleanup)* | `[Pending - Cluster Lab TV2]` |
| **CloudFormation Stack** | `ecs-fargate-week2` *(Đã test `CREATE_COMPLETE` & xóa `DELETE_COMPLETE`)* | `[Pending - Stack E2E Lab TV2]` |
| **ALB / Service / LogGroup** | `ecs-fargate-week2-alb-1657880941.us-east-1.elb.amazonaws.com`, `ecs-fargate-week2-service`, `/ecs/ecs-project-app` *(Đã dọn theo stack)* | `[Pending - ALB/Service/LogGroup Lab TV2]` |

### 4.2. Xác nhận Review chéo (Cross-Review)

| Hạng mục đối chiếu | Người thực hiện | Người kiểm tra chéo | Trạng thái & Ghi chú |
| --- | --- | --- | --- |
| Mã nguồn Flask ([app/app.py](../app/app.py)), [app/Dockerfile](../app/Dockerfile) (non-root `appuser`, port `5000`, Metadata v4) | TV1 & TV2 | TV1 & TV2 | TV1 đã build & chạy kiểm chứng thực tế trên ECS Fargate; chờ TV2 xác nhận bản `v1`/`v2` |
| CloudFormation IaC ([infrastructure/template.yaml](../infrastructure/template.yaml)) không tạo IAM Role/NAT, đủ tags & `Outputs` | TV1 (`0435-8699-1426`) | TV2 (`8517-2523-0142`) | TV1 đã nghiệm thu `CREATE_COMPLETE` → `DELETE_COMPLETE`; chờ TV2 đối chiếu trên Lab `8517-2523-0142` |
| Bằng chứng Tuần 2 của TV1 (`evidence/week2/01..07`) & Worklog Tuần 2 (`9.0h`) | TV1 (`24110205`) | TV2 (`24110346`) | Đủ 10 tệp ảnh chụp trên máy; chờ TV2 rà soát trước khi commit lên `main` |
| Bằng chứng Tuần 2 của TV2 (ECR `v1`/`v2` scan, E2E & cleanup trên `8517-2523-0142`) | TV2 (`24110346`) | TV1 (`24110205`) | `Pending` *(cập nhật sau khi TV2 hoàn tất)* |
