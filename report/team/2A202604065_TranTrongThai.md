# Báo cáo cá nhân · Day 23

- MSSV: 2A202604065
- Họ và tên: Trần Trọng Thái
- Tên nhóm: N001

## Phần việc và bằng chứng

Tôi phụ trách **setup và tích hợp script** cho cả nhóm: dựng môi trường chạy được toàn bộ pipeline trong `README.md` trên máy Windows, rồi kiểm rằng script trong `src/` chạy đúng và tái tạo lại được report đã nộp.

Việc đã làm và bằng chứng:

- **Môi trường:** tạo `.venv` (Python 3.10.7, thư mục đã bị `.gitignore` bỏ qua), cài `requirements.txt` (numpy, Pillow, matplotlib) và thêm `opencv-python` vì `src/xem.py` cần đọc frame video mà máy này không có FFmpeg trong PATH. Lệnh dùng: `.\.venv\Scripts\python.exe` thay cho `python` (PowerShell không cần kích hoạt).
- **Test đơn vị:** `.venv\Scripts\python.exe -m unittest discover -s tests -v` → 8/8 test OK.
- **Lô luyện:** chạy `src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` rồi `src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv` → 38 cờ, precision bắt buộc 92,9%, recall bắt buộc 100%, **40/40 điểm script bắt buộc** (mục tiêu luyện tập: recall ≥ 80%, precision ≥ 70%). Còn 5 lỗi điểm cộng bị bỏ lọt vì bốn hàm `tuychon_*` chưa làm.
- **Lô chấm:** chạy lại `src/kiem_cabin.py lo/CAB-B01 --out <tệp tạm>` và so với `ket-qua/report_CAB-B01.csv` đã nộp → **53 cờ, giống hệt từng dòng**, nên report trên fork đúng là do phiên bản script hiện tại sinh ra (không có chênh lệch khi tái tạo).
- **Ba lệnh xem ảnh** (checkpoint "Trước thực hành"): `xem.py oms luyen/CAB-L01 9`, `xem.py ear luyen/CAB-L01 cab_9002`, `xem.py dms luyen/CAB-L01 cab_9002 85` đều tạo PNG.
- **Điền `TEAM.md`:** thêm dòng thành viên và dòng bằng chứng cho việc "Setup và tích hợp script".

## Điều rút ra

Thiếu FFmpeg không làm script QC sai, nhưng làm `xem.py dms` chết với lỗi "Cần OpenCV đọc được clip hoặc ffmpeg có trong PATH". Đây là lỗi môi trường chứ không phải lỗi logic, nên cách xử lý đúng là cài `opencv-python` vào `.venv` chứ không sửa code. Bài học: khi một cờ hay một ảnh không mở được, phải phân biệt lỗi môi trường với lỗi dữ liệu trước khi đổ cho nhãn.

Điểm thứ hai là report phải **tái tạo được**. Tôi chạy lại trên `lo/CAB-B01` rồi so từng dòng với tệp đã nộp: khớp hệt 53 cờ. Nếu sau này ai sửa `src/` mà quên chạy lại, phần chênh lệch sẽ lộ ra ngay ở bước này, và Coach cũng chạy lại script trước khi chấm.

Trước Day 24, tôi sẽ giữ `.venv` dùng chung cho nhóm, thêm ghi chú cài `opencv-python` vào quy trình setup, và chạy lại bước tái tạo report mỗi lần `src/` thay đổi để report trong `ket-qua/` luôn khớp script.
