# Appendix B – AI Usage Declaration

> **Quy định Student Guide (Section 2.2 & Section 6):**
> - Nhóm **được phép** dùng công cụ AI (Gemini, ChatGPT, Claude, Amazon Q Developer, …) để học tập, sinh template/boilerplate và hỗ trợ debug lỗi.
> - **Mọi cấu hình và code phải được chạy thực tế trên AWS Academy Learner Lab của nhóm**, tuyệt đối không nộp ảnh/output giả lập.
> - Nhóm phải **hiểu và tự giải thích được từng dòng code, từng tham số** trong buổi **Authorship Check** (phỏng vấn vấn đáp cá nhân không dùng AI/Internet/tài liệu chuẩn bị).
> - Cập nhật bảng dưới đây bất cứ khi nào sử dụng AI cho từng hạng mục mới trong quá trình làm đồ án.

| Part of the work | AI tool | What you asked / used it for | How you checked and adapted the result |
| --- | --- | --- | --- |
| Khởi tạo cấu trúc Git repository & boilerplate ban đầu (`app.py`, `Dockerfile`, `template.yaml`, `buildspec.yml`, `locustfile.py`, `docs/*`) | Gemini (Antigravity) | Tạo khung thư mục chuẩn nộp bài, ứng dụng Flask mẫu, Dockerfile multi-stage non-root, CloudFormation template dùng `LabRole`, buildspec đẩy custom metric và khung tài liệu báo cáo/worklog | Đọc hiểu toàn bộ các tệp; kiểm tra cú pháp CloudFormation/YAML; chạy build Docker local kiểm tra `/health` và non-root user; điều chỉnh tham số (`VpcCidr`, `TaskCpu`, `TaskMemory`, `AlertEmail`, `ProjectTag`, `OwnerTag`) và tự triển khai trên AWS Academy Learner Lab |
| Tổng hợp tài liệu thông số hạ tầng Tuần 1 | Gemini | Định dạng bảng ghi nhận các mã ID tài nguyên trong `Week1_Parameters_and_LabRole.md` | Đối chiếu lại từng ID và ARN thực tế trên AWS Console |
| Hướng dẫn & tài liệu Tuần 1 (Thành viên 2) | Gemini (Antigravity) | Giải thích các khái niệm nền tảng (Docker, ECR, CI/CD, CloudFormation, Locust), hướng dẫn thao tác Tuần 1, dựng khung sơ đồ `diagrams/cicd-flow-v1.drawio` và cập nhật bảng tham số/worklog Tuần 1 | Tự chạy toàn bộ lệnh kiểm tra quyền, `LabRole`, tạo S3 bucket & ECR repo trên tài khoản AWS Academy Learner Lab cá nhân (`851725230142`), chụp ảnh bằng chứng thật và kiểm tra lại nội dung trước khi commit |

---

## Checklist chuẩn bị Authorship Check (Kiểm tra chéo giữa 2 thành viên)
- [ ] Cả hai thành viên đã đọc và chạy thử toàn bộ `app/app.py` và `app/Dockerfile`.
- [ ] Cả hai thành viên giải thích được từng resource, tham số và điều kiện trong `infrastructure/template.yaml` (đặc biệt vì sao dùng `LabRole`, vì sao dùng 2 Public Subnets + SG chặn từ Internet vào task thay cho NAT Gateway).
- [ ] Cả hai thành viên giải thích được các bước trong `infrastructure/buildspec.yml` (push ECR, kiểm tra `ImageSizeMB`, `put-metric-data`, `ecs update-service`, `curl /health`).
- [ ] Cả hai thành viên giải thích được kịch bản `load-test/locustfile.py` và các chỉ số `p50/p95/p99` thu được.
- [ ] Mọi lỗi thực tế gặp trong quá trình lab đã được ghi lại trung thực trong `docs/Worklog_Template.md` và phần 7 của báo cáo.
