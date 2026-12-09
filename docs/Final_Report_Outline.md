# Khung Báo Cáo Cuối Kỳ (15–30 Trang)

> Tài liệu này tuân theo cấu trúc 9 mục chuẩn trong **Student Guide & Evaluation Rubric**. Khi viết báo cáo chính thức (PDF/DOCX), nhóm cần diễn đạt bằng lời văn của chính mình, gắn chặt với bằng chứng thực tế trong thư mục `evidence/` và không copy nguyên văn hướng dẫn.

## Thông tin bìa báo cáo
- **Môn học / Lớp:** Điện toán đám mây — `<Điền mã lớp>`
- **Mã đề tài & Tên đề tài:** `P<MaDeTai>` — Containerizing a Web Application and Deploying to Amazon ECS Fargate (Advanced Round)
- **Sinh viên 1:** Võ Thị Hồng Gấm — `24110205` (Hạ tầng & Giám sát)
- **Sinh viên 2:** Trần Ngọc Phương Thùy — `24110346` (Container & Tự động hóa)
- **Giảng viên hướng dẫn:** `<Điền tên GV>`
- **Thời gian thực hiện:** `<Ngày bắt đầu> – <Ngày nộp>`

---

## 1. Introduction (Giới thiệu)
- **Bối cảnh & Vấn đề (Problem):** Khó khăn khi triển khai ứng dụng web theo cách truyền thống trên EC2 (cài đặt môi trường thủ công, khó mở rộng, cấu hình mạng/giám sát rời rạc).
- **Mục tiêu (Goals):** Đóng gói ứng dụng Flask bằng Docker tối ưu, triển khai Multi-AZ trên Amazon ECS Fargate sau ALB, tự động hóa bằng CloudFormation + CodeBuild, giám sát toàn diện bằng CloudWatch/SNS và đánh giá chịu tải/chi phí.
- **Phạm vi & Yêu cầu nâng cao (Scope):**
  1. Alarm + SNS (`HealthyHostCount`, `ALB 5XX`, `ECS CPU/Memory`, `ECR ImageSizeMB`).
  2. Multi-AZ + Failover tự động.
  3. Load Test (`>= 100` concurrent users / 10 phút) + Ghi chú tối ưu chi phí.
  4. CloudFormation 1-command rebuild + CI/CD CodeBuild tự động test `/health`.

## 2. Architecture (Kiến trúc hệ thống)
- **Sơ đồ kiến trúc tổng thể (`diagrams/architecture-v1.png`):** Giải thích luồng request từ Internet -> ALB -> Target Group (IP) -> 2 ECS Fargate Tasks ở 2 AZ (`us-east-1a`, `us-east-1b`), luồng CI/CD (Git -> CodeBuild -> ECR -> ECS), và luồng giám sát (CloudWatch Logs/Metrics/Alarms -> SNS Email).
- **Lý do lựa chọn dịch vụ:** So sánh ECS Fargate vs EC2/EKS, ALB vs NLB, ECR vs Docker Hub.
- **Tuân thủ giới hạn AWS Academy Learner Lab:** Chỉ dùng `us-east-1`, tái sử dụng `LabRole` (không tạo IAM Role), tránh NAT Gateway để tiết kiệm ngân sách, tuân thủ giới hạn vCPU/instance.

## 3. Implementation (Triển khai từng bước & Bằng chứng)
- **3.1 Nền tảng mạng & tài nguyên cơ bản (Tuần 1):** VPC `10.0.0.0/16`, 2 Public Subnets, IGW, Security Groups, ECR (`scanOnPush=true`), S3, Tagging (`Project`, `Owner`).
- **3.2 Đóng gói ứng dụng Container (Tuần 2):** Phân tích `app.py` (`/`, `/health`), tối ưu `Dockerfile` multi-stage + non-root user, kết quả ECR image scan.
- **3.3 Triển khai ECS Fargate & ALB Multi-AZ (Tuần 2–3):** Task Definition (`LabRole`, `awslogs`), ECS Service (`DesiredCount=2`, circuit breaker), chứng minh cân bằng tải qua thay đổi hostname.
- **3.4 Tự động hóa IaC & CI/CD (Tuần 3):** Giải thích tham số hóa `infrastructure/template.yaml` và các pha của `infrastructure/buildspec.yml` (push custom metric `ImageSizeMB` + auto health check).
- *(Đính kèm ảnh chụp có rõ Account ID, Region, ngày giờ từ `evidence/` cho từng phần.)*

## 4. Security (Bảo mật & Tuân thủ Learner Lab)
- **IAM & LabRole:** Nguyên tắc sử dụng `LabRole` cho `ExecutionRoleArn` và `TaskRoleArn` (không tạo IAM user/role trái quy định).
- **Bảo mật mạng:** Least-privilege Security Group (`ALBSecurityGroup` mở port `80` từ `0.0.0.0/0`; `ECSTaskSecurityGroup` chỉ nhận port `5000` từ `ALBSecurityGroup`).
- **Bảo mật Container & Mã nguồn:** Non-root user (`appuser`), `.dockerignore`, ECR `scanOnPush`, `.gitignore` chặn tuyệt đối credentials/`.pem`/`.env`.

## 5. Testing & Monitoring (Kiểm thử & Giám sát)
- **5.1 Giám sát CloudWatch & SNS:** Bảng ngưỡng các Alarm (`HealthyHostCount < 2`, `ALB 5XX >= 5`, `CPU >= 75%`, `Memory >= 80%`, `ImageSizeMB >= 250`), giải thích lý do chọn ngưỡng, ảnh chụp Dashboard & email SNS thực tế.
- **5.2 Kiểm thử Failover (Tuần 2 & 4):** Kịch bản terminate 1 task đang chạy khi `curl` liên tục vào ALB; thời gian phục hồi, zero-downtime và kích hoạt `HealthyHostCountAlarm`.
- **5.3 Kiểm thử CI/CD End-to-End:** Thay đổi phiên bản app, chạy pipeline, xác nhận ECR size check và `curl /health` tự động.
- **5.4 Kiểm thử tải với Locust (`>= 100` users, 10 phút):** Bảng kết quả `p50`, `p95`, `p99`, RPS, tỷ lệ lỗi (`% failure`), đối chiếu biểu đồ CPU/Memory/ALB Latency trong CloudWatch.

## 6. Cost (Chi phí, Tối ưu & Dọn dẹp)
- **6.1 Báo cáo chi phí thực tế:** Ảnh chụp AWS Cost Explorer theo Service và theo Tag (`Project=ECS-Fargate-Advanced`), phân tích chi phí từng thành phần (Fargate vCPU/RAM, ALB, CloudWatch, ECR).
- **6.2 So sánh & Tối ưu chi phí:** So sánh kết quả load test và ước tính chi phí giữa 2 cấu hình Task (`256 CPU / 512 MiB` vs cấu hình lớn/nhỏ hơn), giải pháp không dùng NAT Gateway, log retention 7 ngày, scale về `0` sau mỗi buổi.
- **6.3 Bằng chứng dọn dẹp (Cleanup):** Ảnh chụp kiểm tra sau khi xóa stack CloudFormation, ECR, S3, LogGroup.

## 7. Problems Met & Lessons Learned (Sự cố gặp phải & Bài học)
- Liệt kê các lỗi thật gặp trong quá trình làm (ví dụ: ECS Task không kéo được image ECR, Target Group Unhealthy do sai port/path, CloudFormation `DependsOn` listener, custom metric `ImageSizeMB` không hiển thị do sai dimension/region...) kèm nguyên nhân gốc rễ và cách xử lý.

## 8. Team Contribution & AI Usage Declaration
- Bảng đóng góp tổng hợp 4 tuần (đối chiếu với `docs/Worklog_Template.md`).
- Bảng khai báo sử dụng AI (đối chiếu với `docs/AI_Usage_Declaration.md`).

## 9. References (Tài liệu tham khảo)
- Tài liệu chính thức của AWS (Amazon ECS Fargate, Elastic Load Balancing, CloudFormation, CodeBuild, CloudWatch) và tài liệu môn học.
