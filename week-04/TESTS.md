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

## E3 · Kết quả kiểm tra Pull Request

[Pull Request #1](https://github.com/QuangHuy-Al/secret-leak-lab/pull/1) đưa commit [5dae9d9](https://github.com/QuangHuy-Al/secret-leak-lab/commit/5dae9d9c82b8948d35086e86f7b74ca52220fed5) từ `week-04-tests` vào `main`. Tiêu chí đạt là workflow Secret scan chạy khi mở Pull Request, kiểm tra thành công cả hai bước và tiếp tục chạy thành công trên `main` sau khi hợp nhất.

| Sự kiện | Nhánh | Commit | GitHub Actions | Kết quả |
|---|---|---|---|---|
| Push nhánh thử | `week-04-tests` | `5dae9d9` | [52537629067](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52537629067) | Đạt |
| Mở Pull Request #1 | `week-04-tests` → `main` | `5dae9d9` | [52537934227](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52537934227) | Đạt |
| Push sau khi hợp nhất | `main` | [30979b8](https://github.com/QuangHuy-Al/secret-leak-lab/commit/30979b86ecf72601823d7fb4d13a598501ba952f) | [52538364087](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52538364087) | Đạt |

[Ảnh E3a](evidence/E3-pull-request.webp) ghi nhận hai kiểm tra trước khi hợp nhất đều đạt và không có xung đột. [Ảnh E3b](evidence/E3b-merged.webp) xác nhận GitHub đã hợp nhất và đóng PR. Lượt chạy thứ ba trên `main` được kiểm tra riêng qua GitHub Actions.

Ở cả lượt `pull_request` và lượt `push` sau khi hợp nhất, hai bước **E1 – Scan incoming commits** và **E2 – Check dummy and clean commits** đều báo `success`. Các tên bước này thuộc workflow tuần 3. Trong báo cáo tuần 4, E1 và E2 là hai tệp kết quả kiểm thử cục bộ ở trên.

PR này chỉ thay đổi tài liệu và kết quả kiểm thử. Mẫu giả được tạo trong kho tạm. Phiên thử xác nhận workflow chạy trên PR sạch, chưa kiểm chứng quy tắc bắt buộc chặn merge khi kiểm tra thất bại.
