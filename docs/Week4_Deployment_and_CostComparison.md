# Tuần 4 – Báo Cáo Triển Khai Hợp Nhất, Kiểm Thử Tải & Phân Tích Chi Phí

> **Dự án:** `Cloud-computing-final` *(đổi tên chuẩn cuối kỳ thành `P<MaDeTai>_24110205_24110346`)*  
> **Đề tài:** Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)  
> **Phạm vi Tuần 4:** Hợp nhất toàn bộ hệ thống về **1 tài khoản AWS duy nhất** (`0435-8699-1426`, `us-east-1`) theo chỉ đạo Review Tuần 3, kiểm chứng CI/CD GitHub Actions, kiểm thử tải Locust (`>= 100` concurrent users trong `10` phút), đối chiếu hiệu năng và chi phí giữa 2 cấu hình Fargate (`256/512` vs `512/1024`), kiểm thử Failover, quay Video Demo và dọn dẹp tài nguyên cuối kỳ.

---

## 1. Mô hình hợp nhất & Thông số triển khai Tuần 4 (`0435-8699-1426`)

Khắc phục tính rời rạc khi chạy độc lập trên hai tài khoản ở Tuần 2–3, toàn bộ hệ thống Tuần 4 được triển khai thống nhất trên tài khoản **TV1 (`0435-8699-1426`, Region `us-east-1`)**, tái sử dụng hạ tầng nền Tuần 1 (`ecs-project-vpc`, 2 Public Subnets `1a`/`1b`, `ecs-alb-sg`, `ecs-task-sg`, `ecs-project-cluster`, `LabRole`), trong khi tài khoản TV2 (`8517-2523-0142`) được kiểm tra dọn sạch không còn tài nguyên chạy ngầm.

| Hạng mục | Thông số xác minh thực tế trên `0435-8699-1426` |
| --- | --- |
| **CloudFormation Stack** | `ecs-fargate-week4` *(triển khai từ [infrastructure/template.yaml](../infrastructure/template.yaml), trạng thái `CREATE_COMPLETE` lúc `31/12/2026`)* |
| **Image CI/CD đang chạy** | `043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:latest` *(build bởi GitHub Actions tag `week4-demo-d4e0387-20261231130843`, custom metric `ImageSizeMB = 47.14 MB`)* |
| **ALB DNS & Endpoints** | `ecs-fargate-week4-alb-1209649307.us-east-1.elb.amazonaws.com` (`/` & `/health` HTTP `200`) |
| **Target Group** | `arn:aws:elasticloadbalancing:us-east-1:043586991426:targetgroup/ecs-fargate-week4-tg/95dd8b39bb685c0a` (`ip` mode, TCP `5000`, `2/2 Healthy`) |
| **ECS Cluster & Service** | `ecs-project-cluster` / `ecs-fargate-week4-service` (`FARGATE`, `DesiredCount=2`, `AssignPublicIp=ENABLED`, `LabRole`) |
| **Giám sát & Cảnh báo** | LogGroup `/ecs/ecs-project-app` (`7` ngày); SNS Topic `arn:aws:sns:us-east-1:043586991426:ecs-fargate-week4-alerts`; Dashboard `ecs-fargate-week4-dashboard` (`4` widgets, `6` Alarms) |
| **Video Demo** | [Xem Video Demo hệ thống trên Google Drive](https://drive.google.com/drive/folders/1Qg8vFbpemirudZs-vWSBuGk6VdJGOIUD?hl=vi) |

---

## 2. Kết quả Kiểm thử CI/CD, Failover & Locust (`>= 100` Users, 10 phút)

### 2.1. CI/CD End-to-End vào tài khoản hợp nhất
- Pipeline [ci-cd.yml](../.github/workflows/ci-cd.yml) chạy lần **`#2`** (`workflow_dispatch`, đứng tên `TranNgocPhuongThuy`, thời gian chạy `3m 50s`, trạng thái **`Success`**) với 8 GitHub Secrets trỏ về tài khoản `0435-8699-1426`.
- Pipeline build image Docker multi-stage `--provenance=false` tag `week4-demo-d4e0387-20261231130843`, smoke test non-root `appuser` + `/health`, đẩy Amazon ECR (`scanOnPush=true`), đẩy metric `ImageSizeMB = 47.14 MB` (`< 250 MB`) lên `Custom/ECS-CI-CD` (khớp mốc `47,14` trên Dashboard), cập nhật rolling deployment (`HealthyHostCount` tăng tạm lên `3` lúc `~13:09 UTC` trước khi thay thế hoàn tất) và pass kiểm tra `/health`.
- Truy cập web qua ALB (`ecs-fargate-week4-alb-1209649307.us-east-1.elb.amazonaws.com`) xác nhận `App Version` đã chuyển sang **`week4-demo-d4e0387-20261231130843`** (`2026-12-31T13:13:06.456413+00:00`, `10.0.1.118`, `us-east-1a`), xem bằng chứng tại [evidence/week4/02-cicd-unified-deploy-success.png](../evidence/week4/02-cicd-unified-deploy-success.png). *(Lưu ý lỗ hổng CVE hệ điều hành của base image `python:3.12-slim` đã được ghi nhận và đối chiếu minh bạch từ Tuần 3, không có lỗ hổng trong mã nguồn Flask).*

### 2.2. Kiểm thử Failover & Kích hoạt Email SNS thực tế (`01/01/2027`)
- **Kiểm thử Failover không gián đoạn (trên PowerShell `curl` & ECS Console trong buổi kiểm thử/quay Video Demo):** Khi dừng nóng task `2c7920fa32754b66a210400e82c35184` (`2027-01-01T03:08:35.161Z`, `Exit code: 0`), vòng lặp `curl` 2 giây/lần vào `http://ecs-fargate-week4-alb-1209649307.us-east-1.elb.amazonaws.com/?format=json` vẫn ghi nhận phản hồi `HTTP:200` (`1.359 ms` – `7.508 ms`) luân phiên giữa **`us-east-1a`** (`10.0.1.70`) và **`us-east-1b`** (`10.0.2.221`), đồng thời ECS Service tự tạo task mới khôi phục đủ `2/2`.
- **Kích hoạt Alarm & Email SNS thật (`evidence/week4/03-failover-curl-and-sns-alarm.png`):** CloudWatch Alarm `ecs-fargate-week4-low-healthy-hosts` chuyển trạng thái **`OK -> ALARM`** với lý do `Threshold Crossed: 1 datapoint [1.0 (01/01/27 04:24:00)] was less than the threshold (2.0)` và gửi email cảnh báo thực tế từ `ecs-fargate-week4 Alerts <no-reply@sns.amazonaws.com>` vào lúc **`2027-01-01 04:27:41 UTC`** (`11:27 UTC+0700`).

### 2.3. Kết quả Load Test chính thức (`256 CPU / 512 MiB`, `13:15–13:25 UTC` ngày `31/12/2026`)
- **Thông số quan sát phía Server / CloudWatch Dashboard (`05-cw-dashboard-during-loadtest.png`):**
  - `RequestCount`: duy trì ổn định **`~5.73K requests/phút`** (`~95 req/s`) trong suốt 10 phút (`13:15–13:25 UTC`).
  - `CPUUtilization`: đạt đỉnh **`62.85%`** (dưới ngưỡng cảnh báo `75%` của `ecs-high-cpu`).
  - `MemoryUtilization`: ổn định khoảng **`~14%`** (dưới ngưỡng `80%` của `ecs-high-memory`).
  - `HealthyHostCount`: duy trì **`2/2`**, `UnHealthyHostCount = 0`.
  - `HTTPCode_Target_5XX_Count` & `HTTPCode_ELB_5XX_Count`: **`0`** lỗi.
  - `TargetResponseTime (p95)` phía ALB: dao động quanh **`11.2 ms`** trong lúc chịu tải (đỉnh khởi động `19.1 ms`).
- **Thông số phía Client / Locust (`load-test/locustfile.py`, [04a](../evidence/week4/04a-locust-100users-10m-report.png) & [04b](../evidence/week4/04b-locust-100users-10m-report.png)):**
  - Tham số chạy: `locust -f locustfile.py --headless -u 120 -r 10 -t 10m --host http://ecs-fargate-week4-alb-1209649307.us-east-1.elb.amazonaws.com` (chạy từ máy cá nhân ở Việt Nam từ `20:15:29` đến `20:25:28 UTC+0700`, tức `9 phút 58 giây` đủ `120` concurrent users).
  - **Tổng số request:** **`56,184` requests** (`42,293` vào `GET /` và `13,891` vào `GET /health`).
  - **Tốc độ xử lý (RPS):** **`93.80 req/s`** (`70.61 RPS` trên `/` và `23.19 RPS` trên `/health`).
  - **Tỷ lệ lỗi (`% failure`):** Duy nhất **`1` lỗi `502`** trên `GET /` lúc `13:19:02 UTC` (`0.0018%` — **tỷ lệ thành công `99.998%`**), `0` lỗi exception trong Locust.
  - **Độ trễ đầu–cuối (Client-side VN ↔ `us-east-1`):** **`p50 = 260 ms`**, **`p95 = 300 ms`**, **`p99 = 470 ms`** *(bao gồm `~245 ms` độ trễ truyền mạng từ Việt Nam sang vùng `us-east-1`; thời gian xử lý phía server tại ALB chỉ khoảng `~11.2 ms`)*.

---

## 3. So sánh cấu hình (`256/512` vs `512/1024`) & Phân tích chi phí (`Cost Explorer`)

### 3.1. Bảng so sánh hai cấu hình Fargate (`DesiredCount = 2` Multi-AZ)

| Tiêu chí so sánh | Cấu hình chuẩn (`256 CPU / 512 MiB`) | Cấu hình nâng (`512 CPU / 1024 MiB`) | Nhận xét kỹ thuật |
| --- | --- | --- | --- |
| **Khung thời gian đo trên Dashboard** | `31/12/2026 13:15–13:25 UTC` (`10` phút) | `31/12/2026 13:38–13:42 UTC` (`~5` phút) | Cập nhật trực tiếp bằng CloudFormation giữ nguyên `AlbDnsName` |
| **Lưu lượng trên ALB (`RequestCount`)** | `~5.73K req/phút` | `~5.7K req/phút` | Mức tải tương đương để đối chiếu công bằng |
| **`CPUUtilization` (AWS/ECS)** | **`~62.85%`** | **`~31.48%`** *(giảm ~50%)* | Tăng gấp đôi vCPU (`0.25` -> `0.5` vCPU/task) giúp dư tải CPU rõ rệt |
| **`MemoryUtilization` (AWS/ECS)** | Ổn định ~`14%` | Giảm còn một nửa (~`7%`) | App Flask nhẹ nên RAM ở `512 MiB` đã rất dư |
| **`TargetResponseTime (p95)` trên ALB** | Quanh `11.2 ms` | Quanh `7–13 ms` *(0 lỗi `5XX`)* | Thời gian xử lý server-side đều rất thấp ở cả hai cấu hình |
| **Locust Client (`RPS`, `p50/p95/p99`, `% lỗi`)** | **`56,184` reqs (`10` phút) \| `93.80` RPS \| `0.0018%` lỗi (`1/56,184`) \| `p50=260 ms`, `p95=300 ms`, `p99=470 ms`** (`04a`, `04b`) | **`27,912` reqs (`5` phút) \| `93.18` RPS \| `0.00%` lỗi (`0/27,912`) \| `p50=250 ms`, `p95=270 ms`, `p99=520 ms`** (`06a`) | Hiệu năng đầu–cuối & RPS (`~93.8` vs `93.18`) gần như tương đương dù tăng gấp đôi vCPU/RAM |
| **Ước tính đơn giá Fargate (`us-east-1`, 2 tasks)** | `2 × (0.25 × $0.04048 + 0.5 × $0.004445)` ≈ **`$0.0247/giờ`** | `2 × (0.5 × $0.04048 + 1.0 × $0.004445)` ≈ **`$0.0494/giờ`** | Gấp **2 lần** chi phí compute Fargate cho cùng 1 lưu lượng tải hiện tại |

> **Kết luận tối ưu (Right-sizing):** Với ứng dụng Flask nhẹ và lưu lượng `~5.7K req/phút`, cấu hình **`256 CPU / 512 MiB` là lựa chọn tối ưu chi phí nhất** (tiết kiệm 50% chi phí Fargate so với `512/1024` mà vẫn giữ CPU dưới ngưỡng cảnh báo `75%`, `0` lỗi `5XX` và độ trễ ALB `~11.2 ms`). Chỉ nên nâng lên `512/1024` hoặc bật Auto Scaling khi lưu lượng tăng khiến CPU vượt `75%`.

### 3.2. Chi phí thực tế từ AWS Cost Explorer & Biện pháp tiết kiệm Learner Lab
- **Số liệu AWS Cost Explorer (`01/12/2026 – 31/12/2026`, `07-cost-explorer-service-and-tag.png`):**
  - **Tổng chi phí ghi nhận trên tài khoản `0435-8699-1426`:** **`0.13 US$`** (gồm **10 dịch vụ**).
  - Nhóm theo `Service`: chi phí tập trung ở **Elastic Load Balancing (`~0.07 US$`)**, **Elastic Container Service (`~0.03 US$`)** và **VPC (`~0.03 US$`)**; phần còn lại (`ECR`, `CloudWatch`, `KMS`, `CloudShell`...) ở mức không đáng kể.
  - **Ghi chú giới hạn Tag trên Learner Lab:** AWS Academy Learner Lab chưa kích hoạt Cost Allocation Tags cho tag tự định nghĩa `Project=ECS-Fargate-Advanced`, do đó nhóm thực hiện thống kê theo `Service` kết hợp đối chiếu tính toán chi phí từng thành phần.
- **Các biện pháp tối ưu ngân sách đã áp dụng:**
  1. **Không dùng NAT Gateway:** Chạy Fargate trên 2 Public Subnets + IGW (`AssignPublicIp: ENABLED`) kết hợp chặn truy cập trực tiếp bằng `ecs-task-sg` giúp tiết kiệm chi phí cố định theo giờ của NAT Gateway (`~$0.045/giờ` mỗi AZ).
  2. **Log Retention `7` ngày:** Cấu hình `RetentionInDays: 7` trên `/ecs/ecs-project-app` tránh phình dung lượng CloudWatch Logs.
  3. **Dọn dẹp Stack cuối mỗi buổi thực hành:** Chạy `aws cloudformation delete-stack` để ngắt ngay phí ALB và Fargate tính theo giờ sau khi kiểm thử.

---

## 4. Danh sách Bằng chứng Tuần 4 (`evidence/week4/`)

| STT | Tệp bằng chứng (`evidence/week4/`) | Trạng thái | Ghi chú |
| :---: | :--- | :---: | :--- |
| 1 | `01-unified-cfn-create-complete.png` | **Đã có** | Stack `ecs-fargate-week4` & 10 Outputs (`31/12/2026 19:42`) |
| 2 | `02-cicd-unified-deploy-success.png` | **Đã có** | Run GitHub Actions `#2` (`Success`, `47.14 MB`, `TranNgocPhuongThuy`) & web `App Version` `week4-demo-d4e0387-20261231130843` (`31/12/2026 20:13`) |
| 3 | `03-failover-curl-and-sns-alarm.png` | **Đã có** | Email SNS thật từ Alarm `ecs-fargate-week4-low-healthy-hosts` (`OK -> ALARM`, `1.0 < 2.0`, `01/01/2027 11:27 UTC+0700`) |
| 4a–4b | `04a-locust-100users-10m-report.png`, `04b-locust-100users-10m-report.png` | **Đã có** | Báo cáo & 3 biểu đồ Locust `120` users / `10` phút (`56,184` reqs, `93.80 RPS`, `99.998%` thành công, `p50=260 / p95=300 / p99=470 ms`) |
| 5 | `05-cw-dashboard-during-loadtest.png` | **Đã có** | Dashboard 4 widgets trong 10p tải `256/512` (`31/12/2026 20:30`) |
| 6a | `06a-locust-512-1024.png` | **Đã có** | Kết quả Locust đối chiếu cấu hình `512/1024` (`27,912` reqs, `93.18 RPS`, `0%` lỗi, `p50=250 / p95=270 / p99=520 ms`) |
| 6b | `06b-dashboard-512-1024.png` | **Đã có** | Dashboard lúc tải `512/1024` (`CPU ~31.48%`, `31/12/2026 20:44`) |
| 7 | `07-cost-explorer-service-and-tag.png` | **Đã có** | Cost Explorer tháng `12/2026` (`0.13 US$`, 10 dịch vụ) |
| 8 | `08-final-cleanup-all-accounts.png` | **Đã có** | TV1 đã quay xong Video Demo & xóa stack `ecs-fargate-week4` (`DELETE_COMPLETE` lúc `01/01/2027 11:28:14 UTC+0700`); TV2 xác nhận tài khoản phụ `8517-2523-0142` không chạy phát sinh thêm tài nguyên từ sau cleanup cuối Tuần 3 (`DELETE_COMPLETE`, `0` tasks / `0` ALB) |
