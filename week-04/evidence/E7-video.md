# E7. Video trình diễn ngày 31/12/2026

**Trần Quang Huy, MSSV 24110228**

Tệp `24110228_Demo_De_Tai.mp4`. Video dài 9 phút 46 giây, độ phân giải 1920 × 1080, tốc độ 30 khung hình/giây. Video có phụ đề tiếng Việt và không có âm thanh.

Cảnh PowerShell, GitHub và CloudShell được ghi ngày 31/12. Phần so sánh công cụ, xoay vòng, cảnh báo và ngân sách dùng ảnh thực hành có ghi ngày. Video chỉ sử dụng dữ liệu thử nghiệm. Tệp MP4 được lưu riêng, ngoài kho Git. Các mốc được làm tròn đến giây gần nhất.

## Mục lục video

| Mốc xem | Nội dung trình diễn |
| --- | --- |
| 00:00 | Mục tiêu, kho mã nguồn và sơ đồ kiến trúc tuần 1. |
| 00:31 | Ảnh ngày 17/12. So sánh Gitleaks và TruffleHog trên mẫu giả. |
| 00:59 | PowerShell chạy lại hai ca quét, hook và diễn tập xử lý lịch sử Git. |
| 02:40 | PR #1 và GitHub Actions. Đối chiếu kết quả trước và sau khi hợp nhất. |
| 04:32 | Quy trình khoanh vùng, thu hồi, thay thế và kiểm tra lại. |
| 05:01 | Ảnh ngày 25/12. Xoay vòng bằng Lambda và kiểm tra cảnh báo CloudWatch. |
| 06:57 | Đối chiếu hai mốc thời gian của secret trong báo cáo AWS ngày 30/12. |
| 07:15 | CloudShell ngày 31/12. Kiểm tra Lambda, nhóm log, cảnh báo và secret. |
| 08:51 | Ảnh ngân sách Learner Lab ngày 30/12. |
| 09:05 | Đọc lại log 1 → 1 → 0 và kết luận về phạm vi kiểm chứng. |

## Khung hình trích từ bản đã duyệt

### 02:33 — E7a

PowerShell ghi nhận chuỗi 1 → 1 → 0. HEAD và trạng thái làm việc của kho nộp bài giữ nguyên.

[![E7a lúc 02:33](E7a-powershell.png)](E7a-powershell.png)

### 03:44 — E7b

Log PR #1 cho thấy bước quét commit không có phát hiện. Hai ca đối chứng cho kết quả lần lượt là 1 và 0.

[![E7b lúc 03:44](E7b-actions.png)](E7b-actions.png)

### 08:48 — E7c

CloudShell vẫn trả về tên secret và DeletedDate. Chưa có xác nhận xóa vĩnh viễn.

[![E7c lúc 08:48](E7c-cloudshell.png)](E7c-cloudshell.png)

## Đối chiếu kết quả

- Khi chạy hook trong kho tạm trên Windows, bản sao của hook dùng đường dẫn trình thông dịch Python phù hợp. Tệp [pre-commit](../../week-02/pre-commit) trong dự án giữ nguyên.
- [Kết quả ngày 29/12](E2-drill.txt) và đoạn chạy lại ngày 31/12 có cùng số phát hiện. Mã commit cục bộ có thể khác vì mỗi lần chạy tạo kho tạm mới.
- Ngày 31/12, CloudShell ghi nhận 08:40:06 UTC tại us-east-1. Trong phiên da451ace, không tìm thấy Lambda, nhóm log và cảnh báo đã dọn. AWS vẫn trả về thông tin mô tả của secret. Kết quả khớp với lần kiểm tra ngày 30/12. [Đối chiếu E4–E6](../AWS_REVIEW.md).
- Sau 11:15:19 ngày 01/01/2027 (giờ Việt Nam), em sẽ truy vấn lại đúng tên secret, tài khoản và vùng. Em sẽ lưu thời điểm và phản hồi của AWS để xác nhận kết quả. Nếu không đủ quyền, trạng thái vẫn chưa xác minh được.

## Nhận diện tệp

- Dung lượng chính xác 34.388.781 byte.
- 17.572 khung hình, thời lượng 585,733 giây.
- SHA-256 `869c183a34ef7470af08b56a524c343aed1630cae366d76c163c51025a338b69`.
