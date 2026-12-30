# Kiểm tra tài nguyên AWS sau thực hành

**Trần Quang Huy, MSSV 24110228**  
Ngày 30/12/2026, em dùng AWS CloudShell trong tài khoản Learner Lab của tuần 3 để kiểm tra phiên `da451ace` ở `us-east-1`. Thời điểm hiển thị khi bắt đầu kiểm tra là 07:31:29 UTC (14:31:29 giờ Việt Nam).

## E4. Đối chiếu kết quả dọn tài nguyên

| Tài nguyên truy vấn | Kết quả AWS CLI | Diễn giải |
|---|---|---|
| Lambda `secret-leak-w2-da451ace` | `GetFunctionConfiguration` trả `ResourceNotFoundException` | AWS không tìm thấy hàm theo tên đã kiểm tra. |
| Nhóm log `/aws/lambda/secret-leak-w2-da451ace` | `DescribeLogGroups` trả `[]` sau khi lọc đúng tên | Không có nhóm log trùng tên. |
| Cảnh báo `w3-errors-secret-leak-w2-da451ace` | `DescribeAlarms` trả `[]` cho danh sách MetricAlarms | Không có cảnh báo chỉ số trùng tên. |

Kết quả phù hợp với [lần xóa cảnh báo](../week-03/evidence/E6a-alarm-deleted.webp) và [lần dọn Lambda cùng nhóm log](../week-03/evidence/E6b-cleanup.webp) ngày 25/12. Phạm vi kiểm tra chỉ gồm ba tài nguyên trên. Cần kiểm tra riêng trạng thái secret và chi phí.

- [Ảnh E4a – Thời gian, tài khoản, Lambda và nhóm log](evidence/E4a-lambda-logs.webp)
- [Ảnh E4b – Kết quả truy vấn cả ba tài nguyên](evidence/E4b-alarm.webp)

## E5. Trạng thái secret của phiên da451ace

Ngày 30/12/2026, ngay sau mốc 07:34:02 UTC trên CloudShell, em chạy `describe-secret` tại `us-east-1`. AWS vẫn trả về thông tin mô tả của `secret-leak-lab/w2-da451ace`. Em chỉ truy vấn tên và trường ngày xóa.

| Minh chứng | Trường và thao tác | Giá trị UTC |
|---|---|---|
| [E6b tuần 3](../week-03/evidence/E6b-cleanup.webp) | `DeletionDate` từ `delete-secret` | `2027-01-01T04:15:19.909000+00:00` |
| [E5 tuần 4](evidence/E5-secret-status.webp) | `DeletedDate` từ `describe-secret` | `2026-12-25T04:15:19.916000+00:00` |

Hai mốc khác nhau gần 7 ngày. Mốc 25/12 trùng đến giây với thời điểm chạy lệnh dọn tài nguyên. [Mã dọn tài nguyên](../week-02/lab.py#L140-L144) đặt thời hạn khôi phục 7 ngày. Theo [AWS DeleteSecret](https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_DeleteSecret.html), `DeletionDate` đánh dấu cuối thời hạn khôi phục. AWS thực hiện xóa vĩnh viễn ở chế độ nền nên thời gian hoàn tất có thể muộn hơn.

**Kết luận ngày 30/12** — Secret đang chờ xóa. Chưa có bằng chứng đã xóa vĩnh viễn. Sau 11:15:19 ngày 01/01/2027 theo giờ Việt Nam, cần truy vấn lại đúng tài khoản, vùng và tên secret, rồi lưu thời điểm cùng kết quả. Nếu gặp lỗi thiếu quyền, trạng thái vẫn chưa được xác minh.

## E6. Ngân sách AWS Academy Learner Lab

Ngày 30/12/2026, trang Learner Lab hiển thị **Used $0 of $50** ngay dưới thanh điều khiển phiên lab. Tại thời điểm chụp, giao diện ghi nhận đã sử dụng **0 USD** trên tổng ngân sách **50 USD** của môi trường thực hành.

[Ảnh E6 – Ngân sách hiển thị trên Learner Lab](evidence/E6-lab-budget.webp)

Ảnh không tách chi phí theo dịch vụ, dự án hoặc kỳ tính phí. Vì vậy, em chỉ ghi nhận số liệu ngân sách trên giao diện. Chi phí riêng của đề tài chưa được xác định.
