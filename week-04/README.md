# Tuần 4 · Kiểm thử và tổng kết

**Trần Quang Huy · 24110228**  
Cloud Computing · Phát hiện và xử lý rò rỉ secret trong mã nguồn  
[https://github.com/QuangHuy-Al/secret-leak-lab](https://github.com/QuangHuy-Al/secret-leak-lab)

**Xóa tệp chứa mẫu có làm mất dấu vết trong Git?** Sau khi xóa `demo.env`, Gitleaks vẫn tìm thấy mẫu trong commit cũ `3acb040c0aed`. Chỉ sau khi lọc đường dẫn khỏi lịch sử kho tạm và quét lại cùng phạm vi, số phát hiện mới về 0.

[Nhật ký 11 giờ](WORKLOG.md) · [Video và các mốc xem](evidence/E7-video.md) · [Lịch sử thư mục tuần 4](https://github.com/QuangHuy-Al/secret-leak-lab/commits/main/week-04/)

## Đối chiếu kết quả

| Mốc | Quan sát | Minh chứng |
| --- | --- | --- |
| E1 · 29/12 | Quét từng commit mới. Có mẫu giả trả mã 10 với 1 phát hiện. Cấu hình sạch trả mã 0 với 0 phát hiện. | [Đầu ra Gitleaks](evidence/E1-scan.txt) |
| E2 · 29/12 | Quét toàn bộ lịch sử kho tạm cho kết quả 1 → 1 → 0. Mô hình trong bộ nhớ từ chối giá trị cũ và chấp nhận giá trị thay thế. | [Đầu ra diễn tập](evidence/E2-drill.txt) · [Quy trình xử lý](../week-03/RUNBOOK.md) |
| E3 · 29/12 | [PR #1](https://github.com/QuangHuy-Al/secret-leak-lab/pull/1) có hai kiểm tra thành công. Lượt push sau khi hợp nhất vào main cũng đạt. | [Trước khi hợp nhất](evidence/E3-pull-request.webp) · [Sau khi hợp nhất](evidence/E3b-merged.webp) · [Actions trên main](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52538364087) |
| E4 · 30/12 | Tại us-east-1, AWS không tìm thấy Lambda, nhóm log và cảnh báo của phiên da451ace. | [Lambda và nhóm log](evidence/E4a-lambda-logs.webp) · [Cảnh báo](evidence/E4b-alarm.webp) |
| E5 · 30/12 | Secret vẫn đang chờ xóa. Kiểm tra lại sau 11:15:19 ngày 01/01/2027 theo giờ Việt Nam. | [Trạng thái ngày 30/12](evidence/E5-secret-status.webp) · [Lịch xóa ghi ngày 25/12](../week-03/evidence/E6b-cleanup.webp) |
| E6 · 30/12 | Learner Lab hiển thị “Used $0 of $50” cho cả lab. Chưa có chi phí tách riêng cho đề tài. | [Ngân sách lab](evidence/E6-lab-budget.webp) |
| E7 · 31/12 | Video 09:46. Chạy lại kiểm thử cục bộ, đối chiếu GitHub Actions và kiểm tra CloudShell. Secret vẫn chờ xóa. | [Mục lục và ba khung hình](evidence/E7-video.md) |
| E8 · 29–31/12 | Bốn commit ngày 29–30/12 có năm lượt Actions thành công. Tra cứu lần cập nhật nhật ký riêng theo mã commit. | [Nhật ký](WORKLOG.md) · [Lịch sử nhật ký](https://github.com/QuangHuy-Al/secret-leak-lab/commits/main/week-04/WORKLOG.md) · [Actions](https://github.com/QuangHuy-Al/secret-leak-lab/actions/workflows/secret-scan.yml) |

## Phạm vi kiểm chứng

- [Kiểm thử Git và CI](TESTS.md) dùng dữ liệu giả. Hai chương trình [test_scan.py](../week-03/test_scan.py) và [drill.py](../week-03/drill.py) tạo kho tạm riêng. Các mã commit trong E2 thuộc kho tạm đó. Chạy lại có thể tạo mã khác.
- [Workflow](../.github/workflows/secret-scan.yml) đã chạy trên PR sạch. Chưa thử quy tắc bắt buộc chặn hợp nhất khi kiểm tra thất bại.
- [Xoay vòng và giám sát](../week-03/evidence/README.md) dùng AWS Secrets Manager, Lambda và CloudWatch trong Learner Lab. Hệ thống đích được mô phỏng. Cảnh báo theo dõi lỗi Lambda. Kết quả quét mã nguồn do Gitleaks cung cấp.
- [Kiểm kê AWS](AWS_REVIEW.md) ghi nhận trạng thái tại thời điểm truy vấn. Ngày 31/12, CloudShell vẫn trả về thông tin mô tả secret. Chưa xác nhận xóa vĩnh viễn.

[Sơ đồ thiết kế tuần 1](../week-01/architecture.png) · [Thực hành tuần 2](../week-02/README.md) · [Lịch sử commit](https://github.com/QuangHuy-Al/secret-leak-lab/commits/main/)
