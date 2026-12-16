# Tuần 2 – Hướng Dẫn Đóng Gói Flask, Triển Khai CloudFormation Stack & Đối Chiếu Hai Tài Khoản Lab

> **Dự án:** `Cloud-computing-final` *(đổi tên chuẩn cuối kỳ thành `P<MaDeTai>_24110205_24110346`)*  
> **Đề tài:** Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)  
> **Mục tiêu Tuần 2 (theo chỉ đạo Review Tuần 1):** Đóng gói ứng dụng Flask (`app/`), đẩy image lên Amazon ECR, triển khai toàn bộ tầng ứng dụng Multi-AZ qua **CloudFormation Stack** ([infrastructure/template.yaml](../infrastructure/template.yaml)) tái sử dụng hạ tầng mạng Tuần 1, kiểm chứng cân bằng tải ALB/Multi-AZ, `/health`, failover, CloudWatch Logs và thực hiện dọn dẹp giữ ngân sách Lab.

---

## 1. Minh bạch tài nguyên giữa 2 tài khoản AWS Academy Learner Lab

Vì hai thành viên thực hành trên **hai tài khoản AWS Academy Learner Lab độc lập**, tài liệu Tuần 2 tách bạch rõ tài nguyên theo từng Account ID để phục vụ đối chiếu chéo và tránh nhầm lẫn quyền truy cập.

> **Quy tắc bắt buộc về Amazon ECR (Same-Account Pull):**  
> Tài khoản nào chạy CloudFormation Stack (`infrastructure/template.yaml`) thì **nên dùng ECR repository nằm trên chính tài khoản đó** để truyền vào tham số `ImageUri`. Nếu ECS Task của tài khoản TV1 (`0435-8699-1426`) kéo image từ ECR của tài khoản TV2 (`8517-2523-0142`) mà chưa cấu hình cross-account repository policy, ECS `LabRole` sẽ báo lỗi `CannotPullContainerError` / `AccessDenied`.

| Hạng mục / Tài nguyên | Tài khoản TV1 — Võ Thị Hồng Gấm (`24110205`) | Tài khoản TV2 — Trần Ngọc Phương Thùy (`24110346`) | Nguồn quản lý / Ghi chú |
| --- | --- | --- | --- |
| **AWS Account ID** | `0435-8699-1426` (`043586991426`) | `8517-2523-0142` (`851725230142`) | Region cố định: `us-east-1` |
| **Mandatory Tag `Project`** | `ECS-Fargate-Advanced` | `ECS-Fargate-Advanced` | Bắt buộc trên mọi tài nguyên |
| **Mandatory Tag `Owner`** | `Vo Thi Hong Gam` | `TranNgocPhuongThuy` | Phân biệt chủ sở hữu từng Lab |
| **IAM Role (`LabRole`)** | `arn:aws:iam::043586991426:role/LabRole` | `arn:aws:iam::851725230142:role/LabRole` | Dùng sẵn, **không** tạo Role/User mới |
| **VPC** | `ecs-project-vpc` (`vpc-0660fe5fd4e6a5ff1`, `10.0.0.0/16`) | *(Tạo tương đương khi TV2 test E2E)* | Dựng từ Tuần 1, tái sử dụng qua `VpcId` |
| **Public Subnet 1a (`us-east-1a`)** | `ecs-public-subnet-1a` (`subnet-028a9ee1e4d9d6fee`, `10.0.1.0/24`) | *(Tạo tương đương khi TV2 test E2E)* | Truyền qua `PublicSubnet1Id` |
| **Public Subnet 1b (`us-east-1b`)** | `ecs-public-subnet-1b` (`subnet-0bbabd973a1fb6aed`, `10.0.2.0/24`) | *(Tạo tương đương khi TV2 test E2E)* | Truyền qua `PublicSubnet2Id` |
| **Internet Gateway & Route Table** | `igw-00d54b49ededbf38e` & `rtb-06164a7978b9f0525` (`0.0.0.0/0 -> IGW`) | *(Tương đương trên Lab TV2)* | **Không dùng NAT Gateway** (tiết kiệm chi phí) |
| **Security Groups** | `ecs-alb-sg` (`sg-068cb50bc215af22f`), `ecs-task-sg` (`sg-0e56723b10d3f7971`) | *(Tương đương trên Lab TV2)* | Stack Tuần 2 thêm rule TCP `5000` từ `ecs-alb-sg` vào `ecs-task-sg` |
| **ECS Cluster** | `ecs-project-cluster` (Active) | *(Cluster test riêng của TV2 nếu chạy E2E)* | Truyền qua `ClusterName` |
| **S3 Artifact Bucket** | *(Không bắt buộc ở Tuần 2)* | `ecs-fargate-adv-artifacts-851725230142` | Đã tạo từ Tuần 1 của TV2 |
| **Amazon ECR Repository** | `043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp` | `851725230142.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp` | Bật `scanOnPush=true`; TV1 push bản phục vụ Stack chính |
| **CloudFormation Stack (Tuần 2)** | `ecs-fargate-week2` *(Stack chính chạy trên hạ tầng Tuần 1)* | `ecs-fargate-week2-tv2` *(Tùy chọn test chéo)* | Quản lý ALB, TG, Listener, TaskDef, Service, LogGroup, SG Rule `:5000` |
| **CloudWatch Log Group** | `/ecs/ecs-project-app` (`RetentionInDays: 7`) | `/ecs/ecs-project-app` | Tự động tạo & xóa theo CloudFormation Stack |

---

## 2. Cấu trúc ứng dụng & Template Tuần 2 đã cập nhật

1. **Ứng dụng Flask (`app/`):**
   - [app/app.py](../app/app.py):
     - `GET /`: Hiển thị giao diện web (hoặc JSON khi gọi `/?format=json` / `Accept: application/json`) với đầy đủ **Hostname / Container ID**, **Container IP**, **Availability Zone** (lấy từ `ECS_CONTAINER_METADATA_URI_V4`), **ECS Task ID** và **Response Time (`ms`)** để nhấn **F5** chứng minh ALB phân tải luân phiên giữa 2 AZ (`us-east-1a` ↔ `us-east-1b`).
     - `GET /health`: Trả JSON `{"status": "healthy", ...}` kèm HTTP `200` cho ALB Target Group kiểm tra sức khỏe.
   - [app/Dockerfile](../app/Dockerfile): Multi-stage build từ `python:3.12-slim`, chạy dưới user non-root `appuser` (`UID 10001`), mở cổng `5000`, chạy Gunicorn (`2 workers`, `4 threads`).
2. **CloudFormation Stack (`infrastructure/template.yaml`):**
   - Tái sử dụng toàn bộ VPC, 2 Public Subnets, Security Groups, ECS Cluster và `LabRole` từ Tuần 1 thông qua 12 `Parameters`.
   - **Không** tạo `AWS::IAM::Role`, `AWS::IAM::User` hay `AWS::EC2::NatGateway`.
   - Khai báo đầy đủ: `SecurityGroupIngress` (`TCP 5000` từ `ecs-alb-sg`), `LogGroup` (`/ecs/ecs-project-app`, retention 7 ngày), `ECSTaskDefinition` (`256 CPU` / `512 MiB`, `awslogs`, `LabRoleArn`), `ALBTargetGroup` (`ip`, HTTP `5000`, `/health`), `ApplicationLoadBalancer` + `ALBListener` (`HTTP 80`), và `ECSService` (`FARGATE`, `DesiredCount=2`, `AssignPublicIp: ENABLED`, gắn đủ tag `Project` & `Owner`).

---

## 3. Quy trình CLI chuẩn từng bước (CloudShell / Local)

> **Lưu ý nền tảng CPU:** Amazon ECS Fargate mặc định dùng kiến trúc `linux/amd64` (`X86_64`). Nếu build trên máy Apple Silicon (`M1/M2/M3`), thêm `--platform linux/amd64` vào lệnh `docker build`. Trên **AWS CloudShell**, kiến trúc mặc định đã là `x86_64`.

### Bước (a): Kiểm thử cục bộ & Build/Push Docker Image lên Amazon ECR

Mở **AWS CloudShell** trên tài khoản triển khai (`us-east-1`):

```bash
# 1. Xác nhận đúng Account ID và Region trước khi thao tác
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "Account=${AWS_ACCOUNT_ID} | Region=${AWS_REGION}"

# 2. Clone repository và chuyển vào thư mục gốc dự án
git clone https://github.com/honpgam098-source/Cloud-computing-final.git
cd Cloud-computing-final

# 3. Kiểm thử Docker local trước khi đẩy lên ECR
docker build --build-arg APP_VERSION=v1 -t ecs-fargate-webapp:v1 ./app
docker run -d --name flask-smoke -p 5000:5000 ecs-fargate-webapp:v1
sleep 2
docker exec flask-smoke id                 # Kỳ vọng: uid=10001(appuser) gid=10001(appgroup)
curl -i http://localhost:5000/health     # Kỳ vọng: HTTP/1.1 200 OK và {"status": "healthy", ...}
curl -s "http://localhost:5000/?format=json"
docker rm -f flask-smoke
```

Tạo ECR repository (nếu tài khoản đang chạy chưa có) và đẩy image `v1`:

```bash
export ECR_REPO_NAME=ecs-fargate-webapp
# Thay OWNER_TAG tương ứng: "Vo Thi Hong Gam" (TV1) hoặc "TranNgocPhuongThuy" (TV2)
export OWNER_TAG="Vo Thi Hong Gam"

# Tạo ECR repo (bỏ qua lỗi nếu repo đã tồn tại)
aws ecr describe-repositories --repository-names "${ECR_REPO_NAME}" --region "${AWS_REGION}" >/dev/null 2>&1 || \
aws ecr create-repository \
  --repository-name "${ECR_REPO_NAME}" \
  --image-scanning-configuration scanOnPush=true \
  --tags Key=Project,Value=ECS-Fargate-Advanced Key=Owner,Value="${OWNER_TAG}" \
  --region "${AWS_REGION}"

# Đăng nhập Docker vào ECR của chính tài khoản hiện tại
aws ecr get-login-password --region "${AWS_REGION}" | \
  docker login --username AWS --password-stdin "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

# Gắn tag và push lên ECR
export ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}"
docker tag ecs-fargate-webapp:v1 "${ECR_URI}:v1"
docker tag ecs-fargate-webapp:v1 "${ECR_URI}:latest"
docker push "${ECR_URI}:v1"
docker push "${ECR_URI}:latest"

# Kiểm tra kết quả scan lỗ hổng tự động (scanOnPush=true)
aws ecr wait image-scan-complete \
  --repository-name "${ECR_REPO_NAME}" \
  --image-id imageTag=v1 \
  --region "${AWS_REGION}" || true

aws ecr describe-image-scan-findings \
  --repository-name "${ECR_REPO_NAME}" \
  --image-id imageTag=v1 \
  --region "${AWS_REGION}" \
  --query "imageScanFindings.findingSeverityCounts"
```

---

### Bước (b): Triển khai tầng ứng dụng bằng CloudFormation Stack (`infrastructure/template.yaml`)

> **Kiểm tra trước khi deploy:** Đảm bảo không còn Log Group `/ecs/ecs-project-app` tạo tay trước đó và trên `ecs-task-sg` (`sg-0e56723b10d3f7971`) chưa có sẵn rule inbound port `5000` để CloudFormation quản lý trọn vẹn vòng đời tài nguyên.

#### Phương án A — Chạy trực tiếp trên tài khoản TV1 (`0435-8699-1426`) với thông số Tuần 1 đã xác minh

```bash
# 1. Kiểm tra cú pháp template CloudFormation
aws cloudformation validate-template \
  --template-body file://infrastructure/template.yaml \
  --region us-east-1

# 2. Triển khai Stack Tuần 2 (tái sử dụng VPC, Subnets, SGs, Cluster và LabRole của TV1)
aws cloudformation deploy \
  --region us-east-1 \
  --stack-name ecs-fargate-week2 \
  --template-file infrastructure/template.yaml \
  --parameter-overrides \
    VpcId=vpc-0660fe5fd4e6a5ff1 \
    PublicSubnet1Id=subnet-028a9ee1e4d9d6fee \
    PublicSubnet2Id=subnet-0bbabd973a1fb6aed \
    AlbSecurityGroupId=sg-068cb50bc215af22f \
    TaskSecurityGroupId=sg-0e56723b10d3f7971 \
    ClusterName=ecs-project-cluster \
    LabRoleArn=arn:aws:iam::043586991426:role/LabRole \
    ImageUri=043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:v1 \
    ContainerPort=5000 \
    DesiredCount=2 \
    ProjectTag=ECS-Fargate-Advanced \
    OwnerTag="Vo Thi Hong Gam"

# 3. Lấy thông tin Outputs (AlbDnsName, EcsServiceName, LogGroupName...)
aws cloudformation describe-stacks \
  --region us-east-1 \
  --stack-name ecs-fargate-week2 \
  --query "Stacks[0].Outputs" \
  --output table
```

#### Phương án B — Nếu TV2 (`8517-2523-0142`) chạy kiểm thử chéo E2E trên tài khoản Lab của TV2

Thay các ID hạ tầng (`VpcId`, `PublicSubnet1Id`, `PublicSubnet2Id`, `AlbSecurityGroupId`, `TaskSecurityGroupId`, `ClusterName`) bằng tài nguyên trên tài khoản `8517-2523-0142`, đồng thời đổi 3 tham số:

```bash
    LabRoleArn=arn:aws:iam::851725230142:role/LabRole \
    ImageUri=851725230142.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:v1 \
    OwnerTag=TranNgocPhuongThuy
```

*(Nếu triển khai qua **AWS Console -> CloudFormation -> Create stack**, chọn `Upload a template file` -> `infrastructure/template.yaml`, đặt Stack name `ecs-fargate-week2` và nhập `ImageUri` đúng tài khoản.)*

---

### Bước (c): Kiểm thử Multi-AZ Load Balancing, `/health`, Failover & CloudWatch Logs

```bash
# Lưu nhanh các Output từ Stack
export ALB_DNS=$(aws cloudformation describe-stacks --region us-east-1 --stack-name ecs-fargate-week2 --query "Stacks[0].Outputs[?OutputKey=='AlbDnsName'].OutputValue" --output text)
export SERVICE_NAME=$(aws cloudformation describe-stacks --region us-east-1 --stack-name ecs-fargate-week2 --query "Stacks[0].Outputs[?OutputKey=='EcsServiceName'].OutputValue" --output text)
export TG_ARN=$(aws cloudformation describe-stacks --region us-east-1 --stack-name ecs-fargate-week2 --query "Stacks[0].Outputs[?OutputKey=='TargetGroupArn'].OutputValue" --output text)

echo "App URL: http://${ALB_DNS}"

# 1. Kiểm tra trạng thái 2 tasks trong Target Group (chờ cả 2 đều healthy)
aws elbv2 describe-target-health \
  --region us-east-1 \
  --target-group-arn "${TG_ARN}" \
  --query "TargetHealthDescriptions[*].[Target.Id,Target.Port,TargetHealth.State]" \
  --output table

# 2. Kiểm tra endpoint /health
curl -i "http://${ALB_DNS}/health"

# 3. Kiểm tra phân tải luân phiên Multi-AZ (quan sát hostname, container_ip 10.0.1.x vs 10.0.2.x, availability_zone us-east-1a vs us-east-1b, response_time_ms)
for i in {1..6}; do
  curl -s "http://${ALB_DNS}/?format=json"
  echo ""
done
```

#### Kiểm thử trình duyệt (F5) & Failover tự phục hồi
1. Mở trình duyệt truy cập `http://<AlbDnsName>`, nhấn **F5** nhiều lần để chụp ảnh 2 trạng thái chuyển đổi qua lại giữa **`us-east-1a`** (`10.0.1.x`) và **`us-east-1b`** (`10.0.2.x`).
2. **Test Failover:** Chạy vòng lặp theo dõi trong terminal thứ nhất và dừng 1 task ở terminal thứ hai (hoặc trên ECS Console):
   ```bash
   # Terminal 1: theo dõi phản hồi liên tục
   while true; do curl -s -o /dev/null -w "%{http_code} | %{time_total}s\n" "http://${ALB_DNS}/health"; sleep 2; done

   # Terminal 2: lấy Task ARN đang chạy và dừng thử 1 task
   TASK_ARN=$(aws ecs list-tasks --region us-east-1 --cluster ecs-project-cluster --service-name "${SERVICE_NAME}" --query "taskArns[0]" --output text)
   aws ecs stop-task --region us-east-1 --cluster ecs-project-cluster --task "${TASK_ARN}" --reason "Week 2 Multi-AZ failover test"
   ```
   Quan sát trong ECS Console tab **Events / Tasks**: Service tự động phát hiện thiếu 1 task so với `DesiredCount=2` và khởi tạo task mới ở AZ bị thiếu.

#### Kiểm tra CloudWatch Logs (`/ecs/ecs-project-app`)

```bash
# Liệt kê log streams theo 2 tasks đã chạy
aws logs describe-log-streams \
  --region us-east-1 \
  --log-group-name "/ecs/ecs-project-app" \
  --order-by LastEventTime --descending \
  --query "logStreams[*].[logStreamName,lastEventTimestamp]" \
  --output table

# Xem các dòng access log mới nhất từ Gunicorn (bao gồm request / và /health)
aws logs filter-log-events \
  --region us-east-1 \
  --log-group-name "/ecs/ecs-project-app" \
  --limit 20 \
  --query "events[*].message" \
  --output text
```

---

### Bước (d): Dọn dẹp cuối buổi (Bảo vệ ngân sách Learner Lab)

Thực hiện **ngay sau khi chụp đủ bằng chứng Tuần 2** để tránh tiêu hao Credit theo giờ của ECS Fargate và ALB:

- **Cách 1 — Tạm dừng trong ngày (scale service về `0`, vẫn giữ ALB):**
  ```bash
  aws ecs update-service \
    --region us-east-1 \
    --cluster ecs-project-cluster \
    --service "${SERVICE_NAME}" \
    --desired-count 0
  ```

- **Cách 2 — Xóa toàn bộ Stack Tuần 2 cuối buổi (Khuyến nghị — ngắt cả phí ALB theo giờ, vẫn giữ nguyên VPC & Cluster Tuần 1):**
  ```bash
  aws cloudformation delete-stack --region us-east-1 --stack-name ecs-fargate-week2
  aws cloudformation wait stack-delete-complete --region us-east-1 --stack-name ecs-fargate-week2

  # Xác nhận Cluster Tuần 1 vẫn Active với 0 services / 0 running tasks và không còn ALB chạy ngầm
  aws ecs describe-clusters --region us-east-1 --clusters ecs-project-cluster \
    --query "clusters[0].[clusterName,status,activeServicesCount,runningTasksCount]" --output table
  aws elbv2 describe-load-balancers --region us-east-1 --query "LoadBalancers[*].LoadBalancerName" --output table
  ```

---

## 4. Checklist 7 ảnh bằng chứng cần lưu vào `evidence/week2/`

> **Quy định chụp ảnh:** Chụp **toàn màn hình** hiển thị rõ **AWS Account ID**, **Region (`us-east-1`)**, **thanh URL/Terminal** và **đồng hồ hệ thống** để phục vụ chấm điểm & Authorship Check.

| # | Tên file trong `evidence/week2/` | Tài khoản thực hiện | Nội dung cần thể hiện rõ trên ảnh |
| --- | --- | --- | --- |
| 1 | `01-ecr-build-push-scan.png` | TV1 (`043586991426`) &/hoặc TV2 (`851725230142`) | CloudShell/Terminal build thành công `app/Dockerfile` (non-root `appuser`), push tag `v1` lên ECR và bảng kết quả `scanOnPush` trên Console ECR |
| 2 | `02-cfn-stack-create-complete.png` | TV1 (`043586991426`) | CloudFormation Stack `ecs-fargate-week2` trạng thái `CREATE_COMPLETE`, thấy rõ tab **Parameters** (tái sử dụng VPC/Subnets/SGs/Cluster Tuần 1 + `LabRole`) hoặc **Outputs** |
| 3 | `03-ecs-service-tasks-multiaz.png` | TV1 (`043586991426`) | ECS Console trong `ecs-project-cluster` -> service `ecs-fargate-week2-service` có `Desired=2`, `Running=2`, thấy rõ 2 tasks phân bổ ở `us-east-1a` (`10.0.1.x`) và `us-east-1b` (`10.0.2.x`) kèm `Public IP` |
| 4 | `04-alb-targetgroup-healthy.png` | TV1 (`043586991426`) | EC2 -> Target Groups -> `ecs-fargate-week2-tg` tab **Targets** hiển thị 2 IP targets ở cổng `5000` đều trạng thái `Healthy` (`/health`) |
| 5 | `05-browser-f5-multiaz-roundrobin.png` | TV1 & TV2 (review chéo) | Trình duyệt truy cập `http://<AlbDnsName>` sau khi nhấn F5 cho thấy **Hostname / Container ID**, **Container IP** và **Availability Zone** (`us-east-1a` ↔ `us-east-1b`) luân phiên kèm **Response Time**, cộng kết quả `curl /health` HTTP `200` |
| 6 | `06-cloudwatch-logs-and-failover.png` | TV1 (`043586991426`) | CloudWatch Logs group `/ecs/ecs-project-app` hiển thị log streams & access logs của 2 tasks, kèm minh chứng ECS Service tự thay thế task mới sau khi stop 1 task |
| 7 | `07-week2-cleanup-budget.png` | TV1 (`043586991426`) | Bằng chứng dọn dẹp cuối buổi: Stack `ecs-fargate-week2` xóa sạch (`DELETE_COMPLETE`) hoặc `ecs-project-cluster` về `0 active services`, `0 running tasks` và `0` Load Balancer đang chạy |
