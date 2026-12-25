# Tuần 3 · Giám sát xoay vòng secret trên AWS

**Trần Quang Huy · 24110228**  
Thực hành ngày 25/12/2026 tại `us-east-1`. Bảng dưới dùng giờ UTC.  
[Mã giám sát ngày 24/12](https://github.com/QuangHuy-Al/secret-leak-lab/commit/42e560f2e6db9e0bdeb9d5238c23e46f9db7ffbf) · [Các lệnh thực hành](../CLOUDWATCH.md)

## Kết quả

CloudWatch ghi nhận một lỗi khi Lambda nhận bước thử không hợp lệ. Cảnh báo chuyển từ `OK` sang `ALARM` sau khoảng 107 giây tính từ mốc `Probe UTC`. Phiên bản hiện hành của secret vẫn giữ nguyên sau phép thử.

| Phút (UTC) | Lượt gọi | Lỗi | Thời gian trung bình | Hoạt động |
|---|---:|---:|---:|---|
| 04:01 | 4 | 0 | 270,52 ms | Xoay vòng secret giả |
| 04:06 | 1 | 1 | 45,79 ms | Gọi thử với bước không hợp lệ |

## Minh chứng theo trình tự

| Ảnh | Nội dung đối chiếu |
|---|---|
| [E3a · CloudShell](E3a-cloudshell.webp) | Tải mã nguồn và kiểm tra LabRole, Git, AWS CLI. |
| [E3b · Tạo tài nguyên](E3b-create.webp) | Secret có tag Project và Owner. Lambda `secret-leak-w2-da451ace` hoạt động với LabRole. |
| [E3c và E4 · Phiên bản và log](E3c-E4-rotation-logs.webp) | Phiên bản cũ `3fde5ab8…` chuyển sang AWSPREVIOUS. Cả bốn bước báo OK cho phiên bản mới `83a09bcf…` có nhãn AWSCURRENT. |
| [E5a · Trước thử nghiệm](E5a-alarm-baseline.webp) | Ngưỡng tổng Errors ≥ 1 trong một phút. Trạng thái OK lúc 04:04:49. |
| [E5b · Thử lỗi](E5b-error-probe.webp) | Gọi lúc 04:06:01. Lambda trả về `Unexpected secret or step`. Kiểm tra nhãn phiên bản vẫn đạt. |
| [E5c · Biểu đồ Errors](E5c-errors-graph.webp) | Chỉ số đạt 1, bằng ngưỡng cảnh báo. |
| [E5d · Lịch sử](E5d-alarm-history.webp) | CloudWatch ghi nhận chuyển từ OK sang ALARM lúc 04:07:49. |
| [E6a · Xóa cảnh báo](E6a-alarm-deleted.webp) | Đã xóa alarm `w3-errors-secret-leak-w2-da451ace` trước khi dọn Lambda. |
| [E6b · Dọn tài nguyên](E6b-cleanup.webp) | Đã hủy xoay vòng, xóa Lambda và nhóm log. Secret được lên lịch xóa lúc 04:15:19 UTC ngày 01/01/2027. |

## Phạm vi thử nghiệm

Phiên này dùng lại Lambda tuần 2 nên tên hàm và log giữ tiền tố cũ. Bước `setSecret` mô phỏng cập nhật tại đích. CloudWatch giám sát lỗi thực thi Lambda. Gitleaks phụ trách phát hiện mẫu secret trong mã nguồn. Cảnh báo chỉ ghi nhận thay đổi trạng thái, không gửi thông báo ra ngoài.
