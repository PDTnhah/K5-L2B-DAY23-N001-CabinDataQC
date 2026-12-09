# Báo cáo cá nhân · Day 23

- MSSV: 2A202603326
- Họ và tên: Nguyễn Ngọc Đức
- Tên nhóm: N001

## Phần việc và bằng chứng

Tôi phụ trách soát fork và hồ sơ nộp: đối chiếu từng mục trong `SUBMISSION.md` và `RUBRIC.md` với nội dung trên fork, rồi điền `TEAM.md` (URL fork public, dòng thành viên và bằng chứng cho việc "Soát fork và hồ sơ nộp").

Kết quả đối chiếu:

- **Script** (`src/kiem_cabin.py`): đã cài TODO-1 đến TODO-7. Đã bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`, tránh cờ trùng với TODO-1. Bốn hàm `tuychon_*` chưa làm (không bắt buộc); điều này đã ghi trong mục rủi ro của Ô 4.
- **Report** (`ket-qua/report_CAB-B01.csv`): 53 cờ, gồm 27 hồ sơ, 15 DMS và 11 OMS. Mọi mã `quy_tac` đều có trong `docs/ma-quy-tac.md`, nên grader ghép được theo loại lỗi.
- **Issue list** (`ket-qua/issue_list.csv`): 28 issue (≥ 20). Đủ toàn bộ 11 cờ OMS mức cao: ảnh 3, 9, 12, 17, 19, 21, 23, 26, 28, 31, 33 (I-001 đến I-011). Đã xoá hai dòng ví dụ của mẫu. 20 ảnh trong `ket-qua/issue/` khớp đường dẫn ở I-001 đến I-020. Các issue hồ sơ I-021 đến I-028 ghi tên bảng, khoá dòng và cột thay cho ảnh.
- **Ô 4** (`report/team/group_report.md`): số cờ theo phần và số issue khớp với report và issue list (53 cờ, 28 issue, 27 lỗi thật, 1 hợp lệ).

## Điều rút ra

Cờ `danh_tinh` ở `cab_2252.mp4` (report dòng 4) nằm trong report nhưng chưa có trong issue list, tức là chưa ai mở. Cờ đầu tiên cùng quy tắc, I-021 (`cab_2019.mp4`, "GPS tắt khi thu"), là cờ hợp lệ. Vì vậy nếu suy theo đó thì dễ coi cờ này cũng là báo nhầm. Tôi mở `lo/CAB-B01/hoso/manifest.csv` để kiểm tay: cột `ghi_chu` của `cab_2252.mp4` (P008, consent C008) ghi `GPS 21.0285,105.8542 bãi thử`. Dòng này có toạ độ thật, nên là **lỗi lộ vị trí thật**. Việc cần làm là xoá toạ độ khỏi `ghi_chu`. Cùng một quy tắc và cùng một chữ "GPS" có thể cho một cờ hợp lệ và một lỗi thật, nên phải mở từng dòng rồi mới quyết, không suy theo cờ khác. Tôi đề xuất bổ sung ca này vào issue list. Lỗi này cũng củng cố quyết định Hold vì lý do danh tính.


