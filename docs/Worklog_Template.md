# Appendix A – Weekly Worklog Template (4 Tuần)

> **Quy định Student Guide:**
> - Mỗi sinh viên phải làm việc **tối thiểu 8.0 giờ/tuần** (tổng tối thiểu 32 giờ/người, 64 giờ/nhóm).
> - Ghi rõ bằng chứng (`evidence/weekX/...` hoặc commit hash Git) và các lỗi thực tế đã gặp + cách xử lý để phục vụ **Authorship Check**.
> - Các dòng ví dụ bên dưới cần được thay thế/cập nhật bằng ngày, giờ và bằng chứng thực tế khi nhóm triển khai trên AWS Learner Lab.

---

### Thành viên 1: Võ Thị Hồng Gấm (MSSV: 24110205) — Vai trò: Infrastructure & Monitoring

| Giai đoạn | Đầu việc thực hiện | Số giờ | Kết quả / Minh chứng (Evidence) |
| :--- | :--- | :---: | :--- |
| Buổi 1 | Nghiên cứu đề bài đồ án, kiểm tra giới hạn AWS Academy Learner Lab (`us-east-1`, quyền `LabRole`) và khởi tạo cấu trúc Git repository của nhóm | 2.0h | Repo Git chuẩn cấu trúc; `evidence/week1/01-iam-labrole.png` |
| Buổi 2 | Dựng hạ tầng mạng Multi-AZ trên VPC (`ecs-project-vpc`, 2 Public Subnets `1a`/`1b`, IGW, Route Table, 2 Security Groups `ecs-alb-sg` & `ecs-task-sg`, gắn đủ tag `Project` & `Owner`) | 2.5h | `evidence/week1/02-vpc-subnets.png`, `03-route-table.png`, `04-security-groups.png` |
| Buổi 3 | Tạo ECS Cluster (`ecs-project-cluster`), Task Definition, Target Group, ALB và chạy smoke test 2 tasks đa vùng; scale về 0 và xóa ALB/Target Group sau khi test để giữ ngân sách Lab | 2.5h | `evidence/week1/05-ecs-tasks-running.png`, `06-alb-nginx-browser.png`, `07-cleanup-ecs-zero.png` |
| Buổi 4 | Tổng hợp thông số hạ tầng Tuần 1 (`Week1_Parameters_and_LabRole.md`), vẽ sơ đồ kiến trúc v1 (`architecture-v1.png`) và cập nhật Worklog / AI Usage Declaration | 2.0h | `docs/Week1_Parameters_and_LabRole.md`, `diagrams/architecture-v1.png` |
| **Tổng Tuần 1** | **Hoàn tất hạ tầng nền Multi-AZ, kiểm thử ECS Fargate + ALB và dọn dẹp tài nguyên** | **9.0h** |

* **Ghi chú kỹ thuật & xử lý vấn đề Tuần 1:** Sử dụng mô hình 2 Public Subnets + IGW kèm `AssignPublicIp: ENABLED` thay cho NAT Gateway để tiết kiệm chi phí Lab, đồng thời cấu hình `ecs-task-sg` chỉ mở cổng 80 cho `ecs-alb-sg` để đảm bảo an toàn; dọn dẹp ALB và scale service về 0 ngay sau khi kiểm thử.

### Week 2 (from ____/____ to ____/____) — Triển khai tính năng lõi (ECS/ALB/Logs)
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| ____/____ | Cấu hình Task Definition (`LabRole`, `awslogs`) & ECS Service 2 tasks đa AZ sau ALB | 4.0 | ECS Fargate, ALB, CloudWatch Logs | `evidence/week2/ecs-service.png` | |
| ____/____ | Tích hợp Image URI từ TV2, kiểm tra truy cập ALB thấy hostname đổi theo task | 2.5 | ALB, Target Group, ECS | `evidence/week2/alb-roundrobin.png` | |
| ____/____ | Test failover: terminate 1 task, theo dõi ECS tự thay thế & scale service về 0 cuối buổi | 2.5 | ECS, CloudWatch Logs | `evidence/week2/failover-w2.png` | |
| ____/____ | Review chéo `Dockerfile` / `app.py` của TV2 và cập nhật tài liệu bằng chứng | 1.5 | Git, Docker | Commit `...` | |
| **Total** | | **≥ 8.0** | | | |

### Week 3 (from ____/____ to ____/____) — Giám sát, Bảo mật & CloudFormation Hạ tầng
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| ____/____ | Tạo SNS Topic + đăng ký email; cấu hình CloudWatch Alarms (HealthyHost, 5xx, CPU, Memory) & Dashboard | 4.0 | SNS, CloudWatch Alarms & Dashboard | `evidence/week3/cw-alarms.png` | |
| ____/____ | Rà soát least-privilege Security Groups (`ALB -> Task`), tags `Project`/`Owner`, `LabRole` | 1.5 | EC2 SG, IAM `LabRole` | `evidence/week3/sg-review.png` | |
| ____/____ | Viết & tham số hóa CloudFormation stack hạ tầng (`template.yaml`), ghép tham số với TV2 | 4.0 | CloudFormation | `infrastructure/template.yaml`; Commit `...` | |
| ____/____ | Chốt tài khoản demo chính thức & phối hợp chạy thử full stack bằng 1 lệnh CloudFormation | 2.0 | CloudFormation | `evidence/week3/cfn-stack-complete.png` | |
| **Total** | | **≥ 8.0** | | | |

### Week 4 (from ____/____ to ____/____) — Kiểm thử tổng thể, Chi phí, Dọn dẹp & Báo cáo
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| ____/____ | Chạy lại stack từ đầu trên tài khoản demo, test kích hoạt từng Alarm -> nhận email SNS, demo failover | 3.0 | CloudFormation, SNS, ECS, ALB | `evidence/week4/failover-sns.png` | |
| ____/____ | Theo dõi CloudWatch Dashboard (CPU/Mem, ALB latency) trong lúc TV2 chạy Locust 10 phút | 2.5 | CloudWatch | `evidence/week4/cw-during-loadtest.png` | |
| ____/____ | Thử cấu hình task nhỏ/khác để so sánh hiệu năng & chi phí; thu thập Cost Explorer theo service/tag | 2.5 | Cost Explorer, ECS Fargate | `evidence/week4/cost-explorer.png` | |
| ____/____ | Dọn dẹp toàn bộ tài nguyên (scale 0, delete stack) & viết báo cáo phần Hạ tầng/Giám sát/Chi phí + quay demo | 4.0 | CloudFormation, ECS, ALB | `evidence/week4/cleanup-proof.png` | |
| **Total** | | **≥ 8.0** | | | |

---

## Thành viên 2: Trần Ngọc Phương Thùy (`24110346`) — Container & Tự động hóa

### Week 1 (10/12/2026) — Nền tảng Container & CI/CD
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| 10/12/2026 | Nghiên cứu Docker multi-stage/non-root, ECR, CodeBuild/CodePipeline, CloudFormation và Locust dựa trên khung repo | 2.5 | ECR, CodeBuild, CloudFormation, Docker, Locust | `app/Dockerfile`, `infrastructure/buildspec.yml`, `infrastructure/template.yaml`, `load-test/locustfile.py` | Chưa có nền tảng ban đầu -> đọc đối chiếu trực tiếp từng file mẫu với giải thích chi tiết |
| 10/12/2026 | Kiểm tra quyền Lab (`851725230142`), `LabRole`, `LabInstanceProfile` và các dịch vụ phụ trách trên CloudShell | 1.5 | IAM (`LabRole`), CloudShell, ECR, S3, CFN, CodeBuild, CodePipeline | `evidence/week1/08-labrole-instanceprofile.png`, `evidence/week1/09-services-permissions.png` | `aws configure get region` ban đầu trống -> chạy `aws configure set region us-east-1`. Phát hiện `codebuild:ListProjects` và `iam:CreateRole` bị `AccessDenied` trong Learner Lab -> đã chụp bằng chứng & lên phương án dự phòng dùng GitHub Actions/Runner cho Tuần 3 |
| 10/12/2026 | Tạo S3 artifact bucket (bật Block Public Access) và ECR repo rỗng (`scanOnPush=true`), gắn đủ tag `Project`/`Owner` | 1.5 | S3 (`ecs-fargate-adv-artifacts-851725230142`), ECR (`ecs-fargate-webapp`) | `evidence/week1/10-s3-bucket-setup.png`, `evidence/week1/11-ecr-repo-setup.png` | Đặt tên S3 bucket kèm Account ID để đảm bảo duy nhất toàn cầu |
| 10/12/2026 | Thiết kế sơ đồ luồng CI/CD (`cicd-flow-v1`) và bổ sung bảng tham số chung, bảng phân quyền Lab vào tài liệu nhóm | 1.5 | Draw.io, Docs | `diagrams/cicd-flow-v1.drawio`, `diagrams/cicd-flow-v1.png`, `docs/Week1_Parameters_and_LabRole.md` | Cập nhật thêm lưu ý fallback khi CodeBuild bị chặn trong Learner Lab |
| 10/12/2026 | Tổ chức thư mục bằng chứng `evidence/week1/`, cập nhật Worklog/AI Declaration và review chéo thông số với TV1 | 1.0 | Git (nhánh `thuy/container-cicd`) | `docs/Worklog_Template.md`, `docs/AI_Usage_Declaration.md` | |
| **Total** | | **8.0** | | | |

### Week 2 (from ____/____ to ____/____) — Đóng gói App & Đẩy Image lên ECR
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| ____/____ | Viết Flask app (`/` và `/health` trả hostname), `.dockerignore` và `Dockerfile` multi-stage non-root | 3.5 | Docker | `app/app.py`, `app/Dockerfile` | |
| ____/____ | Build image trên CloudShell/EC2, kiểm tra local `/health`, push ECR tag `v1`, `v2` & xem image scan | 3.5 | CloudShell, ECR | `evidence/week2/ecr-push-scan.png` | |
| ____/____ | Triển khai thử end-to-end trên Lab cá nhân (`ECR -> ECS -> ALB`) & kiểm tra qua ALB DNS | 3.0 | ECR, ECS, ALB | `evidence/week2/e2e-tv2.png` | |
| ____/____ | Review chéo Task Definition của TV1 & cập nhật bằng chứng, worklog | 1.5 | Git | Commit `...` | |
| **Total** | | **≥ 8.0** | | | |

### Week 3 (from ____/____ to ____/____) — CI/CD, Custom Metric & Locust Script
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| ____/____ | Xây dựng `buildspec.yml`: build -> push ECR -> kiểm tra image size -> `put-metric-data` (`ImageSizeMB`) | 3.5 | CodeBuild, ECR, CloudWatch | `infrastructure/buildspec.yml` | |
| ____/____ | Tích hợp bước deploy ECS (`update-service`) và auto health test (`curl /health`) trong pipeline | 3.0 | CodeBuild, ECS, ALB | `evidence/week3/codebuild-success.png` | |
| ____/____ | Kiểm tra bảo mật image, rà soát không lộ secret trong Git/image, phối hợp ghép CloudFormation | 2.0 | ECR Scan, Git | `evidence/week3/ecr-scan-clean.png` | |
| ____/____ | Viết & chạy thử kịch bản Locust (`load-test/locustfile.py`) | 2.5 | Locust | `load-test/locustfile.py` | |
| **Total** | | **≥ 8.0** | | | |

### Week 4 (from ____/____ to ____/____) — Load Test, CI/CD Verification, Cleanup & Báo cáo
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| ____/____ | Test pipeline với 1 thay đổi code, xác nhận auto health test & chạy vòng lặp `curl` khi TV1 test failover | 2.5 | CodeBuild, ECS, ALB | `evidence/week4/cicd-redeploy.png` | |
| ____/____ | Chạy Locust load test (`>= 100` concurrent users, 10 phút), thu thập `p50/p95/p99` và tỷ lệ lỗi | 3.0 | Locust, ALB, ECS | `evidence/week4/locust-report.png` | |
| ____/____ | Hỗ trợ số liệu load test cho bản so sánh chi phí & dọn dẹp ECR/S3/CodeBuild/LogGroup | 2.5 | ECR, S3, CodeBuild | `evidence/week4/ecr-cleanup.png` | |
| ____/____ | Viết báo cáo phần Container/CI-CD/IaC/Load Test, hoàn thiện AI Usage Declaration & quay video demo | 4.0 | Git, Docs | Commit `...` | |
| **Total** | | **≥ 8.0** | | | |

---

## Team Contribution Summary (Tổng hợp đóng góp 4 tuần)

| Student | Main responsibilities | Total hours (4 weeks) | Signature |
| --- | --- | --- | --- |
| Võ Thị Hồng Gấm (`24110205`) | Kiến trúc mạng VPC/Multi-AZ, Security Groups, ALB, ECS Fargate, CloudWatch Alarms/Dashboard, SNS, Phân tích chi phí & Cleanup | `>= 32h` (`__h`) | |
| Trần Ngọc Phương Thùy (`24110346`) | Ứng dụng Flask, Dockerfile multi-stage non-root, ECR & Image Scan, CodeBuild CI/CD (`buildspec.yml` + custom metric), Locust Load Test | `>= 32h` (`__h`) | |

> *We declare that this project is our own work, carried out in our AWS Learner Lab account, and that all AI assistance and external sources are acknowledged in Appendix B.*
