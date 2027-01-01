# Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)

## 1. Thông tin nhóm & Quy ước chung

| Hạng mục | Giá trị |
| --- | --- |
| **Đề tài** | Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round) |
| **Thành viên 1 (Hạ tầng & Giám sát)** | Võ Thị Hồng Gấm — `24110205` (Tài khoản Demo hợp nhất: `0435-8699-1426`) |
| **Thành viên 2 (Container & Tự động hóa)** | Trần Ngọc Phương Thùy — `24110346` (Tài khoản phụ đối chiếu: `8517-2523-0142`) |
| **Môi trường triển khai** | AWS Academy Learner Lab (`us-east-1`, tái sử dụng `LabRole`) |
| **Tag quản trị bắt buộc** | `Project=ECS-Fargate-Advanced` và `Owner=<Ten_Thanh_Vien>` |
| **Video Demo** | [Xem Video Demo hệ thống (Google Drive)](https://drive.google.com/drive/folders/1Qg8vFbpemirudZs-vWSBuGk6VdJGOIUD?hl=vi) |

## 2. Cấu trúc Repository

```text
.
├── .github/
│   └── workflows/
│       └── ci-cd.yml                      # GitHub Actions CI/CD (Build, Smoke Test, ECR, ImageSizeMB, ECS Deploy, /health)
├── .gitignore
├── README.md
├── app/
│   ├── app.py                             # Flask app (/ và /health trả về hostname, container IP, AZ, version)
│   ├── requirements.txt
│   ├── Dockerfile                         # Multi-stage build, non-root user (appuser), gunicorn
│   └── .dockerignore
├── infrastructure/
│   ├── template.yaml                      # CloudFormation stack (ALB, ECS Fargate Multi-AZ, SNS, 6 Alarms, Dashboard)
│   ├── storage-ecr.yaml                   # CloudFormation stack ECR (scanOnPush, lifecycle) & S3 Artifact Bucket
│   └── buildspec.yml                      # Đặc tả build tham khảo (thay bằng GitHub Actions do Learner Lab chặn CodeBuild)
├── load-test/
│   └── locustfile.py                      # Locust load test >= 100 concurrent users trong 10 phút
├── diagrams/                              # Sơ đồ architecture-v1/final.* và cicd-flow-v1/final.* (.drawio / .png)
├── evidence/
│   ├── week1/ ... week4/                  # Ảnh chụp bằng chứng theo tuần (rõ Account ID, Region, timestamp)
└── docs/
    ├── Final_Report_Outline.md            # Khung báo cáo cuối kỳ 9 mục (15–30 trang)
    ├── Worklog_Template.md                # Appendix A: Nhật ký 4 tuần (>= 8h/tuần/người)
    ├── AI_Usage_Declaration.md            # Appendix B: Khai báo sử dụng AI trung thực
    ├── Week1_Parameters_and_LabRole.md    # Tham số mạng dùng chung & kiểm chứng quyền LabRole
    ├── Week2_Deployment_and_CrossReview.md# Báo cáo triển khai & review chéo giữa 2 tài khoản Lab
    ├── Week4_Deployment_and_CostComparison.md # Kết quả Tuần 4 hợp nhất, kiểm thử tải & FinOps
    └── Weekly_Report_Week4.md             # Báo cáo tổng hợp Tuần 4 nộp hệ thống
```

## 3. Yêu cầu nâng cao & Giải pháp kiến trúc

1. **Multi-AZ & Auto-healing (Không NAT Gateway):** Triển khai `DesiredCount=2` trên 2 Public Subnets (`us-east-1a`, `us-east-1b`) với `AssignPublicIp: ENABLED` sau Application Load Balancer (`ecs-alb-sg` → `ecs-task-sg` port `5000`) để tiết kiệm chi phí NAT Gateway và tự phục hồi khi dừng 1 task.
2. **Giám sát & Cảnh báo (CloudWatch + SNS):** Theo dõi `HealthyHostCount`, `UnHealthyHostCount`, `HTTPCode_Target_5XX_Count`, `HTTPCode_ELB_5XX_Count`, `CPUUtilization`, `MemoryUtilization`, `TargetResponseTime (p95)` và custom metric `ImageSizeMB` qua 6 CloudWatch Alarms + 4-widget Dashboard + email SNS.
3. **Container & CI/CD tương thích Learner Lab:** Do AWS Academy Learner Lab chặn `codebuild:*` và `iam:CreateRole`, nhóm tái sử dụng `LabRole` có sẵn và triển khai pipeline tự động bằng **GitHub Actions** (`.github/workflows/ci-cd.yml`): build `--provenance=false`, kiểm thử non-root `appuser` + `/health`, đẩy Amazon ECR (`scanOnPush`), gửi `ImageSizeMB` (`< 250 MB`), rolling update ECS Service và xác minh `ALB /health`.
4. **Load Test & Tối ưu chi phí (FinOps):** Kiểm thử tải bằng Locust (`>= 100` concurrent users trong `10` phút), thu thập `RPS`, `% failure`, `p50/p95/p99` và đối chiếu hiệu năng – chi phí giữa cấu hình chuẩn tối ưu (`256 CPU / 512 MiB`) với cấu hình thay thế (`512 CPU / 1024 MiB`).

## 4. Hướng dẫn triển khai (Deploy)

### Bước 1: Kiểm thử Docker cục bộ
```bash
cd app
docker build -t ecs-webapp:v1 .
docker run --rm -p 5000:5000 ecs-webapp:v1
curl http://localhost:5000/health
```

### Bước 2: Triển khai Registry & Storage bằng CloudFormation (`storage-ecr.yaml`) hoặc ECR
```bash
aws cloudformation deploy \
  --region us-east-1 \
  --stack-name ecs-fargate-storage \
  --template-file infrastructure/storage-ecr.yaml \
  --parameter-overrides \
    RepositoryName=ecs-fargate-webapp \
    ProjectTag=ECS-Fargate-Advanced \
    OwnerTag=TranNgocPhuongThuy
```

### Bước 3: Triển khai toàn bộ tầng ứng dụng & giám sát (`template.yaml`)
> Lưu ý: Stack tái sử dụng mạng Tuần 1 (VPC, 2 Public Subnets, Security Groups, ECS Cluster `ecs-project-cluster`) và **`LabRole`** (không tạo IAM Role mới).

```bash
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

aws cloudformation deploy \
  --region us-east-1 \
  --stack-name ecs-fargate-week4 \
  --template-file infrastructure/template.yaml \
  --parameter-overrides \
    TaskCpu=256 \
    TaskMemory=512 \
    DesiredCount=2 \
    ImageUri=${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:latest \
    AlertEmail=your-email@example.com \
    ProjectTag=ECS-Fargate-Advanced \
    OwnerTag=VoThiHongGam
```

Lấy Outputs (`AlbDnsName`, `EcsServiceName`, `DashboardUrl`):
```bash
aws cloudformation describe-stacks \
  --region us-east-1 \
  --stack-name ecs-fargate-week4 \
  --query "Stacks[0].Outputs" \
  --output table
```

### Bước 4: Cấu hình CI/CD GitHub Actions
Thiết lập 8 GitHub Secrets trong **Settings → Secrets and variables → Actions** (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `AWS_ACCOUNT_ID`, `ECR_REPO_NAME`, `ECS_CLUSTER_NAME`, `ECS_SERVICE_NAME`, `ALB_DNS_NAME`), sau đó push thay đổi trong `app/` lên `main` hoặc chạy thủ công qua **Actions → CI/CD Deploy ECS Fargate → Run workflow**.

### Bước 5: Chạy Load Test chính thức bằng Locust (Tuần 4)
```bash
pip install locust
cd load-test
locust -f locustfile.py --headless -u 120 -r 10 -t 10m \
  --host http://<ALB_DNS_NAME> \
  --csv=week4_256_512 --html=week4_256_512.html
```

## 5. Hướng dẫn tạm dừng & Dọn dẹp tài nguyên (Bảo vệ ngân sách Learner Lab)

### Tạm dừng cuối mỗi buổi thực hành (hạ task về 0, tránh tốn phí Fargate)
```bash
aws ecs update-service \
  --region us-east-1 \
  --cluster ecs-project-cluster \
  --service ecs-fargate-week4-service \
  --desired-count 0
```
*(Khuyến nghị xóa hẳn stack cuối buổi vì ALB tính phí theo giờ ngay cả khi `DesiredCount=0`.)*

### Dọn dẹp toàn bộ hệ thống (Sau khi quay xong Video Demo & chụp Cost Explorer)
```bash
# 1. Xóa stack ứng dụng & giám sát (ALB, ECS Service, TaskDef, Alarms, SNS, Dashboard, LogGroup)
aws cloudformation delete-stack --region us-east-1 --stack-name ecs-fargate-week4
aws cloudformation wait stack-delete-complete --region us-east-1 --stack-name ecs-fargate-week4

# 2. Xóa stack lưu trữ / ECR nếu kết thúc hoàn toàn môn học
aws ecr delete-repository --region us-east-1 --repository-name ecs-fargate-webapp --force
aws cloudformation delete-stack --region us-east-1 --stack-name ecs-fargate-storage

# 3. Kiểm tra sạch tài nguyên không còn task, ALB hay ENI treo
aws ecs list-tasks --region us-east-1 --cluster ecs-project-cluster
aws elbv2 describe-load-balancers --region us-east-1
aws ec2 describe-network-interfaces --region us-east-1 --query "NetworkInterfaces[].NetworkInterfaceId"
```
