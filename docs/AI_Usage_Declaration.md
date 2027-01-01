# Appendix B – Khai Báo Sử Dụng Công Cụ AI (AI Usage Declaration)

> **Quy định học thuật:** Nhóm cam kết mọi cấu hình triển khai trên AWS Academy Learner Lab, mã nguồn kiểm thử, số liệu đo đạc thực tế, ảnh chụp bằng chứng và nội dung thuyết minh cuối kỳ đều do hai thành viên trực tiếp thực hiện, kiểm chứng và chịu trách nhiệm. Công cụ AI chỉ được dùng ở vai trò hỗ trợ tham khảo kỹ thuật, gợi ý khung tài liệu và rà soát lỗi.

---

## 1. Bảng kê khai chi tiết theo hạng mục công việc

| Hạng mục / Tệp liên quan | Công cụ AI sử dụng | Mục đích & Phạm vi hỗ trợ của AI | Phần sinh viên tự thực hiện, hiệu chỉnh & kiểm chứng |
| --- | --- | --- | --- |
| **Cấu trúc thư mục & khung tài liệu báo cáo** (`README.md`, `docs/*`) | Gemini (Antigravity) | Gợi ý cấu trúc thư mục nộp bài, bố cục khung báo cáo cuối kỳ và bảng Worklog | Rà soát lại toàn bộ cấu trúc, lược bỏ các phần dư thừa, tự viết nội dung kỹ thuật và điền ngày/giờ/minh chứng thực tế từng tuần |
| **Tài liệu thông số Tuần 1 & Đối chiếu Tuần 2, 4** (`docs/Week1_Parameters_and_LabRole.md`, `docs/Week2_Deployment_and_CrossReview.md`, `docs/Week4_Deployment_and_CostComparison.md`) | Gemini (Antigravity) | Định dạng khung bảng Markdown tổng hợp thông số hạ tầng và đối chiếu hai tài khoản | Tự đối chiếu từng Resource ID (`vpc-0660fe5fd4e6a5ff1`, Subnets, SGs, `LabRole` ARN), kiểm tra giới hạn thực tế của Learner Lab (`iam:CreateRole` và `CodeBuild` bị chặn, không kéo ECR chéo tài khoản) và nhập số liệu thực đo từ AWS Console / Cost Explorer |
| **Sơ đồ kiến trúc & CI/CD** (`diagrams/architecture-v1.drawio`, `diagrams/cicd-flow-v1.drawio`, `diagrams/architecture-final.drawio`, `diagrams/cicd-flow-final.drawio`) | Gemini (Antigravity) | Gợi ý ý tưởng bố cục, sinh khung XML bản thảo trên draw.io và hỗ trợ cập nhật bản `-final` | Tự kiểm tra thực tế và cập nhật bản `-final` khớp 100% triển khai: chuyển CI/CD từ CodeBuild sang GitHub Actions ngoài AWS, sửa cổng Target Group `:5000`, LogGroup `/ecs/ecs-project-app`, chỉnh vị trí `SNS Email Alert` tránh cắt đường nối, xuất file `.png` |
| **Ứng dụng Flask & Dockerfile** (`app/app.py`, `app/Dockerfile`, `app/requirements.txt`) | Gemini (Antigravity) | Gợi ý khung mã Flask `/`, `/health` và cấu trúc `Dockerfile` multi-stage non-root | Tự kiểm thử Docker local (`appuser`), phát hiện lỗi Docker Desktop v29 đẩy `Image Index` khiến ECR không chạy `scanOnPush` nên tự bổ sung cờ `--provenance=false`, đọc và xác minh metadata ECS v4 (`AvailabilityZone`, `Container IP`) trên ALB thật |
| **CloudFormation Template & Giám sát** (`infrastructure/template.yaml`, `infrastructure/storage-ecr.yaml`) | Gemini (Antigravity) | Gợi ý cú pháp tài nguyên CloudFormation (`ECS::Service`, `CloudWatch::Alarm`, `Dashboard`) theo tham số hóa | Tự loại bỏ `IAM::Role` và `NAT Gateway` cho phù hợp ngân sách/quyền Learner Lab; bổ sung `SecurityGroupIngress` cổng `5000`, đặt `DependsOn`, tự cấu hình ngưỡng 6 Alarms/Dashboard, triển khai trên AWS CloudShell/Console và kiểm chứng kích hoạt Alarm `low-healthy-hosts` + email SNS thật |
| **Quy trình CI/CD & Load Test** (`.github/workflows/ci-cd.yml`, `load-test/locustfile.py`) | Gemini (Antigravity) | Gợi ý khung workflow GitHub Actions thay thế cho `buildspec.yml` và kịch bản Locust cơ bản | Tự đối chiếu quyền `LabRole` / Learner Lab (`CodeBuild` bị chặn), cấu hình 8 GitHub Secrets bảo mật, chạy pipeline deploy thật (`ImageSizeMB = 47.14 MB`), theo dõi `scanOnPush`, tự chạy Locust `>= 100` users trong `10` phút và thu thập số liệu hiệu năng thực tế |

---

## 2. Xác nhận trách nhiệm tác giả (Authorship Confirmation)

- Không sao chép khóa truy cập, `.pem`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` hay `AWS_SESSION_TOKEN` vào mã nguồn, tài liệu hoặc lịch sử Git.
- Toàn bộ kết quả kiểm thử trong `evidence/week1/` đến `evidence/week4/` đều được chụp trực tiếp từ phiên AWS Academy Learner Lab của hai thành viên với đầy đủ Account ID (`0435-8699-1426` và `8517-2523-0142`), Region (`us-east-1`) và thời gian thực tế.

| Thành viên | MSSV | Vai trò | Xác nhận |
| --- | :---: | --- | :---: |
| Võ Thị Hồng Gấm | `24110205` | Infrastructure, Monitoring & Cost | *Đã rà soát & xác nhận* |
| Trần Ngọc Phương Thùy | `24110346` | Container, CI/CD & Load Test | *Đã rà soát & xác nhận* |
