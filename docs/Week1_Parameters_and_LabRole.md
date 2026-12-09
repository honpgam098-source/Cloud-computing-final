# Tuần 1 – Bảng Tham Số Mạng Chung & Checklist Quyền AWS Learner Lab (`LabRole`)

> **Dự án:** `PXXX_24110205_24110346` — Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)  
> **Mục đích:** Lưu trữ toàn bộ thông số hạ tầng nền tảng Tuần 1 đã xác minh trên AWS Academy Learner Lab để Thành viên 2 (Container & Tự động hóa) và CloudFormation template Tuần 2/Tuần 3 tham chiếu trực tiếp.

---

## 1. Environment & Governance

| Parameter | Verified Value | Notes |
| --- | --- | --- |
| **AWS Account ID** | `0435-8699-1426` (`043586991426`) | AWS Academy Learner Lab account (Member 1) |
| **AWS Region** | `us-east-1` (US East - N. Virginia) | Tuân thủ giới hạn vùng của Learner Lab (`us-east-1` / `us-west-2`) |
| **Mandatory Tag — `Project`** | `ECS-Fargate-Advanced` | Gắn đồng bộ cho toàn bộ tài nguyên |
| **Mandatory Tag — `Owner`** | `Vo Thi Hong Gam` | Chủ sở hữu hạ tầng Tuần 1 |
| **Cost Control Note** | **Không dùng NAT Gateway** (kiến trúc 2 Public Subnets + IGW) | Tiết kiệm chi phí giờ chạy & data processing của NAT Gateway. Các tài nguyên smoke test nginx Tuần 1 (`nginx-test-service`, `ecs-test-alb`, `ecs-test-tg`) đã được scale về `0` và xóa sạch sau khi kiểm thử ([07-cleanup-ecs-zero.png](../evidence/week1/07-cleanup-ecs-zero.png)). |

---

## 2. IAM Role (AWS Academy Learner Lab)

| Attribute | Verified Value | Notes |
| --- | --- | --- |
| **Role Name** | `LabRole` | Role dựng sẵn trong AWS Academy Learner Lab |
| **Role ARN** | `arn:aws:iam::043586991426:role/LabRole` | Truyền trực tiếp qua tham số `LabRoleArn` của `infrastructure/template.yaml` |
| **Usage** | **ECS Task Execution Role** & **ECS Task Role** | Learner Lab chặn quyền tạo mới IAM User/Group/Role (`iam:CreateRole`, `iam:CreateUser`), bắt buộc tái sử dụng `LabRole`. |

---

## 3. Networking & VPC Resources

| Resource Type | Resource Name (`Name` tag) | Resource ID | CIDR / Target | Availability Zone / Scope | Status / Notes |
| --- | --- | --- | --- | --- | --- |
| **VPC** | `ecs-project-vpc` | `vpc-0660fe5fd4e6a5ff1` | `10.0.0.0/16` | Region `us-east-1` | Active; DNS support & hostnames enabled |
| **Public Subnet 1a** | `ecs-public-subnet-1a` | `subnet-028a9ee1e4d9d6fee` | `10.0.1.0/24` | `us-east-1a` | Auto-assign Public IPv4: `Enabled` |
| **Public Subnet 1b** | `ecs-public-subnet-1b` | `subnet-0bbabd973a1fb6aed` | `10.0.2.0/24` | `us-east-1b` | Auto-assign Public IPv4: `Enabled` |
| **Internet Gateway** | `ecs-project-igw` | `igw-00d54b49ededbf38e` | Attached to `vpc-0660fe5fd4e6a5ff1` | VPC-wide | Cung cấp kết nối Internet cho ALB và Fargate tasks |
| **Public Route Table** | `ecs-public-rt` | `rtb-06164a7978b9f0525` | `0.0.0.0/0` → `igw-00d54b49ededbf38e` | Associated with `subnet-028a9ee1e4d9d6fee` & `subnet-0bbabd973a1fb6aed` | Route mặc định ra Internet qua IGW |

---

## 4. Security Groups

| Security Group Name | Security Group ID | VPC ID | Inbound Rules | Outbound Rules | Security Principle |
| --- | --- | --- | --- | --- | --- |
| `ecs-alb-sg` | `sg-068cb50bc215af22f` | `vpc-0660fe5fd4e6a5ff1` | `HTTP (TCP 80)` from `0.0.0.0/0` | All traffic (`0.0.0.0/0`) | Nhận HTTP traffic từ Internet vào Application Load Balancer |
| `ecs-task-sg` | `sg-0e56723b10d3f7971` | `vpc-0660fe5fd4e6a5ff1` | `HTTP (TCP 80)` restricted to source `sg-068cb50bc215af22f` (`ecs-alb-sg`) | All traffic (`0.0.0.0/0`) | Least-privilege: chặn truy cập trực tiếp từ Internet vào ECS Tasks (khi chuyển sang Flask app Tuần 2 dùng `ContainerPort=5000`, mở TCP `5000` chỉ từ `ecs-alb-sg`) |

---

## 5. Compute (ECS Cluster) & Smoke-Test Alignment

| Parameter | Verified Value | Notes |
| --- | --- | --- |
| **ECS Cluster Name** | `ecs-project-cluster` | Cluster nền tảng Multi-AZ trên `us-east-1` |
| **Capacity Provider** | AWS Fargate (`FARGATE` / `FARGATE_SPOT`) | Serverless container compute, không quản lý EC2 host |
| **Current State** | `Active` (`0 active services`, `0 running tasks`) | Service smoke test (`nginx-test-service`), ALB (`ecs-test-alb`), và Target Group (`ecs-test-tg`) đã dọn dẹp sau kiểm thử |
| **Week 2 CloudFormation Overrides** | `LabRoleArn=arn:aws:iam::043586991426:role/LabRole`, `VpcCidr=10.0.0.0/16`, `TaskCpu=256`, `TaskMemory=512`, `DesiredCount=2`, `ContainerPort=5000`, `HealthCheckPath=/health` | Dùng cho triển khai tự động hóa trong `infrastructure/template.yaml` |

---

## 6. Evidence Checklist Reference (`evidence/week1/`)

| # | Screenshot File | Verification Scope |
| --- | --- | --- |
| 1 | `evidence/week1/01-iam-labrole.png` | Xác nhận Account ID `0435-8699-1426`, Region `us-east-1`, IAM `LabRole` (`arn:aws:iam::043586991426:role/LabRole`) tồn tại và dùng được cho ECS. |
| 2 | `evidence/week1/02-vpc-subnets.png` | Xác nhận VPC `ecs-project-vpc` (`vpc-0660fe5fd4e6a5ff1`, `10.0.0.0/16`) và 2 Public Subnets `ecs-public-subnet-1a` (`10.0.1.0/24`, `us-east-1a`), `ecs-public-subnet-1b` (`10.0.2.0/24`, `us-east-1b`) đã bật Auto-assign Public IPv4. |
| 3 | `evidence/week1/03-route-table.png` | Xác nhận `ecs-public-rt` (`rtb-06164a7978b9f0525`) định tuyến `0.0.0.0/0` qua `ecs-project-igw` (`igw-00d54b49ededbf38e`) và đã gắn cả 2 public subnets. |
| 4 | `evidence/week1/04-security-groups.png` | Xác nhận rule least-privilege trên `ecs-alb-sg` (`sg-068cb50bc215af22f`) và `ecs-task-sg` (`sg-0e56723b10d3f7971` chỉ nhận TCP 80 từ `sg-068cb50bc215af22f`). |
| 5 | `evidence/week1/05-ecs-tasks-running.png` | Xác nhận smoke test `nginx-test-service` chạy thành công trên `ecs-project-cluster` (Fargate Multi-AZ) trước khi dọn dẹp. |
| 6 | `evidence/week1/06-alb-nginx-browser.png` | Xác nhận truy cập thành công trang nginx qua DNS của `ecs-test-alb` (`ecs-test-tg`). |
| 7 | `evidence/week1/07-cleanup-ecs-zero.png` | Bằng chứng tối ưu chi phí cuối buổi Tuần 1: `ecs-project-cluster` ở trạng thái `Active` với `0 active services`, `0 running tasks`; `ecs-test-alb` và `ecs-test-tg` đã xóa. |

---

## 7. Checklist kiểm tra quyền AWS Learner Lab & Lệnh CLI

### A. Các giới hạn cứng của Learner Lab (bắt buộc tuân thủ)
- [x] **Region:** Triển khai tại `us-east-1`.
- [x] **IAM:** Không tạo IAM User, Group, hoặc Role mới; sử dụng `arn:aws:iam::043586991426:role/LabRole`.
- [x] **Compute:** Không dùng EC2 dư thừa; nếu dùng EC2 phụ trợ chỉ chọn `nano` → `large`, On-Demand, tối đa 9 instances / 32 vCPU trong Region.
- [x] **Storage:** EBS ≤ 100 GB (`gp2`/`gp3`/`sc1`/`standard`), không dùng Provisioned IOPS.
- [x] **Ngân sách & Bảo mật:** Scale ECS service về `0` và xóa ALB sau khi kết thúc buổi lab; không commit credentials hoặc file `.pem`/`.ppk` lên Git.

### B. Checklist kiểm chứng quyền theo thành viên (Tuần 1)
- [x] **Thành viên 1 (`24110205` — Võ Thị Hồng Gấm):**
  - [x] Xác nhận tạo/cấu hình thành công VPC, 2 Public Subnets (2 AZ), IGW, Route Table, Security Groups.
  - [x] Xác nhận tạo và kiểm thử thành công ALB (`ecs-test-alb`), Target Group (`ecs-test-tg`), ECS Cluster (`ecs-project-cluster`) và `LabRole`.
  - [x] Đã scale service về `0` và xóa tài nguyên smoke test cuối buổi.
- [ ] **Thành viên 2 (`24110346` — Trần Ngọc Phương Thùy):**
  - [ ] Xác nhận truy cập AWS CloudShell (hoặc EC2 với `LabInstanceProfile`) để build/push Docker image.
  - [ ] Xác nhận tạo Amazon ECR repository (`scanOnPush=true`) và S3 bucket gắn tag `Project=ECS-Fargate-Advanced`, `Owner=Tran Ngoc Phuong Thuy`.
  - [ ] Xác nhận quyền CloudFormation & CodeBuild sử dụng `LabRole` để build, push ECR, gọi `cloudwatch:PutMetricData` và `ecs:UpdateService`.

### C. Lệnh CLI kiểm tra nhanh quyền & tài khoản (chạy trên CloudShell)
```bash
# Kiểm tra Account ID và ARN hiện tại (kỳ vọng Account 043586991426)
aws sts get-caller-identity

# Kiểm tra sự tồn tại của LabRole
aws iam get-role --role-name LabRole --query "Role.[RoleName,Arn]" --output table

# Kiểm tra Region đang cấu hình (kỳ vọng us-east-1)
aws configure get region
```
