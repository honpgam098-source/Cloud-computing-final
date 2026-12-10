# Tuần 1 – Bảng Tham Số Mạng Chung & Checklist Quyền AWS Learner Lab (`LabRole`)

> **Dự án:** `PXXX_24110205_24110346` — Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)  
> **Mục đích:** Lưu trữ toàn bộ thông số hạ tầng nền tảng Tuần 1 đã xác minh trên AWS Academy Learner Lab để Thành viên 2 (Container & Tự động hóa) và CloudFormation template Tuần 2/Tuần 3 tham chiếu trực tiếp.

---

## 1. Environment & Governance

| Parameter | Verified Value | Notes |
| --- | --- | --- |
| **AWS Account ID (Member 1)** | `0435-8699-1426` (`043586991426`) | AWS Academy Learner Lab account (Member 1 — Hạ tầng & Giám sát) |
| **AWS Account ID (Member 2)** | `8517-2523-0142` (`851725230142`) | AWS Academy Learner Lab account (Member 2 — Container & Tự động hóa) |
| **AWS Region** | `us-east-1` (US East - N. Virginia) | Tuân thủ giới hạn vùng của Learner Lab (`us-east-1` / `us-west-2`) |
| **Mandatory Tag — `Project`** | `ECS-Fargate-Advanced` | Gắn đồng bộ cho toàn bộ tài nguyên |
| **Mandatory Tag — `Owner`** | `Vo Thi Hong Gam` (TV1) / `TranNgocPhuongThuy` (TV2) | Chủ sở hữu tài nguyên theo từng Lab cá nhân |
| **Cost Control Note** | **Không dùng NAT Gateway** (kiến trúc 2 Public Subnets + IGW) | Tiết kiệm chi phí giờ chạy & data processing của NAT Gateway. Các tài nguyên smoke test nginx Tuần 1 (`nginx-test-service`, `ecs-test-alb`, `ecs-test-tg`) đã được scale về `0` và xóa sạch sau khi kiểm thử ([07-cleanup-ecs-zero.png](../evidence/week1/07-cleanup-ecs-zero.png)). |

---

## 2. IAM Role (AWS Academy Learner Lab)

| Attribute | Verified Value | Notes |
| --- | --- | --- |
| **Role Name** | `LabRole` & `LabInstanceProfile` | Role / Instance Profile dựng sẵn trong AWS Academy Learner Lab |
| **Role ARN (Member 1)** | `arn:aws:iam::043586991426:role/LabRole` | Truyền trực tiếp qua tham số `LabRoleArn` của `infrastructure/template.yaml` |
| **Role ARN (Member 2)** | `arn:aws:iam::851725230142:role/LabRole` | Đã xác minh tồn tại kèm `arn:aws:iam::851725230142:instance-profile/LabInstanceProfile` |
| **Usage** | **ECS Task Execution Role**, **ECS Task Role**, **CloudFormation / EC2** | Learner Lab chặn quyền tạo mới IAM User/Group/Role (`iam:CreateRole`, `iam:CreateUser`), bắt buộc tái sử dụng `LabRole`. |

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

## 5. Compute (ECS Cluster), Storage (S3), Registry (ECR) & Shared Parameters

### 5.1. ECS Cluster & Smoke-Test Alignment (Member 1)

| Parameter | Verified Value | Notes |
| --- | --- | --- |
| **ECS Cluster Name** | `ecs-project-cluster` | Cluster nền tảng Multi-AZ trên `us-east-1` |
| **Capacity Provider** | AWS Fargate (`FARGATE` / `FARGATE_SPOT`) | Serverless container compute, không quản lý EC2 host |
| **Current State** | `Active` (`0 active services`, `0 running tasks`) | Service smoke test (`nginx-test-service`), ALB (`ecs-test-alb`), và Target Group (`ecs-test-tg`) đã dọn dẹp sau kiểm thử |
| **Week 2 CloudFormation Overrides** | `LabRoleArn=arn:aws:iam::043586991426:role/LabRole`, `VpcCidr=10.0.0.0/16`, `TaskCpu=256`, `TaskMemory=512`, `DesiredCount=2`, `ContainerPort=5000`, `HealthCheckPath=/health` | Dùng cho triển khai tự động hóa trong `infrastructure/template.yaml` |

### 5.2. S3 Artifact Bucket, ECR Repository & CI/CD Parameters (Member 2)

| Parameter | Verified Value | Notes |
| --- | --- | --- |
| **S3 Artifact Bucket** | `ecs-fargate-adv-artifacts-851725230142` | Region `us-east-1`, Block Public Access: `Enabled`, Tags `Project=ECS-Fargate-Advanced`, `Owner=TranNgocPhuongThuy` |
| **ECR Repository Name** | `ecs-fargate-webapp` | Bật `scanOnPush=true`, Tags `Project=ECS-Fargate-Advanced`, `Owner=TranNgocPhuongThuy` |
| **ECR Repository URI** | `851725230142.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp` | Dùng để push image `v1`, `v2`, `latest` ở Tuần 2 và truyền vào `ImageUri` của `template.yaml` |
| **Image Tag Convention** | `v1`, `v2`, `latest`, `<commit>-<timestamp>` | Thống nhất giữa Dockerfile / ECR / CloudFormation / CI/CD |
| **Task Sizing & App Port** | `TaskCpu=256` (`0.25 vCPU`), `TaskMemory=512` (`512 MiB`), `ContainerPort=5000`, `HealthCheckPath=/health` | Cấu hình chuẩn cho Flask app (`app/app.py`, `app/Dockerfile`) |
| **Image Size Alarm Threshold** | `250 MB` (`Custom/ECS-CI-CD` → `ImageSizeMB`) | Kiểm tra và đẩy custom metric qua `put-metric-data` trong `infrastructure/buildspec.yml` |

### 5.3. Kết quả kiểm tra quyền dịch vụ AWS Learner Lab (Tuần 1)

| Dịch vụ / Thao tác | Thành viên kiểm tra | Trạng thái | Ghi chú thực tế |
| --- | --- | --- | --- |
| VPC, Subnets, IGW, Route Table, Security Groups | TV1 (`043586991426`) | Dùng được | Đã dựng và chạy smoke test thành công |
| ECS Fargate, ALB, Target Group, `LabRole` | TV1 (`043586991426`) | Dùng được | Chạy thành công 2 tasks `nginx` đa AZ rồi scale về `0` |
| Amazon CloudWatch (`cloudwatch:*`, `logs:*`) | TV1 (`043586991426`) | Dùng được | Đủ quyền tạo Alarm (HealthyHost, 5xx, CPU/RAM, ECR Size) và Log Group `/ecs/...` |
| Amazon SNS (`sns:*`) | TV1 (`043586991426`) | Dùng được | Đủ quyền tạo Topic và gửi Email Alert khi CloudWatch Alarm kích hoạt |
| CloudShell, `LabRole`, `LabInstanceProfile` | TV2 (`851725230142`) | Dùng được | Đã xác minh qua `aws sts get-caller-identity` và `aws iam get-role` / `get-instance-profile` |
| Amazon ECR (`create-repository`, `describe-repositories`, `scanOnPush`) | TV2 (`851725230142`) | Dùng được | Đã tạo repo `ecs-fargate-webapp` thành công |
| Amazon S3 (`create-bucket`, `put-public-access-block`, `put-bucket-tagging`) | TV2 (`851725230142`) | Dùng được | Đã tạo bucket `ecs-fargate-adv-artifacts-851725230142` |
| AWS CloudFormation (`list-stacks`) | TV2 (`851725230142`) | Dùng được | Truy vấn stack thành công |
| AWS CodePipeline (`list-pipelines`) | TV2 (`851725230142`) | Dùng được (list) | Cần kiểm tra thêm quyền tạo pipeline/GitHub connection ở Tuần 3 |
| **AWS CodeBuild (`codebuild:ListProjects`)** | TV2 (`851725230142`) | **Bị chặn** | `AccessDeniedException`: role `voclabs` không được cấp quyền `codebuild:ListProjects`. Dự phòng Tuần 3: dùng **GitHub Actions** hoặc **EC2 / CloudShell runner** chạy đúng quy trình `infrastructure/buildspec.yml`. |
| **IAM (`iam:CreateRole`)** | TV1 & TV2 | **Bị chặn** | `AccessDenied`: Learner Lab cấm tạo IAM role mới, bắt buộc dùng `LabRole`. |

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
| 8 | `evidence/week1/08-labrole-instanceprofile.png` | Xác nhận Account ID `8517-2523-0142` (TV2), Region `us-east-1`, `LabRole` (`arn:aws:iam::851725230142:role/LabRole`) và `LabInstanceProfile`. |
| 9 | `evidence/week1/09-services-permissions.png` | Kiểm chứng quyền dịch vụ Lab của TV2: `ECR`, `S3`, `CloudFormation`, `CodePipeline` chạy được; `CodeBuild` và `iam:CreateRole` bị chặn (`AccessDenied`). |
| 10 | `evidence/week1/10-s3-bucket-setup.png` | Xác nhận S3 bucket `ecs-fargate-adv-artifacts-851725230142` đã bật Block Public Access và gắn đủ tag `Project` / `Owner`. |
| 11 | `evidence/week1/11-ecr-repo-setup.png` | Xác nhận ECR repository `ecs-fargate-webapp` đã tạo với `scanOnPush=true` và gắn đủ tag `Project` / `Owner`. |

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
- [x] **Thành viên 2 (`24110346` — Trần Ngọc Phương Thùy):**
  - [x] Xác nhận truy cập AWS CloudShell (`us-east-1`, Account `851725230142`) và kiểm chứng tồn tại `LabRole` & `LabInstanceProfile` (`08-labrole-instanceprofile.png`).
  - [x] Xác nhận tạo Amazon ECR repository `ecs-fargate-webapp` (`scanOnPush=true`) và S3 bucket `ecs-fargate-adv-artifacts-851725230142` gắn tag `Project=ECS-Fargate-Advanced`, `Owner=TranNgocPhuongThuy` (`10-s3-bucket-setup.png`, `11-ecr-repo-setup.png`).
  - [x] Kiểm tra quyền CloudFormation, CodePipeline, CodeBuild: `CloudFormation` & `CodePipeline (list)` dùng được; ghi nhận **`CodeBuild` và `iam:CreateRole` bị chặn (`AccessDenied`)** trong Learner Lab (`09-services-permissions.png`) và chốt phương án dự phòng Tuần 3.

### C. Lệnh CLI kiểm tra nhanh quyền & tài khoản (chạy trên CloudShell)
```bash
# Kiểm tra Account ID và ARN hiện tại (kỳ vọng Account 043586991426)
aws sts get-caller-identity

# Kiểm tra sự tồn tại của LabRole
aws iam get-role --role-name LabRole --query "Role.[RoleName,Arn]" --output table

# Kiểm tra Region đang cấu hình (kỳ vọng us-east-1)
aws configure get region
```
