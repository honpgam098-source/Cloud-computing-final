# Báo cáo Tuần 4
## Containerizing a Web Application and Deploying to Amazon ECS Fargate (vòng nâng cao)

- **Repository:** [Cloud-computing-final](https://github.com/honpgam098-source/Cloud-computing-final)
- **Tài liệu tổng hợp Tuần 4 & FinOps:** [Week4_Deployment_and_CostComparison.md](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/docs/Week4_Deployment_and_CostComparison.md)
- **Nhật ký làm việc (Worklog):** [Worklog_Template.md](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/docs/Worklog_Template.md)
- **Khai báo sử dụng AI:** [AI_Usage_Declaration.md](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/docs/AI_Usage_Declaration.md)
- **Sơ đồ kiến trúc & CI/CD hoàn chỉnh:** [architecture-final.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/diagrams/architecture-final.png) | [cicd-flow-final.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/diagrams/cicd-flow-final.png)
- **Minh chứng Tuần 4:** [Thư mục evidence/week4](https://github.com/honpgam098-source/Cloud-computing-final/tree/main/evidence/week4)
- **Video demo:** [(Google Drive)](https://drive.google.com/drive/folders/1Qg8vFbpemirudZs-vWSBuGk6VdJGOIUD?hl=vi)

---

## 1. Các commit minh chứng Tuần 4
- [`d9eb522`](https://github.com/honpgam098-source/Cloud-computing-final/commit/d9eb522) (`ThuyPhuong`): `feat(week4): update final README, diagrams and TV2 load-test/CI-CD evidence` — cập nhật `README.md`, sơ đồ `architecture-final` / `cicd-flow-final` và bổ sung ảnh CI/CD, Locust `120` users (`256/512` & `512/1024`).
- [`8a104f3`](https://github.com/honpgam098-source/Cloud-computing-final/commit/8a104f3) (`Thùy Phương`): `Merge pull request #5 from honpgam098-source/thuy/container-cicd` — gộp phần thực hành Tuần 4 của TV2 vào nhánh `main`.
- [`502c4cc`](https://github.com/honpgam098-source/Cloud-computing-final/commit/502c4cc) (`Honggam`): `docs(week4): add TV1 evidence, worklog, AI declaration and FinOps summary` — bổ sung 6 ảnh bằng chứng Tuần 4 của TV1 (`01`, `03`, `05`, `06b`, `07`, `08`), cập nhật `Worklog_Template.md`, tạo `AI_Usage_Declaration.md` và `Week4_Deployment_and_CostComparison.md`.

---

## 2. Thành viên 1: Võ Thị Hồng Gấm
**MSSV:** `24110205` — **Tổng thời gian Tuần 4 theo worklog:** `8,0` giờ *(Tổng 4 tuần: `34,0` giờ = `9,0 + 9,0 + 8,0 + 8,0`)* | **Tài khoản AWS hợp nhất:** `0435-8699-1426` (`us-east-1`)

- **Triển khai stack hợp nhất trên 1 tài khoản — 2,0 giờ (`31/12/2026`):** Deploy lại [template.yaml](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/infrastructure/template.yaml) với stack `ecs-fargate-week4` (`256 CPU / 512 MiB`, `DesiredCount=2`, `ImageUri=...:latest`), tái sử dụng hạ tầng nền Tuần 1 (`ecs-project-vpc`, 2 Public Subnets, SGs, `ecs-project-cluster`, `LabRole`), xác nhận SNS email (`ecs-fargate-week4-alerts`) và cấu hình 8 GitHub Secrets cho pipeline CI/CD. Minh chứng: [01-unified-cfn-create-complete.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/01-unified-cfn-create-complete.png).
- **Giám sát CloudWatch Dashboard, đối chiếu cấu hình `512/1024` và thu thập Cost Explorer — 2,5 giờ (`31/12/2026`):**
  - Theo dõi Dashboard `ecs-fargate-week4-dashboard` suốt 10 phút tải chính thức trên `256/512` (`13:15–13:25 UTC`): lưu lượng `~5,73K requests/phút`, `CPUUtilization` đạt đỉnh `62,85%` (dưới ngưỡng `75%`), `MemoryUtilization ~14%`, `HealthyHostCount = 2/2`, `0` lỗi `5XX`, `TargetResponseTime (p95) ~11,2 ms` và custom metric `ImageSizeMB = 47,14 MB`.
  - Cập nhật stack nâng lên `512 CPU / 1024 MiB` (`13:38–13:42 UTC`) dưới mức tải tương đương (`~5,7K req/phút`): `CPUUtilization` giảm còn `~31,48%` (một nửa), `MemoryUtilization` giảm một nửa, `0` lỗi `5XX`.
  - Chụp AWS Cost Explorer tháng `12/2026` trên tài khoản `0435-8699-1426`. Minh chứng: [05-cw-dashboard-during-loadtest.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/05-cw-dashboard-during-loadtest.png), [06b-dashboard-512-1024.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/06b-dashboard-512-1024.png), [07-cost-explorer-service-and-tag.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/07-cost-explorer-service-and-tag.png).
- **Kiểm thử Failover trực tiếp và xác minh Email SNS thật — 1,5 giờ (`01/01/2027`):** Dừng nóng task ECS đang chạy (`2c7920fa32754b66a210400e82c35184`, `Exit code 0`) trong khi chạy vòng lặp `curl` 2 giây/lần vào `http://ecs-fargate-week4-alb-1209649307.us-east-1.elb.amazonaws.com/?format=json` -> các request vẫn trả `HTTP 200` luân phiên giữa `us-east-1a` (`10.0.1.70`) và `us-east-1b` (`10.0.2.221`). Alarm `ecs-fargate-week4-low-healthy-hosts` chuyển `OK -> ALARM` (`1,0 < 2,0` lúc `04:24:00 UTC`) và gửi email SNS thật lúc `04:27:41 UTC` (`11:27 UTC+0700`). Minh chứng: [03-failover-curl-and-sns-alarm.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/03-failover-curl-and-sns-alarm.png).
- **Quay Video Demo hợp nhất, dọn dẹp stack và hoàn thiện hồ sơ — 2,0 giờ (`01/01/2027`):** Quay Video Demo qua Google Meet cùng TV2 trước khi xóa tài nguyên; xóa stack `ecs-fargate-week4` qua CloudShell đạt `DELETE_COMPLETE` lúc `11:28:14 UTC+0700`; tạo `AI_Usage_Declaration.md`, `Week4_Deployment_and_CostComparison.md` và cập nhật `Worklog_Template.md`. Minh chứng: [08-final-cleanup-all-accounts.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/08-final-cleanup-all-accounts.png).

---

## 3. Thành viên 2: Trần Ngọc Phương Thùy
**MSSV:** `24110346` — **Tổng thời gian Tuần 4 theo worklog:** `8,0` giờ *(Tổng 4 tuần: `32,0` giờ = `8,0 + 8,0 + 8,0 + 8,0`)*

- **Hoàn thiện sơ đồ kiến trúc/CI-CD cuối và tài liệu triển khai — 1,5 giờ (`31/12/2026`):** Cập nhật [README.md](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/README.md) phù hợp mô hình hợp nhất và hoàn thiện bộ sơ đồ [architecture-final.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/diagrams/architecture-final.png), [cicd-flow-final.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/diagrams/cicd-flow-final.png) phản ánh đúng kiến trúc thực tế dùng GitHub Actions thay `CodeBuild`.
- **Kiểm chứng CI/CD End-to-End vào tài khoản hợp nhất — 2,0 giờ (`31/12/2026`):** Kích hoạt workflow [ci-cd.yml](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/.github/workflows/ci-cd.yml) (`CI/CD Deploy ECS Fargate #2`, chạy `3m 50s`) đẩy image `week4-demo-d4e0387-20261231130843`, gửi custom metric `ImageSizeMB = 47,14 MB` (`< 250 MB`), rolling update ECS Service và xác minh container mới chạy tại `us-east-1a` (`10.0.1.118`, `1,754 ms`). Minh chứng: [02-cicd-unified-deploy-success.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/02-cicd-unified-deploy-success.png).
- **Thực hiện Load Test chính thức với Locust — 3,0 giờ (`31/12/2026`, các phép đo mới của Tuần 4):**
  - **Cấu hình chuẩn (`256 CPU / 512 MiB`, `20:15:29 – 20:25:28 UTC+7`, `9m 58s`, `120` concurrent users):** **`56,184` requests** (`GET /`: `42,293`, `GET /health`: `13,891`), thông lượng **`93,8 RPS`**, chỉ **`1` lỗi** (`HTTP 502` lúc `8:19:02 PM`, tỷ lệ lỗi `~0,002%`, thành công `99,998%`); độ trễ client-side: `p50 = 260 ms`, `p95 = 300 ms`, `p99 = 470 ms`. Minh chứng: [04a-locust-100users-10m-report.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/04a-locust-100users-10m-report.png), [04b-locust-100users-10m-report.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/04b-locust-100users-10m-report.png).
  - **Cấu hình nâng (`512 CPU / 1024 MiB`, `20:37:52 – 20:42:52 UTC+7`, `4m 59s`, `120` concurrent users):** **`27,912` requests** (`GET /`: `21,013`, `GET /health`: `6,899`), thông lượng **`93,18 RPS`**, **`0` lỗi (`0%`)**; độ trễ client-side: `p50 = 250 ms`, `p95 = 270 ms`, `p99 = 520 ms`. Minh chứng: [06a-locust-512-1024.png](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/evidence/week4/06a-locust-512-1024.png).
- **Trình bày Video Demo & đối chiếu số liệu cuối kỳ — 1,5 giờ (`01/01/2027`):** Trình bày phần Mở đầu, Ý tưởng, 2 Sơ đồ, Docker/CI-CD, Locust `120` users và luồng `curl` lúc Failover trong Video Demo cùng TV1; rà soát tài khoản phụ `8517-2523-0142`.

---

## 4. Chi phí, So sánh cấu hình & Trạng thái dọn dẹp tài nguyên

### 4.1. So sánh hiệu năng – chi phí (`256/512` vs `512/1024`)
- Với cùng mức tải `120` users (`~93–94 RPS` / `~5,73K req/phút`), độ trễ phía client gần tương đương (`p95 = 300 ms` vs `270 ms`, phần lớn đến từ RTT đường truyền Internet từ Việt Nam đến `us-east-1`, trong khi ALB xử lý server-side `~11,2 ms`).
- Phía server ECS, nâng lên `512/1024` giúp `CPUUtilization` giảm một nửa (`~62,85%` -> `~31,48%`), nhưng chi phí Fargate (`us-east-1`) tăng gấp đôi (từ `~$0,0247/giờ` lên `~$0,0494/giờ` cho 2 tasks). Vì `256/512` vẫn giữ CPU dưới ngưỡng cảnh báo `75%` và phục vụ `99,998%` thành công, nhóm chọn **`256 CPU / 512 MiB` là cấu hình tối ưu chi phí nhất** cho tải hiện tại.

### 4.2. Chi phí thực tế AWS Cost Explorer & Trạng thái Cleanup
- **Minh chứng chi phí (`31/12/2026`, tài khoản `0435-8699-1426`):** Tổng chi phí tháng `12/2026` ghi nhận trên AWS Cost Explorer là **`0,13 US$`** qua **10 dịch vụ** (chủ yếu `Elastic Load Balancing ~0,07 US$`, `Elastic Container Service ~0,03 US$`, `VPC ~0,03 US$`). *Ghi chú trung thực:* AWS Academy Learner Lab chưa bật Cost Allocation Tags cho tag `Project=ECS-Fargate-Advanced` nên nhóm thống kê theo `Service`; đồng thời khoản chi phí phát sinh thêm sáng `01/01/2027` lúc quay demo chưa kịp hiển thị vào báo cáo chụp ngày `31/12/2026`.
- **Trạng thái Cleanup (`01/01/2027 11:28:14 UTC+0700`):** Sau khi quay xong Video Demo, TV1 đã xóa toàn bộ CloudFormation Stack `ecs-fargate-week4` đạt **`DELETE_COMPLETE`** (gồm ECS Service `ecs-fargate-week4-service`, ALB `ecs-fargate-week4-alb-1209649307`, Target Group `ecs-fargate-week4-tg`, Listener HTTP `:80`, Task Definition, LogGroup `/ecs/ecs-project-app`, SNS Topic `ecs-fargate-week4-alerts`, 6 CloudWatch Alarms và Dashboard `ecs-fargate-week4-dashboard`). Hạ tầng nền rỗng Tuần 1 (`ecs-project-vpc`, 2 Public Subnets, SGs, Cluster rỗng `ecs-project-cluster`) và ECR repository `ecs-fargate-webapp` được giữ ở trạng thái không chạy task/ALB nên không phát sinh phí compute theo giờ; tài khoản phụ `8517-2523-0142` đã dọn `DELETE_COMPLETE` từ cuối Tuần 3 và không triển khai stack mới trong Tuần 4.

---

## 5. Kết quả Tuần 4 & Minh bạch sử dụng AI
- Hệ thống đã được **hợp nhất hoàn chỉnh trên 1 tài khoản `0435-8699-1426`**, kiểm chứng mới toàn bộ quy trình CI/CD GitHub Actions, Locust `120` users trong `~10` phút, đối chiếu `256/512` vs `512/1024`, Failover + email SNS thật, Cost Explorer, Cleanup `DELETE_COMPLETE` và hoàn tất Video Demo trên Google Drive.
- **Công cụ AI sử dụng (đồng nhất với form khai báo & [AI_Usage_Declaration.md](https://github.com/honpgam098-source/Cloud-computing-final/blob/main/docs/AI_Usage_Declaration.md)):** Nhóm sử dụng **Gemini (Antigravity)** hỗ trợ gợi ý khung tài liệu, bảng tổng hợp thông số và rà soát cấu trúc; toàn bộ cấu hình trên AWS, chạy CI/CD, đo Locust, kiểm thử Failover/Alarm, quay Video Demo và kiểm chứng số liệu thực tế đều do hai thành viên trực tiếp thực hiện.
