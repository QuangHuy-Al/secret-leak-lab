# Nhật ký công việc tuần 4

Trần Quang Huy · MSSV 24110228 · Cloud Computing

Kho mã nguồn [https://github.com/QuangHuy-Al/secret-leak-lab](https://github.com/QuangHuy-Al/secret-leak-lab)

## Thời gian thực hiện

| Ngày | Nội dung | Giờ thực tế |
| --- | --- | --- |
| 29/12/2026 | Kiểm thử, mở và hợp nhất PR #1, lưu minh chứng E1–E3. | 3 giờ |
| 30/12/2026 | Kiểm tra tài nguyên và ngân sách AWS, lưu E4–E6, chuẩn bị báo cáo và kịch bản video. | 4 giờ |
| 31/12/2026 | Kiểm tra lại kết quả, duyệt video, đối chiếu minh chứng E7 và hoàn thiện báo cáo, nhật ký. | 4 giờ |
| Tổng | Ba ngày từ 29 đến 31/12/2026 | 11 giờ |

## Kết quả và minh chứng

- **29/12** — [Kết quả kiểm thử E1–E3](TESTS.md). Gitleaks phát hiện một mẫu giả và không phát hiện gì trong commit sạch. Số phát hiện khi quét lịch sử kho tạm lần lượt là 1 → 1 → 0. [Pull Request #1](https://github.com/QuangHuy-Al/secret-leak-lab/pull/1) đã được hợp nhất vào main.
- **30/12** — [Kiểm tra AWS E4–E6](AWS_REVIEW.md). Không tìm thấy hàm Lambda, nhóm log và cảnh báo của phiên da451ace tại us-east-1. Secret vẫn chờ xóa. Learner Lab hiển thị “Used $0 of $50” cho toàn bộ lab.
- **31/12** — Duyệt [video và ba khung hình E7](evidence/E7-video.md), đối chiếu lần chạy lại trong kho tạm và kiểm tra trên CloudShell. Hoàn thiện tài liệu, báo cáo và nhật ký. Secret vẫn chờ xóa.

## Commit và các lượt kiểm tra đến hết ngày 30/12

| Sự kiện | Commit | GitHub Actions | Kết quả |
| --- | --- | --- | --- |
| 29/12  Push nhánh week-04-tests | [5dae9d9](https://github.com/QuangHuy-Al/secret-leak-lab/commit/5dae9d9c82b8948d35086e86f7b74ca52220fed5) | [52537629067](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52537629067) | Đạt |
| 29/12  Mở Pull Request #1 | [5dae9d9](https://github.com/QuangHuy-Al/secret-leak-lab/commit/5dae9d9c82b8948d35086e86f7b74ca52220fed5) | [52537934227](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52537934227) | Đạt |
| 29/12  Hợp nhất vào main | [30979b8](https://github.com/QuangHuy-Al/secret-leak-lab/commit/30979b86ecf72601823d7fb4d13a598501ba952f) | [52538364087](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52538364087) | Đạt |
| 29/12  Bổ sung hai ảnh E3 | [45b2c79](https://github.com/QuangHuy-Al/secret-leak-lab/commit/45b2c797d7a8579e2176dfbbc09ccb3d5e4d04e4) | [52538917610](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52538917610) | Đạt |
| 30/12  Minh chứng AWS | [eb0e946](https://github.com/QuangHuy-Al/secret-leak-lab/commit/eb0e946c499534f01ca1e23a81a724cbfccd56fa) | [52704782770](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/52704782770) | Đạt |

## E8. Lịch sử công việc và kiểm tra tự động

Bảng trên ghi năm lượt chạy của bốn commit ngày 29–30/12. Lượt push nhánh và lượt mở PR cùng dùng commit `5dae9d9`. Có thể tra cứu lần cập nhật nhật ký ngày 31/12 trong [lịch sử tệp WORKLOG.md](https://github.com/QuangHuy-Al/secret-leak-lab/commits/main/week-04/WORKLOG.md) và đối chiếu mã commit với [workflow Secret scan](https://github.com/QuangHuy-Al/secret-leak-lab/actions/workflows/secret-scan.yml).

## Việc cần theo dõi

Sau 11:15:19 ngày 01/01/2027 (giờ Việt Nam), em sẽ truy vấn lại đúng tên secret, tài khoản và vùng. Em sẽ lưu thời điểm và phản hồi của AWS để xác nhận kết quả. Nếu không đủ quyền, trạng thái vẫn chưa xác minh được.
