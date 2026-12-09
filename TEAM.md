# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: N001
- Level/lớp: L2B
- URL fork public: https://github.com/PDTnhah/K5-L2B-DAY23-N001-CabinDataQC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603233 | Nguyễn Thị Hương Giang | Tổng hợp Ô 4 và đề xuất quyết định lô | Nhóm (đã xác nhận) |
| 2A202603326 | Nguyễn Ngọc Đức | Soát fork và hồ sơ nộp | Nhóm (đã xác nhận) |
| 2A202603343 | Phạm Duy Thanh | Setup, viết script QC; đối chiếu cờ DMS, OMS và hồ sơ | Nhóm (đã xác nhận) |
| 2A202604065 | Trần Trọng Thái | Setup và tích hợp script | Nhóm (đã xác nhận) |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Phạm Duy Thanh | `src/kiem_cabin.py`: làm TODO-1 đến TODO-7 (phiếu đồng ý, chia tập/ma trận phủ, sự kiện DMS, EAR theo ngưỡng từng clip, cấu trúc Bài 3, mặt nạ Bài 2, pose Bài 4); chạy trên `lo/CAB-B01` ra `ket-qua/report_CAB-B01.csv` (53 cờ: 27 hồ sơ, 15 DMS, 11 OMS), chạy lại khớp từng dòng; commit `c60573b` |
| Setup và tích hợp script | Trần Trọng Thái | `.venv` Python 3.10.7 + `requirements.txt` + `opencv-python` (máy không có FFmpeg); `python -m unittest discover -s tests` 8/8 OK; lô luyện 38 cờ, precision 92,9%, recall 100% (40/40 điểm bắt buộc); chạy lại `src/kiem_cabin.py lo/CAB-B01` tái tạo đúng 53 cờ của `ket-qua/report_CAB-B01.csv`; ba lệnh `xem.py` tạo PNG |
| Đối chiếu cờ DMS, OMS và hồ sơ | Phạm Duy Thanh | `ket-qua/issue_list.csv` (28 issue: 27 lỗi thật, 1 hợp lệ I-021; đủ 11 cờ OMS mức cao); 20 ảnh bằng chứng `ket-qua/issue/I-001`–`I-020`; kiểm ngoài cờ (8 ảnh OMS, 2 clip DMS, ghi_chu và tên file manifest) và bản tổng hợp `ket-qua/tong_hop_cho_o4.md` gửi người làm Ô 4 |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Thị Hương Giang | `report/team/group_report.md`, `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv`; nhóm đã xác nhận nội dung |
| Soát fork và hồ sơ nộp | Nguyễn Ngọc Đức | Đối chiếu fork theo `SUBMISSION.md`: `ket-qua/report_CAB-B01.csv` (53 cờ), `ket-qua/issue_list.csv` (28 issue, đủ 11 cờ OMS mức cao), 20 ảnh trong `ket-qua/issue/`, `ket-qua/prompt_ai.md`, báo cáo cá nhân trong `report/team/`; chạy lại script trên `lo/CAB-B01` và kiểm `git status` |
