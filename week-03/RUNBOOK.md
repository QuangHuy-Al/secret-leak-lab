# Quy trình xử lý khi phát hiện secret trong Git

**Phạm vi** Ứng dụng lưu mã trên GitHub, dùng AWS Secrets Manager. Mục tiêu là ngăn sử dụng giá trị đã lộ, khôi phục ứng dụng và giảm nguy cơ tái diễn.

## 1. Xác nhận và khoanh vùng

1. Lưu thời điểm UTC, người phụ trách, đường dẫn kho, nhánh, mã commit đầu tiên, tệp, quy tắc và nơi cảnh báo xuất hiện. Chỉ lưu mã định danh hoặc kết quả đã che giá trị.
2. Xác định nơi cấp, quyền của khóa, môi trường sử dụng và nơi đã sao chép dữ liệu. Kiểm tra lịch sử nhánh, thẻ, pull request, log CI, bản dựng, bản sao và fork có liên quan. Nếu kho công khai, coi thông tin thật đã lộ.
3. Thông báo riêng cho chủ tài nguyên. Tạm dừng phát hành nếu bản dựng có thể lan truyền thông tin. Lưu bằng chứng trước khi sửa lịch sử.

## 2. Vô hiệu hóa và thay thế

- Với thông tin xác thực thật, ưu tiên thu hồi hoặc vô hiệu hóa tại nơi cấp. Dùng kênh quản trị được ủy quyền. Khi dịch vụ cần chuyển đổi liên tục, phối hợp cấp mới với quyền tối thiểu và rút ngắn thời gian hai giá trị cùng hiệu lực.
- Cập nhật hệ thống đích, Secrets Manager và nơi tiêu thụ. Làm mới bộ nhớ đệm hoặc triển khai lại khi cần. Kiểm tra ứng dụng bằng giá trị mới, đối chiếu bằng chứng của nhà cung cấp về việc giá trị cũ đã bị vô hiệu hóa.
- Rà soát hoạt động trong khoảng từ khi lộ đến khi thu hồi. Với AWS, kiểm tra sự kiện CloudTrail liên quan và phạm vi truy cập. Báo người phụ trách nếu có hoạt động bất thường. Khi khôi phục, dùng thông tin mới thay vì kích hoạt lại giá trị đã lộ.

## 3. Xử lý mã và lịch sử

Xóa giá trị khỏi mã, thay bằng tham chiếu tới kho bí mật và thêm quy tắc bỏ qua tệp cục bộ. Rà soát các đường dẫn cũ nếu tệp từng đổi tên. Khi cần lọc lịch sử thật, chủ kho phải phối hợp với người đóng góp, bảo toàn bằng chứng, đánh giá tác động lên commit, chữ ký và các bản sao, rồi làm theo [hướng dẫn GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). Xử lý riêng bản sao ngoài phạm vi kho.

## 4. Xác minh và đóng sự cố

| Điều kiện | Bằng chứng cần lưu |
|---|---|
| Giá trị cũ hết hiệu lực | Xác nhận từ nơi cấp và mốc thời gian |
| Ứng dụng hoạt động | Kiểm tra chức năng với cấu hình mới |
| Mẫu đã được loại trong phạm vi kiểm tra | Cùng công cụ, phiên bản, quy tắc và phạm vi trước và sau xử lý |
| Phòng ngừa tái diễn | Kiểm thử hook, CI, rà soát quyền, ghi nhận chủ sở hữu và ngày kiểm tra lại |

Nếu thiếu một điều kiện, ghi rõ vấn đề còn mở. Việc quét Git không xác nhận trạng thái thu hồi tại nhà cung cấp.

## 5. Diễn tập an toàn ngày 25/12/2026

[drill.py](drill.py) tự tạo kho tạm, kiểm tra thư mục gốc và xác nhận kho không có remote. Chương trình không nhận đường dẫn kho đích. Chỉ dữ liệu giả được tạo trong bộ nhớ và kho tạm. Chạy từ gốc dự án với Git, Python 3.12, [Gitleaks 8.30.1](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) và [git-filter-repo 2.47.0](https://pypi.org/project/git-filter-repo/2.47.0/) trong môi trường Python riêng.

```bash
python -m pip install git-filter-repo==2.47.0
python week-03/drill.py
```

Nếu Gitleaks chưa có trong PATH, thêm tham số `--gitleaks` và đường dẫn đến tệp thực thi. Mã chỉ lọc lịch sử bên trong kho tạm vừa tạo và tự dọn kho đó sau khi chạy. Không sao chép lệnh lọc nội bộ sang kho nộp bài.

Cả ba lượt quét dùng `gitleaks git . --log-opts=--all`, [lab.toml](../week-02/lab.toml), quy tắc `week2-dummy`, tùy chọn che giá trị và mã phát hiện 10. Kho thử chỉ có nhánh main. Mỗi lần chạy lại sẽ có mã commit khác.

| Mốc | HEAD cục bộ | Số commit | demo.env tại HEAD | Phát hiện | Mã trả về |
|---|---|---:|---|---:|---:|
| E7, thêm mẫu | `d9dbd0ca96ef` | 2 | Có | 1 | 10 |
| E7, xóa tệp và thêm .gitignore | `8f3ef33b210b` | 3 | Không | 1 | 10 |
| E8, lọc demo.env khỏi lịch sử | `7a45b233414f` | 3 | Không | 0 | 0 |

Ở lượt thứ hai, phát hiện vẫn trỏ về `d9dbd0ca96ef`. Sau khi lọc, nội dung cây tệp cuối không đổi và lịch sử có thể truy cập không còn đường dẫn demo.env. Mô hình cấp phát trong bộ nhớ từ chối giá trị cũ và chấp nhận giá trị thay thế. Không có khóa thật, yêu cầu đến AWS hay thao tác viết lại lịch sử kho nộp bài.

[Xem đầu ra của chương trình](evidence/E7-E8-drill.txt) và [bảng đối chiếu](evidence/E7-E8-results.png).
