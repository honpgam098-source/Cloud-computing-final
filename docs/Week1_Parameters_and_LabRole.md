# Tuần 1 – Bảng Tham Số Mạng Chung & Checklist Quyền AWS Learner Lab (`LabRole`)

## 1. Bảng tham số mạng & triển khai thống nhất

| Nhóm tham số | Tham số | Giá trị mặc định / Quy ước | Ghi chú |
| --- | --- | --- | --- |
| **Định danh & Tag** | Region | `us-east-1` | Giới hạn Learner Lab (`us-east-1` hoặc `us-west-2`) |
| | `ProjectTag` | `ECS-Fargate-Advanced` | Gắn cho mọi tài nguyên hỗ trợ tag |
| | `OwnerTag` | `VoThiHongGam` / `TranNgocPhuongThuy` | Dùng tên thành viên sở hữu Lab khi chạy riêng |
| **Mạng (VPC & Subnet)** | `VpcCidr` | `10.0.0.0/16` | Bật `EnableDnsSupport` & `EnableDnsHostnames` |
| | `PublicSubnet1` | `10.0.0.0/24` (`us-east-1a`) | `MapPublicIpOnLaunch: true`, route `0.0.0.0/0 -> IGW` |
| | `PublicSubnet2` | `10.0.1.0/24` (`us-east-1b`) | `MapPublicIpOnLaunch: true`, route `0.0.0.0/0 -> IGW` |
| | NAT Gateway | **Không sử dụng** | Tiết kiệm ngân sách Learner Lab; Fargate task dùng `AssignPublicIp: ENABLED` để kéo image từ ECR & gửi log CloudWatch |
| **Security Groups** | `ALBSecurityGroup` | Inbound: TCP `80` từ `0.0.0.0/0` | Cho phép người dùng / Locust truy cập ALB |
| | `ECSTaskSecurityGroup` | Inbound: TCP `5000` **chỉ từ `ALBSecurityGroup`** | Least-privilege: chặn truy cập trực tiếp từ Internet vào container |
| **ALB & Target Group** | `TargetType` | `ip` | Bắt buộc cho ECS Fargate `awsvpc` |
| | `HealthCheckPath` | `/health` (Flask) / `/` (Week 1 nginx test) | HTTP `200`, interval `30s`, healthy `2`, unhealthy `3` |
| **ECS Fargate & Container** | `ImageUri` | `<AccountID>.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:v1` | Tuần 1 có thể test nhanh với `public.ecr.aws/nginx/nginx:alpine` |
| | `ContainerPort` | `5000` (Flask) / `80` (nginx test) | Non-root user `appuser` lắng nghe port `5000` |
| | `TaskCpu` | `256` (0.25 vCPU) | Có thể thử `512` hoặc `1024` khi so sánh chi phí Tuần 4 |
| | `TaskMemory` | `512` (512 MiB) | Khớp bảng CPU/RAM hợp lệ của AWS Fargate |
| | `DesiredCount` | `2` (chạy) / `0` (tạm dừng cuối buổi) | 2 task phân bổ đều trên 2 AZ (`us-east-1a`, `us-east-1b`) |
| **IAM Role** | `ExecutionRoleArn` & `TaskRoleArn` | `arn:aws:iam::<AccountID>:role/LabRole` | Dùng chung `LabRole` có sẵn của Learner Lab |
| **Giám sát & Cảnh báo** | `AlertTopic` | `<StackName>-alerts` (SNS) | Đăng ký email nhận cảnh báo qua `AlertEmail` |
| | Ngưỡng Alarm | `HealthyHostCount < 2`, `ALB 5XX >= 5`, `CPU >= 75%`, `Memory >= 80%`, `ImageSizeMB >= 250` | Chụp bằng chứng khi alarm chuyển trạng thái `ALARM` ở Tuần 4 |

---

## 2. Checklist kiểm tra quyền AWS Academy Learner Lab & `LabRole`

### A. Các giới hạn cứng của Learner Lab (bắt buộc tuân thủ)
- [ ] **Region:** Chỉ triển khai tại `us-east-1` (hoặc `us-west-2`).
- [ ] **IAM:** Tuyệt đối **không** chạy lệnh tạo IAM User, Group, hoặc Role mới (`iam:CreateRole`, `iam:CreateUser` bị chặn). Chỉ sử dụng `LabRole` (và `LabInstanceProfile` nếu dùng EC2 build Docker).
- [ ] **Compute:** Nếu dùng EC2 phụ trợ để build Docker/chạy Locust, chỉ dùng instance từ `nano` đến `large`, On-Demand; tổng số instance đang chạy trong Region `< 9` và `<= 32 vCPU` (**20+ instance = khóa tài khoản**).
- [ ] **Storage:** EBS `<= 100 GB`, loại `gp2`/`gp3`/`sc1`/`standard` (không dùng Provisioned IOPS).
- [ ] **Ngân sách & Bảo mật:** Luôn scale ECS service về `0` và xóa ALB/stack khi kết thúc buổi học dài ngày; tuyệt đối không commit credentials hay `labsuser.pem` lên Git.

### B. Checklist kiểm chứng thực tế trên Lab (Tuần 1)
- [ ] **Thành viên 1 (`24110205`):**
  - [ ] Xác nhận tạo/xem được VPC, Subnet, Internet Gateway, Route Table, Security Group.
  - [ ] Xác nhận tạo được Application Load Balancer & Target Group (`ip`).
  - [ ] Xác nhận tạo được ECS Cluster, Task Definition và chọn được `LabRole` cho cả `Task execution role` và `Task role`.
  - [ ] Xác nhận tạo được CloudWatch Log Group, CloudWatch Alarm, CloudWatch Dashboard và SNS Topic + Email Subscription.
  - [ ] Ghi lại các dịch vụ/thao tác bị chặn (nếu có, kèm bằng chứng ảnh chụp vào `evidence/week1/`).
- [ ] **Thành viên 2 (`24110346`):**
  - [ ] Xác nhận truy cập được AWS CloudShell (hoặc EC2 với `LabInstanceProfile`) để build/push Docker.
  - [ ] Xác nhận tạo được Amazon ECR repository (bật `scanOnPush=true`) và Amazon S3 bucket.
  - [ ] Xác nhận CloudFormation deploy được stack với `LabRole`.
  - [ ] Xác nhận CodeBuild (và CodePipeline nếu dùng) sử dụng được `LabRole` để build image, đẩy lên ECR, gọi `cloudwatch:PutMetricData` và `ecs:UpdateService`.
  - [ ] Ghi lại các dịch vụ/thao tác bị chặn (nếu có, kèm bằng chứng ảnh chụp vào `evidence/week1/`).

### C. Lệnh CLI kiểm tra nhanh quyền & tài khoản (chạy trên CloudShell)
```bash
# Kiểm tra Account ID và ARN hiện tại
aws sts get-caller-identity

# Kiểm tra sự tồn tại của LabRole
aws iam get-role --role-name LabRole --query "Role.[RoleName,Arn]" --output table

# Kiểm tra Region đang cấu hình
aws configure get region
```
