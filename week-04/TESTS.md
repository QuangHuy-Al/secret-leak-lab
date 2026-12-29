# Tuần 4 · Kiểm thử ngày 29/12/2026

**Trần Quang Huy · MSSV 24110228**  
Mã nguồn kiểm tra tại [c6db6a0](https://github.com/QuangHuy-Al/secret-leak-lab/commit/c6db6a04e8910a7e2f1db0dcaedd69b4d822d549). Hai chương trình tuần 3 chạy lại với dữ liệu giả trong các kho Git tạm. Thời điểm trong tệp kết quả dùng UTC.

## E1 · Quét từng commit mới

[Chương trình kiểm thử](../week-03/test_scan.py) · [Đầu ra ngày 29/12](evidence/E1-scan.txt)

Gitleaks 8.30.1 quét phần thay đổi giữa hai commit liên tiếp theo cấu hình của [Secret scan](../.github/workflows/secret-scan.yml). Cấu hình kết hợp bộ quy tắc mặc định và quy tắc `week2-dummy` trong [lab.toml](../week-02/lab.toml).

| Ca thử | Kỳ vọng | Quan sát | Kết luận |
|---|---|---|---|
| Thêm mẫu giả vào demo.env | Đúng một phát hiện tại commit mới, mã 10 | 1 phát hiện, mã 10 | Đạt |
| Thay bằng MODE=demo | Không phát hiện trong phần mới thêm, mã 0 | 0 phát hiện, mã 0 | Đạt |

Mã 10 là kết quả dự kiến của ca có mẫu giả. Chương trình kiểm thử còn đối chiếu quy tắc, đường dẫn và mã commit trước khi báo PASS. Nếu tìm thấy mẫu trong phần mã thực sự gửi lên GitHub, bước quét của workflow sẽ báo lỗi.

## E2 · Kiểm tra lại lịch sử sau khi xóa tệp

[Chương trình diễn tập](../week-03/drill.py) · [Đầu ra ngày 29/12](evidence/E2-drill.txt) · [Kết quả tuần 3](../week-03/evidence/E7-E8-drill.txt)

Ba lượt dùng cùng quy tắc `week2-dummy` và cùng phạm vi `git --all`. Mã HEAD dưới đây thuộc kho tạm không có remote.

| Thao tác | HEAD cục bộ | Có demo.env ở HEAD | Số phát hiện dự kiến | Số phát hiện thực tế | Mã trả về |
|---|---|---|---:|---:|---:|
| Thêm tệp chứa mẫu | `3acb040c0aed` | Có | 1 | 1 | 10 |
| Xóa tệp và thêm vào .gitignore | `1bc21c2afffc` | Không | 1 | 1 | 10 |
| Lọc đường dẫn khỏi lịch sử kho tạm | `9582e8b003a7` | Không | 0 | 0 | 0 |

**Vì sao E1 cho kết quả sạch nhưng E2 vẫn phát hiện sau khi xóa?** E1 chỉ xét phần mới thêm trong từng commit. E2 quét cả lịch sử nên hai lượt đầu cùng tìm thấy mẫu ở commit `3acb040c0aed`. Sau khi lọc bằng git-filter-repo 2.47.0, cây tệp cuối giữ nguyên và kết quả lặp lại chuỗi 1 → 1 → 0 của tuần 3.

Mô hình trong bộ nhớ đã từ chối giá trị cũ và chấp nhận giá trị mới. Việc thu hồi chỉ được mô phỏng. Kết quả quét sạch giới hạn trong kho thử và quy tắc đã dùng.

## E3 · Tiêu chí kiểm tra Pull Request

- Mở Pull Request từ `week-04-tests` vào `main`. Đối chiếu mã commit với [lượt chạy do Pull Request kích hoạt](https://github.com/QuangHuy-Al/secret-leak-lab/actions/workflows/secret-scan.yml?query=event%3Apull_request).
- Xác nhận sự kiện `pull_request`, bước quét commit mới và bước kiểm thử hai ca đều thành công. Lưu URL của Pull Request, URL lượt chạy và ảnh kết quả.
- Sau khi hợp nhất, kiểm tra riêng [lượt push trên main](https://github.com/QuangHuy-Al/secret-leak-lab/actions/workflows/secret-scan.yml?query=branch%3Amain+event%3Apush).

Trong giao diện Actions, E1 và E2 là tên hai bước của workflow tuần 3. Trong báo cáo tuần 4, E1 và E2 lần lượt là tệp kết quả quét từng commit và tệp diễn tập lịch sử.
