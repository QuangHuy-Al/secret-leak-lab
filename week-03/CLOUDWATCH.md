# Tuần 3 · Giám sát Lambda xoay vòng secret trong CloudWatch

**Ngày 24/12/2026 · Trần Quang Huy · 24110228**  
[Kho mã nguồn](https://github.com/QuangHuy-Al/secret-leak-lab) · [Hàm xoay vòng](../week-02/rotation.py)

Đây là hướng dẫn thực hành. Chỉ ghi kết quả đã quan sát trong Learner Lab vào nhật ký. Mỗi lần làm dùng một thư mục mới, giữ nguyên thư mục của phiên đang chạy cho đến khi dọn xong. Tài nguyên có thể tiêu hao ngân sách lab.

## 1. Chuẩn bị trong AWS CloudShell

Chọn us-east-1, kiểm tra đúng tài khoản lớp và LabRole. Chạy từng lệnh, dừng nếu có lỗi. Sao chép đúng ba tệp vào thư mục riêng. Không dùng lại trạng thái, ARN hay nhóm log tuần 2.

```bash
cd ~
mkdir tuan3-24 && cd tuan3-24
git clone --depth 1 https://github.com/QuangHuy-Al/secret-leak-lab.git source
cp source/week-02/{lab.py,rotation.py} source/week-03/monitor.py .
python3 lab.py check
```

Nếu thư mục đã tồn tại, kiểm tra phiên trước bằng `cd ~/tuan3-24` và `ls -a`. Nếu có `.lab-state.json` thì dùng `python3 lab.py status`. Không xóa tệp trạng thái. Không đẩy tệp này hoặc lambda.zip lên GitHub.

## 2. E3 và E4 · Phiên bản và nhật ký

```bash
python3 lab.py create
python3 lab.py rotate
```

Chờ khoảng một phút rồi chạy lệnh kiểm tra. Khi chưa đủ log, chỉ chạy lại lệnh kiểm tra.

```bash
python3 monitor.py evidence
```

- **E3** lưu ảnh tên hàm, tag Project và Owner, ID cũ có AWSPREVIOUS và ID mới có AWSCURRENT. Hai ID phải khác nhau.
- **E4** lưu ảnh bốn dòng createSecret, setSecret, testSecret và finishSecret cùng báo OK với ID mới. Tên chứa w2 và tiền tố W2 do dùng lại mã tuần 2. Hậu tố ngẫu nhiên xác định phiên mới. setSecret mô phỏng hệ thống đích.
- Đối chiếu trong CloudWatch → Logs → Log groups → /aws/lambda/<tên hàm của phiên>. Lưu ảnh có tài khoản, vùng và giờ UTC. Không chụp giá trị secret hay thông tin đăng nhập.

## 3. E5 · Đối chiếu log, chỉ số và cảnh báo

```bash
python3 monitor.py alarm
python3 monitor.py report
```

Chờ đến khi alarm ở trạng thái OK. Nếu đang INSUFFICIENT_DATA, chỉ chạy lại report. Nếu đã ALARM trước phép thử, kiểm tra lỗi trước đó. Khi đủ điều kiện, chạy probe một lần.

```bash
python3 monitor.py probe
```

Lệnh gọi đồng bộ với Step không hợp lệ. Hàm kiểm tra Step trước khi đọc hoặc ghi secret. Dấu hiệu dự kiến là FunctionError và Unexpected secret or step. Xác nhận ID hiện hành vẫn như E3. Không dùng set-alarm-state để tạo kết quả giả.

Chờ 1–3 phút rồi kiểm tra lại. Dữ liệu có thể đến chậm. Nếu alarm đã trở lại OK, xem lịch sử theo thời điểm Probe UTC.

```bash
python3 monitor.py report
```

| Ảnh | Vị trí | Nội dung cần kiểm tra |
|---|---|---|
| E5a | Lambda → Functions → đúng hàm → Monitor | Invocations (Sum), Errors (Sum), Duration (Average, ms). Trong CloudWatch chọn khoảng 1 phút và đúng FunctionName. |
| E5b | CloudWatch → Alarms → All alarms → w3-errors-… → History | Đối chiếu thời điểm lỗi với lần chuyển ALARM. Ngưỡng Errors ≥ 1 trong 1 phút, không gửi thông báo. |
| E5c | CloudShell, probe và report | Thời điểm gọi, lỗi dự kiến, phiên bản trước và sau. |

Log mô tả từng bước. Chỉ số tổng hợp các lần chạy theo phút. Alarm đánh giá Errors của Lambda, không trực tiếp phát hiện secret rò rỉ. Dấu gạch ngang là thiếu điểm dữ liệu. Nếu gặp AccessDenied, lưu ảnh thao tác và quyền bị từ chối, không tạo IAM role mới. Chỉ kết luận cảnh báo kích hoạt khi có trạng thái hoặc lịch sử xác nhận.

## 4. E6 · Dọn sau khi lưu minh chứng

Nếu đã tạo alarm, chạy lệnh đầu và xác nhận đúng hậu tố. Khi đã xác nhận alarm vắng mặt hoặc chưa từng tạo alarm, chạy lệnh thứ hai và xác nhận riêng. Nếu xóa alarm bị từ chối, ghi lại tên và báo người phụ trách lab để hỗ trợ. Vẫn dọn các tài nguyên còn lại trong phạm vi được cấp.

```bash
python3 monitor.py disarm
python3 lab.py cleanup
```

Chụp kết quả xóa alarm, Lambda và nhóm log, cùng DeletionDate của secret. Secret được lên lịch xóa với thời gian khôi phục 7 ngày. Kiểm tra lại trước khi End Lab.

## Tham khảo

- [Chỉ số của AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html)
- [Cấu hình CloudWatch Alarm](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/put-metric-alarm.html)
- [Gọi Lambda đồng bộ](https://docs.aws.amazon.com/cli/latest/reference/lambda/invoke.html)
