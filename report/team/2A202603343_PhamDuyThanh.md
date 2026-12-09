# Báo cáo cá nhân · Day 23

- MSSV: 2A202603343
- Họ và tên: Phạm Duy Thanh
- Tên nhóm: N001

## Phần việc và bằng chứng

Tôi phụ trách setup, viết script QC và đối chiếu cờ DMS, OMS và hồ sơ của lô CAB-B01 (commit `c60573b`).

**1. Script `src/kiem_cabin.py`: làm đủ 7 TODO bắt buộc**

- TODO-1 (`todo1_hoso_phieu`, Ô 2): kiểm phiếu đồng ý của từng clip thật. Các mã quy tắc là `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`. Phiếu không hợp lệ khi thiếu tick, người tick không phải người tham gia, hoặc phiếu đã rút. Theo README, tôi bỏ lời gọi `hoso_thieu_phieu_co_ban` để không ra cờ trùng.
- TODO-2 (`todo2_hoso_chia_tap_ma_tran`, Ô 1 và Ô 3): kiểm `synth_trong_test`, `ro_ri_nguoi` (một người có clip ở cả train và test) và `o_thieu`. Ma trận đếm clip thật theo phụ kiện × ánh sáng, so với `muc_tieu.json`.
- TODO-3 (`todo3_dms_su_kien_vs_frame`): đối chiếu hai chiều giữa sự kiện và nhãn frame. Các mã là `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le` (gồm cả nhãn để trống) và `chong_lan`.
- TODO-4 (`todo4_dms_ear`): ngưỡng EAR tính riêng cho từng clip, bằng 45% trung vị EAR lúc mắt mở. Đoạn lệch phải dài từ 5 frame trở lên. Đoạn lệch của hai mắt được gộp thành một câu hỏi `ear_vs_nhan`, mức tb.
- TODO-5 (`todo5_bai3_cau_truc`): `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`. Các frame liền nhau được gộp thành đoạn bằng `gop_frame`.
- TODO-6 (`todo6_bai2_mat_na`): vẽ polygon thành mặt nạ nhị phân bằng PIL/numpy để kiểm `thieu_mat_na`, `mat_na_phu_tay` (cổ tay Visible nằm trong mặt nạ dây chéo) và `mat_na_trung` (giao > 30% diện tích mặt nạ nhỏ hơn). Tôi bỏ qua trường hợp mặt nạ dây chéo có nhưng gán nhầm ghế, để không báo nhầm thành thiếu mặt nạ.
- TODO-7 (`todo7_bai4_pose`): `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (dưới 6 điểm Visible) và `pose_dao_lr` (chỉ so vai và hông, không so cổ tay vì khoanh tay là hợp lệ).

**2. Report tái tạo**: `ket-qua/report_CAB-B01.csv` có 53 cờ, gồm 27 hồ sơ, 15 DMS và 11 OMS. Ngày 09/12 tôi chạy lại `python src/kiem_cabin.py lo/CAB-B01`, kết quả khớp từng dòng với file đã nộp.

**3. Đối chiếu cờ và issue list**: `ket-qua/issue_list.csv` có 28 issue, mỗi issue có vị trí, bằng chứng, điều khoản guideline, người xử lý và việc cần làm. Tôi mở đủ 11 cờ OMS mức cao (I-001 đến I-011) và mỗi mã quy tắc DMS, Bài 3, hồ sơ ít nhất một cờ. Kết quả là 27 lỗi thật và 1 cờ hợp lệ (I-021), nên precision ước lượng khoảng 96%. Ảnh bằng chứng I-001 đến I-020 nằm trong `ket-qua/issue/`.

**4. Kiểm ngoài cờ và bản tổng hợp gửi người làm Ô 4**: `ket-qua/tong_hop_cho_o4.md`. Tôi kiểm tay 8 ảnh OMS, 2 clip DMS và toàn bộ cột ghi_chu cùng tên file trong manifest. Kết quả phát hiện 3 ảnh OMS lỗi bị lọt (oms 15, 36, 38), 1 nghi lỗi MAR ở cab_1008 và 3 chỗ lộ danh tính bị lọt (cab_2078, cab_2276, `tran.thi.binh_dms03.mp4`). Bản này cũng có đề xuất Hold; bạn Giang đã dùng nó để chốt Ô 4.

## Điều rút ra

**Cờ cần kiểm tay: I-018 (cab_1003, frame 154–171, `ear_vs_nhan`).** Script báo nhãn `eye=open` trong khi EAR mắt trái chỉ khoảng 0,04, so với mức mở 0,21 của clip. Nếu tin máy thì sẽ sửa nhãn thành `closed`. Khi mở frame 162 và phóng to, tôi thấy mắt vẫn mở, có vệt lóa trên kính (P017 đeo kính), còn các điểm 14–21 bị dồn thành một đường. Vậy cờ đúng nhưng chỗ sai là điểm Bài 3, không phải nhãn. Cách sửa là giữ `eye=open` và đặt lại điểm mí mắt theo viền mắt nhìn thấy. Đây cũng là lý do tôi tính ngưỡng EAR theo từng clip thay cho ngưỡng chung 0,2, và để cờ này ở mức tb dưới dạng câu hỏi chứ không coi là lỗi chắc chắn. I-001, I-002 và I-007 có cùng bài học: cờ đúng nhưng sửa khác chỗ, ví dụ I-007 cần đổi `belt` thành `unknown` chứ không vẽ thêm mặt nạ.

**Lỗi có thể bỏ lọt.** Các quy tắc nâng cao chưa làm: 4 hàm `tuychon_*` còn `pass`. Vì vậy script chưa bắt được danh tính viết chữ thường, tọa độ không có chữ "GPS", biển số, seat tính theo hông, trẻ hoặc ghế trẻ em lệch ghế, và MAR so với nhãn mouth. Kiểm tay ngoài cờ đã thấy đúng các loại lỗi này. Ngoài ra, quy tắc `danh_tinh` báo nhầm I-021 ("GPS tắt khi thu" nhưng không có tọa độ). Trước Day 24, tôi sẽ sửa `danh_tinh` để chỉ cờ khi có tọa độ dạng số, và làm `tuychon_danh_tinh_nang_cao` cùng `tuychon_oms_nang_cao` (`seat_theo_hong`, `ghe_tre_lech`, `belt_khong_can_cu`). Sau đó tôi chạy lại trên CAB-B01 để kiểm tra script bắt được các ca oms 15, 36, 38, cab_2078 và cab_2276 mà không phát sinh cờ nhầm mới.
