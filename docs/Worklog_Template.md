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

### Week 2 (16/12/2026 – 17/12/2026) — Đóng gói Flask, CloudFormation Stack & Triển khai Multi-AZ (ECS/ALB/Logs)
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| 16/12/2026 | Rà soát `app/app.py` (ECS Metadata v4 `AZ`, response time) & `app/Dockerfile` (non-root `appuser`); tạo ECR `ecs-fargate-webapp`, build & push image `v1`/`latest` qua CloudShell và kiểm tra `scanOnPush` | 2.5 | AWS CloudShell, Docker, Amazon ECR (`043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp`) | `app/app.py`, `app/Dockerfile`, `evidence/week2/01-ecr-build-push-scan.png` | Learner Lab chặn tạo IAM Policy kéo ECR chéo tài khoản từ Lab TV2 (`851725230142`, lỗi quyền pull image) -> chuyển sang mô hình chạy độc lập: tạo ECR repo và push image `v1` trên chính Account `0435-8699-1426` để `LabRole` kéo trực tiếp. |
| 16/12/2026 | Cập nhật `infrastructure/template.yaml` (tái sử dụng VPC/Subnets/SGs/Cluster Tuần 1, bỏ NAT & IAM Role); deploy CloudFormation Stack `ecs-fargate-week2` (`CREATE_COMPLETE`) gồm ALB, Target Group `:5000`, Task Definition, ECS Service (`Desired=2`) & LogGroup | 2.5 | AWS CloudFormation (`ecs-fargate-week2`), ALB, Target Group, ECS Fargate (`ecs-project-cluster`), Security Group (`ecs-task-sg`) | `infrastructure/template.yaml`, `evidence/week2/02-cfn-stack-create-complete.png`, `evidence/week2/03-ecs-service-tasks-multiaz.png`, `evidence/week2/04-alb-targetgroup-healthy.png` | `ecs-task-sg` ở Tuần 1 chỉ mở cổng `80` cho smoke test `nginx` -> bổ sung `AWS::EC2::SecurityGroupIngress` mở riêng TCP `5000` từ `ecs-alb-sg` và đặt `DependsOn: ALBListener` cho ECS Service để tránh lỗi Target Group chưa gắn ALB. |
| 17/12/2026 | Kiểm thử cân bằng tải Multi-AZ trên trình duyệt (nhấn F5 đổi luân phiên `us-east-1a` ↔ `us-east-1b`), kiểm tra `/health` bằng `curl`, kiểm tra CloudWatch Logs `/ecs/ecs-project-app` và test Failover (stop 1 task để ECS tự thay thế) | 2.5 | ALB (`ecs-fargate-week2-alb-1657880941.us-east-1.elb.amazonaws.com`), ECS Fargate (`ecs-fargate-week2-service`), CloudWatch Logs (`/ecs/ecs-project-app`) | `evidence/week2/05a-browser-f5-az1.png`, `evidence/week2/05b-browser-f5-az2.png`, `evidence/week2/05c-cli-curl-endpoint-check.png`, `evidence/week2/06a-cloudwatch-logs.png`, `evidence/week2/06b-ecs-failover-recovery.png` | Cần giữ `/health` trả HTTP `200` nhẹ và thiết lập `deregistration_delay=15s` trên Target Group để ALB ngắt kết nối task bị stop nhanh chóng khi kiểm thử failover. |
| 17/12/2026 | Dọn dẹp cuối buổi (`aws cloudformation delete-stack ecs-fargate-week2` -> `DELETE_COMPLETE`), kiểm tra `ecs-project-cluster` về `0` task & `0` ALB; cập nhật tài liệu đối chiếu 2 tài khoản (`Week2_Deployment_and_CrossReview.md`) và Worklog Tuần 2 | 1.5 | AWS CloudFormation, ECS Cluster, ELBv2, Git (local) | `evidence/week2/07-week2-cleanup-budget.png`, `docs/Week2_Deployment_and_CrossReview.md`, `docs/Worklog_Template.md` | ALB và Fargate tính phí theo giờ ngay cả khi không có traffic -> xóa toàn bộ Stack tầng ứng dụng Tuần 2 cuối buổi để bảo toàn ngân sách Lab nhưng vẫn giữ nguyên hạ tầng nền Tuần 1 (`VPC`, Subnets, SGs, Cluster). |
| **Total** | | **9.0** | | | |

### Week 3 (24/12/2026) — Giám sát (CloudWatch Alarms/Dashboard, SNS), Bảo mật & CloudFormation Hạ tầng
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| 24/12/2026 | Nâng cấp `infrastructure/template.yaml` (commit `c42f0fe`) bổ sung SNS Topic/Email, 6 CloudWatch Alarms (`low-healthy-hosts`, `ecs-high-cpu`, `ecs-high-memory`, `alb-target-5xx`, `alb-elb-5xx`, `ecr-image-size`) & Dashboard; deploy stack `ecs-fargate-week3` (`CREATE_COMPLETE`) với image `043586991426.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp:latest` | 2.5 | AWS CloudFormation (`ecs-fargate-week3`), Amazon SNS (`ecs-fargate-week3-alerts`), CloudWatch Alarms & Dashboard (`ecs-fargate-week3-dashboard`), ECS Fargate, ECR | `infrastructure/template.yaml`, commit `c42f0fe`, `evidence/week3/01-cfn-create-complete.png` | Tái sử dụng VPC/Subnets/SGs/Cluster Tuần 1 và `LabRole` (không tạo IAM Role hay NAT Gateway); cấu hình biến `${ClusterName}` và `${ECSService.Name}` chuẩn trong `!Sub` của `DashboardBody` để tránh lỗi tham chiếu tài nguyên khi deploy. |
| 24/12/2026 | Xác nhận SNS Email Subscription (`honpgam098@gmail.com` → `Confirmed`) và kiểm tra hiển thị 4 widget trên CloudWatch Dashboard `ecs-fargate-week3-dashboard` | 1.5 | Amazon SNS (`honpgam098@gmail.com`), Amazon CloudWatch Dashboard (`ecs-fargate-week3-dashboard`) | `evidence/week3/02-sns-confirmed.png`, `evidence/week3/03-cw-dashboard.png` | Ô `TargetResponseTime (p95)` / `ImageSizeMB` hiển thị `No data available` khi mới tạo stack chưa đủ datapoint/custom metric từ CI/CD và trục thời gian mặc định theo UTC -> ghi nhận đúng trạng thái thực tế và đối chiếu mốc giờ UTC (`+7h` sang giờ VN). |
| 24/12/2026 | Kiểm thử kích hoạt Alarm thật: hạ `Desired tasks` của `ecs-fargate-week3-service` từ `2` xuống `1` để `HealthyHostCount < 2` chuyển sang `In alarm` và nhận email cảnh báo `ALARM` từ SNS | 2.0 | ECS Service (`ecs-fargate-week3-service`), CloudWatch Alarm (`ecs-fargate-week3-low-healthy-hosts`), Amazon SNS Email | `evidence/week3/04-alarm-triggered-and-email.png`, `evidence/week3/04b-email-alarm.png` | Template cấu hình cả `AlarmActions` và `OKActions` về `AlertTopic`, nên khi chuyển trạng thái (`INSUFFICIENT_DATA -> OK` hoặc phục hồi) SNS cũng gửi mail thông báo `OK` -> phân biệt rõ mail `ALARM` thực tế và giữ `TreatMissingData: notBreaching` tránh báo giả. |
| 24/12/2026 | Rà soát Security Groups (`ecs-alb-sg` `sg-068cb50bc215af22f` mở TCP 80 từ `0.0.0.0/0`; đối chiếu `ecs-task-sg` `sg-0e56723b10d3f7971`), `LabRole`, không NAT Gateway; xóa stack `ecs-fargate-week3` (`DELETE_COMPLETE`) bảo vệ ngân sách Lab & cập nhật Worklog Tuần 3 | 2.0 | EC2 Security Groups (`sg-068cb50bc215af22f`, `sg-0e56723b10d3f7971`), IAM (`LabRole`), AWS CloudFormation | `evidence/week3/05-sg-tags-compliance.png`, `evidence/week3/06-cleanup-week3.png`, `docs/Worklog_Template.md` | Đảm bảo nguyên tắc least-privilege trên `ecs-task-sg` (chỉ mở từ `ecs-alb-sg`, không mở từ Internet); chạy `delete-stack` xóa sạch stack Tuần 3 cuối buổi để ngắt chi phí ALB/Fargate/Alarms/SNS/Dashboard nhưng giữ lại hạ tầng nền rỗng Tuần 1 (VPC, Subnets, SG, Cluster). |
| **Total** | | **8.0** | | | |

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
| 10/12/2026 | Tổ chức thư mục bằng chứng `evidence/week1/`, cập nhật Worklog và review chéo thông số với TV1 | 1.0 | Git (nhánh `thuy/container-cicd`) | `docs/Worklog_Template.md`| |
| **Total** | | **8.0** | | | |

### Week 2 (17/12/2026) — Đóng gói App, Push ECR `v1`/`v2` & Deploy CloudFormation trên Lab TV2
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| 17/12/2026 | Đọc hiểu `app/app.py` (Metadata v4, `/health`), `app/Dockerfile` (multi-stage, `appuser`), kiểm thử Docker local & tạo hạ tầng nền TV2 trên CloudShell (`ecs-tv2-vpc`, 2 subnets, IGW, RT, 2 SGs, `ecs-tv2-cluster`) | 2.0 | Docker Desktop, VPC, Subnets, SGs, ECS Cluster (`ecs-tv2-cluster`) | `app/app.py`, `app/Dockerfile`, `docs/Week2_Deployment_and_CrossReview.md` | Cần tách độc lập 2 tài khoản (do Learner Lab chặn kéo ECR chéo tài khoản và theo góp ý GV) -> tạo riêng bộ hạ tầng nền TV2 trên `8517-2523-0142`; gặp pager `less` (`HELP`/`(END)`) trên CloudShell -> tắt bằng `export AWS_PAGER=""`. |
| 17/12/2026 | Cài AWS CLI v2 trên Windows, build & push Flask image (`v1`, `v2`, `latest`) lên ECR `851725230142` và kiểm tra kết quả `scanOnPush` | 2.5 | AWS CLI, Docker Desktop, Amazon ECR (`851725230142.dkr.ecr.us-east-1.amazonaws.com/ecs-fargate-webapp`) | `evidence/week2/08a-ecr-images-list-tv2.png`, `evidence/week2/08b-ecr-scan-v1.png` | Notepad lưu nhầm thành `credentials.txt` -> đổi tên thành `credentials`; Docker Desktop v29 mặc định push `Image Index` khiến ECR không tự quét `scanOnPush` -> build lại với `--provenance=false` để ra `Type: Image` (`49.38 MB`) và xem được đầy đủ scan findings (`0 Critical, 17 High, 12 Medium, 3 Low`). |
| 17/12/2026 | Deploy Stack CloudFormation `infrastructure/template.yaml` (`ecs-fargate-week2-tv2`), kiểm thử Multi-AZ (`us-east-1a` ↔ `us-east-1b`), `/health`, CloudWatch Logs và xóa Stack cuối buổi (`DELETE_COMPLETE`) | 2.5 | CloudFormation (`ecs-fargate-week2-tv2`), ALB, Target Group `:5000`, ECS Fargate (`2/2`), CloudWatch Logs (`/ecs/ecs-project-app`) | `evidence/week2/09-cfn-stack-create-complete.png`, `10-ecs-service-tasks-multiaz.png`, `11-alb-targetgroup-healthy.png`, `12a-browser-f5-az1.png`, `12b-browser-f5-az2.png`, `13-cloudwatch-logs.png`, `14-week2-cleanup-budget-tv2.png` | Giao diện CloudWatch mới đổi `Log groups` thành `Log Management` -> tìm đúng log stream `c0fb7418c3ae4eb582d0b55e76658833`; xóa Stack cuối buổi (`DELETE_COMPLETE`) về `0` task & `0` ALB để bảo toàn ngân sách Lab. |
| 17/12/2026 | Đối chiếu Resource ID giữa 2 tài khoản (`0435-8699-1426` ↔ `8517-2523-0142`), review chéo `template.yaml` / bằng chứng TV1 và cập nhật Worklog Tuần 2 | 1.0 | Git (nhánh `thuy/container-cicd`) | `docs/Week2_Deployment_and_CrossReview.md`, `docs/Worklog_Template.md` | Tổng hợp đầy đủ ID từng tài khoản và toàn bộ 9 tệp ảnh trong `evidence/week2/`. |
| **Total** | | **8.0** | | | |

### Week 3 (24/12/2026 – 25/12/2026) — Storage/ECR IaC, CI/CD GitHub Actions, Custom Metric & Locust Dry-Run
| Date | Task performed | Hours | AWS services / resources | Evidence (link / file) | Problems & how solved |
| --- | --- | --- | --- | --- | --- |
| 24/12/2026 – 25/12/2026 | Rà soát `infrastructure/template.yaml` Tuần 3 (SNS, 6 Alarms, Dashboard), tạo `infrastructure/storage-ecr.yaml` (S3 + ECR `scanOnPush=true` + Lifecycle), chạy `validate-template` & deploy stack thử `ecs-fargate-cicd-storage-tv2` rồi xóa sạch | 1.5 | AWS CloudFormation (`ecs-fargate-cicd-storage-tv2`), S3 (`ecs-fargate-adv-artifacts-cfn-851725230142`), ECR (`ecs-fargate-webapp-cfn`) | `infrastructure/storage-ecr.yaml`, commit `122c2af`, `evidence/week3/07-cfn-storage-ecr.png` | Tránh trùng tên với ECR/S3 Tuần 1 đang chứa image `v1`/`v2` -> tham số hóa `RepositoryName`/`ArtifactBucketName` với hậu tố `-cfn` khi test deploy rồi xóa stack sau khi chụp ảnh. |
| 25/12/2026 | Dựng pipeline `.github/workflows/ci-cd.yml` theo đặc tả `buildspec.yml` tương thích `LabRole`; deploy `ecs-fargate-week3-tv2` làm đích, xác nhận SNS Email, cấu hình 8 GitHub Secrets & chạy pipeline xanh (`3m 51s`): build/push ECR, đẩy custom metric `ImageSizeMB` (`47.14 MB` trên Dashboard), `ecs update-service` & auto `curl /health` | 3.0 | GitHub Actions, AWS CloudFormation (`ecs-fargate-week3-tv2`), Amazon ECR, CloudWatch Metrics/Dashboard (`Custom/ECS-CI-CD` / `ImageSizeMB`), ECS Fargate, ALB, SNS | `.github/workflows/ci-cd.yml`, commit `122c2af`, `1a2e29a`, `evidence/week3/08-cicd-pipeline-success.png`, `evidence/week3/09-cw-custom-metric-imagesize.png` | Learner Lab chặn `CodeBuild` (`codebuild:ListProjects` `AccessDenied`) và `iam:CreateRole` -> chuyển sang GitHub Actions dùng AWS Session Credentials tạm trong Secrets; merge PR `#3` vào `main` để kích hoạt nút `Run workflow`. |
| 25/12/2026 | Kiểm tra kết quả `scanOnPush` của image `latest` (`49.43 MB`) do pipeline đẩy lên, xác nhận smoke test `appuser` (non-root) trong CI và rà soát không lộ AWS credentials/secret vào image hoặc Git | 1.5 | Amazon ECR (`ecs-fargate-webapp:latest`), Docker, GitHub Secrets | `evidence/week3/10-ecr-scan-security.png`, `.gitignore`, `app/.dockerignore` | `scanOnPush` báo `2 Critical` (`CVE-2026-151128`, `CVE-2026-151129`), `5 High`, `9 Medium` đều nằm trong gói hệ điều hành `perl::5.40.1-6+deb13u1` của base image `python:3.12-slim` (không nằm trong app Python); ghi nhận trung thực để theo dõi cập nhật base image. |
| 25/12/2026 | Cài Locust và chạy thử tải nhỏ (`15` users, `1m` -> `641` reqs, `0%` lỗi, `p50=300 ms`, `p95=420 ms`, `p99=1500 ms`) vào ALB; xóa stack `ecs-fargate-week3-tv2` (`DELETE_COMPLETE`, `0` tasks, `0` ALB) & cập nhật Worklog Tuần 3 | 2.0 | Locust, ALB (`ecs-fargate-week3-tv2-alb-88619468.us-east-1.elb.amazonaws.com`), AWS CloudFormation, ECS Cluster (`ecs-tv2-cluster`) | `load-test/locustfile.py`, `evidence/week3/11-locust-dryrun.png`, `evidence/week3/12-week3-cleanup.png`, `docs/Worklog_Template.md` | Xóa stack ngay cuối buổi để bảo toàn ngân sách Lab; các output `.csv`/`.html` tạm của Locust được chặn bởi `.gitignore`. |
| **Total** | | **8.0** | | | |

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
