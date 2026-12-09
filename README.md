# Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)

> **Lưu ý khi nộp bài:** Đổi tên thư mục gốc từ `PXXX_24110205_24110346` sang đúng mã đề tài `P<MaDeTai>_24110205_24110346` (ví dụ: `P027_24110205_24110346`).

## 1. Thông tin nhóm & Quy ước chung

| Hạng mục | Giá trị |
| --- | --- |
| **Đề tài** | Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round) |
| **Thành viên 1 (Hạ tầng & Giám sát)** | Võ Thị Hồng Gấm — `24110205` |
| **Thành viên 2 (Container & Tự động hóa)** | Trần Ngọc Phương Thùy — `24110346` |
| **Môi trường triển khai** | AWS Academy Learner Lab |
| **Region mặc định** | `us-east-1` |
| **Tag bắt buộc** | `Project=ECS-Fargate-Advanced` và `Owner=<Ten_Thanh_Vien>` |

## 2. Cấu trúc Repository

```text
.
├── .gitignore
├── README.md
├── app/
│   ├── app.py                             # Flask app (/ và /health trả về hostname/container ID)
│   ├── requirements.txt
│   ├── Dockerfile                         # Multi-stage build, non-root user
│   └── .dockerignore
├── infrastructure/
│   ├── template.yaml                      # CloudFormation stack (VPC, SG, ALB, ECS, SNS, Alarms, Dashboard)
│   └── buildspec.yml                      # AWS CodeBuild CI/CD + custom metric ImageSizeMB + health test
├── load-test/
│   └── locustfile.py                      # Locust load test >= 100 concurrent users trong 10 phút
├── diagrams/                              # Lưu architecture-v1.drawio và architecture-v1.png
├── evidence/
│   ├── week1/ ... week4/                  # Ảnh chụp bằng chứng (rõ Account ID, Region, thời gian)
└── docs/
    ├── Final_Report_Outline.md            # Khung báo cáo 9 mục (15–30 trang)
    ├── Worklog_Template.md                # Appendix A: Nhật ký 4 tuần (>= 8h/tuần/người)
    ├── AI_Usage_Declaration.md            # Appendix B: Khai báo sử dụng AI
    └── Week1_Parameters_and_LabRole.md    # Bảng tham số mạng chung & checklist quyền LabRole
```

## 3. Yêu cầu nâng cao & Phân công chính

1. **Giám sát & Cảnh báo (CloudWatch Alarm + SNS):** Theo dõi `HealthyHostCount`, `HTTPCode_Target_5XX_Count`, `HTTPCode_ELB_5XX_Count`, `CPUUtilization`, `MemoryUtilization`, và custom metric `ImageSizeMB` từ CodeBuild.
2. **Đa AZ & Failover:** Triển khai `DesiredCount=2` trên 2 Public Subnets thuộc 2 Availability Zones sau ALB; kiểm chứng tự phục hồi khi terminate 1 task.
3. **Load Test & Ghi chú chi phí:** Kiểm thử tải bằng Locust (`>= 100` concurrent users trong `10` phút), thu thập `p50/p95/p99` và so sánh chi phí giữa cấu hình chuẩn (`256/512`) và cấu hình thay thế.
4. **IaC & CI/CD tự động:** Tái tạo toàn bộ hạ tầng bằng 1 lệnh CloudFormation và tự động build/push/deploy/health-check qua CodeBuild.

## 4. Hướng dẫn triển khai (Deploy)

### Bước 1: Kiểm thử Docker cục bộ
```bash
cd app
docker build -t ecs-webapp:v1 .
docker run --rm -p 5000:5000 ecs-webapp:v1
curl http://localhost:5000/health
```

### Bước 2: Tạo ECR Repository & Push Image (Tuần 1–2)
```bash
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export ECR_REPO_NAME=ecs-fargate-webapp

aws ecr create-repository \
  --repository-name ${ECR_REPO_NAME} \
  --image-scanning-configuration scanOnPush=true \
  --tags Key=Project,Value=ECS-Fargate-Advanced Key=Owner,Value=TranNgocPhuongThuy \
  --region ${AWS_REGION}

aws ecr get-login-password --region ${AWS_REGION} | \
  docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

docker tag ecs-webapp:v1 ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}:v1
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}:v1
```

### Bước 3: Triển khai toàn bộ hạ tầng bằng CloudFormation (1 lệnh)
> Lưu ý: Trong Learner Lab **không được tạo IAM Role mới**; template tự động dùng `LabRole`.

```bash
aws cloudformation deploy \
  --region us-east-1 \
  --stack-name ecs-fargate-adv \
  --template-file infrastructure/template.yaml \
  --parameter-overrides \
    VpcCidr=10.0.0.0/16 \
    TaskCpu=256 \
    TaskMemory=512 \
    DesiredCount=2 \
    ImageUri=${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/${ECR_REPO_NAME}:v1 \
    AlertEmail=your-email@example.com \
    ProjectTag=ECS-Fargate-Advanced \
    OwnerTag=VoThiHongGam
```

Lấy URL kiểm tra từ CloudFormation Outputs:
```bash
aws cloudformation describe-stacks \
  --stack-name ecs-fargate-adv \
  --query "Stacks[0].Outputs" \
  --output table
```

### Bước 4: Chạy Load Test bằng Locust (Tuần 4)
```bash
pip install locust
cd load-test
locust -f locustfile.py --headless -u 120 -r 10 -t 10m \
  --host http://<ALB_DNS_NAME> \
  --csv=week4_loadtest --html=week4_loadtest.html
```

## 5. Hướng dẫn tạm dừng & Dọn dẹp tài nguyên (Bảo vệ ngân sách Learner Lab)

### Tạm dừng cuối mỗi buổi thực hành (giữ stack, tránh tốn phí Fargate)
```bash
aws ecs update-service \
  --region us-east-1 \
  --cluster ecs-fargate-adv-cluster \
  --service ecs-fargate-adv-service \
  --desired-count 0
```
*(Khuyến nghị xóa thêm ALB hoặc xóa toàn bộ stack nếu nghỉ dài ngày vì ALB tính phí theo giờ ngay cả khi không có traffic.)*

### Dọn dẹp toàn bộ hệ thống (Cuối Tuần 4 sau khi đã chụp bằng chứng & Cost Explorer)
```bash
# 1. Xóa stack CloudFormation (xóa ECS Service, ALB, VPC, SG, Alarms, SNS, Dashboard, LogGroup)
aws cloudformation delete-stack --region us-east-1 --stack-name ecs-fargate-adv
aws cloudformation wait stack-delete-complete --region us-east-1 --stack-name ecs-fargate-adv

# 2. Xóa ECR repository (kèm toàn bộ images)
aws ecr delete-repository --region us-east-1 --repository-name ecs-fargate-webapp --force

# 3. Kiểm tra lại không còn ECS task hoặc ALB nào đang chạy
aws ecs list-clusters --region us-east-1
aws elbv2 describe-load-balancers --region us-east-1
```
