# Tuần 2 – Phát hiện và xử lý rò rỉ secret trong mã nguồn

Thực hành trên AWS Learner Lab tại `us-east-1`. Chỉ dùng mẫu giả. Kho Git mẫu được tạo riêng trên CloudShell và không có remote.

## Mã nguồn

| Tệp | Chức năng |
|---|---|
| lab.py | Kiểm tra môi trường, cài công cụ, quản lý tài nguyên theo phiên và đọc log |
| git_lab.py | Tạo hai commit, quét lịch sử và kiểm tra hook trên một ca có mẫu giả và một ca sạch |
| lab.toml | Quy tắc Gitleaks dành riêng cho mẫu giả của bài thực hành |
| pre-commit | Đưa các dòng mới đã stage vào Gitleaks và chặn commit khi phát hiện mẫu |
| rotation.py | Lambda xử lý bốn bước xoay vòng secret, mô phỏng thao tác cập nhật tại dịch vụ đích |

## Chạy lại trong CloudShell

Mở thư mục chứa `lab.py` trong một bản sao mới và kiểm tra đúng tài khoản lớp. Các lệnh dưới đây chạy lần lượt, dừng khi có lỗi.

```bash
python3 lab.py check
python3 lab.py install
python3 lab.py scan
python3 lab.py hook
```

Lệnh install lấy bản phát hành mới nhất thuộc dòng phiên bản được hỗ trợ và đối chiếu SHA-256. Trong phiên ngày 17/12/2026, Gitleaks 8.30.1 phát hiện một mẫu giả ở commit đầu tiên. TruffleHog 3.100.1 không phát hiện mẫu với xác minh bên ngoài đã tắt. Hook chặn mẫu giả, sau đó cho phép commit chứa MODE=demo.

## Kiểm thử AWS

Các lệnh tiếp theo tạo tài nguyên và có thể phát sinh chi phí. Chỉ thực hiện trong Learner Lab với LabRole có sẵn.

```bash
python3 lab.py create
python3 lab.py rotate
```

Chờ khoảng một phút, sau đó chạy `python3 lab.py status`. Đối chiếu AWSCURRENT và AWSPREVIOUS với mã phiên bản ban đầu và mã yêu cầu. Nếu nhật ký chưa hiển thị, mở CloudWatch Logs cho nhóm /aws/lambda/ tương ứng với hàm vừa tạo. Kiểm tra đủ bốn dòng OK cho cùng phiên bản.

## Dọn tài nguyên

Giữ tệp .lab-state.json trong thư mục làm việc cho đến khi dọn xong. Lưu minh chứng riêng trước khi chạy `python3 lab.py cleanup`. Đọc đúng tên tài nguyên và nhập mã xác nhận của phiên. Lệnh này hủy xoay vòng, đặt lịch xóa secret sau 7 ngày, xóa Lambda và nhóm log của phiên.

## Phạm vi

Mẫu nhận diện chỉ dùng cho bài thử. Không đưa thông tin đăng nhập thật, tệp trạng thái phiên, ảnh chụp tài khoản hoặc kết quả thô vào kho. AI hỗ trợ xây dựng mã mẫu và tài liệu. Sinh viên triển khai và kiểm tra kết quả thực tế trên Learner Lab.

## Minh chứng thực hành

[Nhật ký tuần 2](WORKLOG.md)

- [E1a-cloudshell](evidence/E1a-cloudshell.png)
- [E1b-install](evidence/E1b-install.png)
- [E2-scan](evidence/E2-scan.png)
- [E3-hook](evidence/E3-hook.png)
- [E4-create](evidence/E4-create.png)
- [E5a-rotation](evidence/E5a-rotation.png)
- [E5b-create-set](evidence/E5b-create-set.png)
- [E5c-test-finish](evidence/E5c-test-finish.png)
- [E6a-cleanup](evidence/E6a-cleanup.png)
- [E6b-results](evidence/E6b-results.png)
