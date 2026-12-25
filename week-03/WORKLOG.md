# Nhật ký tuần 3 · 23–25/12/2026

**Trần Quang Huy · MSSV 24110228**  
Phát hiện và xử lý rò rỉ secret trong mã nguồn

## Thời gian thực tế

| Ngày | Công việc thực hiện | Giờ | Kết quả và minh chứng |
| --- | --- | --- | --- |
| 23/12/2026 | Tích hợp Gitleaks vào GitHub Actions và kiểm thử hai trường hợp. | 3 | E1–E2 · Phát hiện đúng mẫu giả, chấp nhận cấu hình sạch. |
| 24/12/2026 | Chuẩn bị monitor.py, kiểm tra mã và soạn hướng dẫn giám sát Lambda. | 4 | Mã 42e560f · Chuẩn bị các lệnh kiểm tra log, chỉ số và cảnh báo. |
| 25/12/2026 | Chạy lab AWS, kiểm tra cảnh báo, dọn tài nguyên, diễn tập xử lý rò rỉ và tổng hợp báo cáo. | 3 | E3–E8 · Cảnh báo chuyển sang ALARM. Ba lượt quét cho kết quả 1 → 1 → 0. |
| Tổng | Tuần 3 | 10 | Đạt yêu cầu tối thiểu 8 giờ. |

Ngày ghi theo giờ Việt Nam. Ảnh AWS dùng UTC. Phần chuẩn bị mã ngày 24/12 và phiên thực hành ngày 25/12 được ghi riêng theo đúng thời điểm.

## Các mốc tích hợp và giám sát

Kho mã nguồn <https://github.com/QuangHuy-Al/secret-leak-lab>  
[Thư mục tuần 3](https://github.com/QuangHuy-Al/secret-leak-lab/tree/main/week-03) · [Lịch sử nhánh main](https://github.com/QuangHuy-Al/secret-leak-lab/commits/main/)

| Ngày | Hạng mục | Commit GitHub | Lượt chạy Actions |
| --- | --- | --- | --- |
| 23/12 | Quét commit mới | [9ff8bbf](https://github.com/QuangHuy-Al/secret-leak-lab/commit/9ff8bbf59a9b03499eeb11fe2a3bc8e0c2138be8) | [51349988705](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/51349988705) · success |
| 23/12 | Kiểm thử hai ca | [8c6fe04](https://github.com/QuangHuy-Al/secret-leak-lab/commit/8c6fe0430212bbf84538248889729d717253523b) | [51350405978](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/51350405978) · success |
| 24/12 | Mã giám sát Lambda | [42e560f](https://github.com/QuangHuy-Al/secret-leak-lab/commit/42e560f2e6db9e0bdeb9d5238c23e46f9db7ffbf) | [51593567903](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/51593567903) · success |
| 25/12 | Minh chứng AWS | [eef8aaf](https://github.com/QuangHuy-Al/secret-leak-lab/commit/eef8aafd8c3506fb4ef092290b2191fb0be7e1ad) | [51723592164](https://github.com/QuangHuy-Al/secret-leak-lab/actions/runs/51723592164) · success |

## Đối chiếu kết quả

- E1–E2 · [Bảng kết quả](evidence/E1-E2-actions.png) và [dữ liệu GitHub Actions](evidence/E1-E2-actions.json). Lượt đầu bỏ qua E2 vì chưa có tệp kiểm thử. Ba lượt tiếp theo đều đạt cả hai bước.
- E3–E6 · [Chín ảnh AWS và diễn giải](evidence/README.md). Lambda xử lý đủ bốn bước xoay vòng. Một lần gọi sai bước có chủ đích làm cảnh báo chuyển sang ALARM, phiên bản hiện hành giữ nguyên. Secret được lên lịch xóa ngày 01/01/2027.
- E7–E8 · [Quy trình](RUNBOOK.md), [mã diễn tập](drill.py), [đầu ra](evidence/E7-E8-drill.txt) và [bảng kết quả](evidence/E7-E8-results.png). Hai lượt đầu cùng phát hiện mẫu tại commit cũ. Sau khi lọc lịch sử kho tạm, kết quả là 0. Các mã commit trong tệp diễn tập thuộc kho cục bộ không có remote.

## Tuần 4

Kiểm thử toàn bộ quy trình, kiểm tra chi phí và tài nguyên còn lại, hoàn thiện báo cáo và video demo tối đa 10 phút.
