# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

- **Người lập:** Nguyễn Thị Hương Giang
- **Ngày:** 09/12/2026
- **Guideline:** Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 real, 54 synthetic), 56 phiếu, ma trận 3×5 ô | 27 | 24 (3 cờ `o_thieu` mức trung bình) |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame, 11 sự kiện, 143.695 dòng điểm mặt | 15 ở 7 clip | 13 (2 cờ `ear_vs_nhan` mức trung bình) |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 150 seatbelt, 10 child_seat, 7 item), 1.632 dòng pose | 11 ở 11 ảnh | 11 |

Tổng report: 53 cờ. Số liệu lấy từ `ket-qua/report_CAB-B01.csv` và đối chiếu với bản script hiện tại.

## 2. Người xem gì

- Đã mở và đối chiếu 28 cờ: toàn bộ 11 cờ OMS mức cao, 7 cờ DMS (lấy mẫu theo mã quy tắc), 2 cờ Bài 3 và 8 cờ hồ sơ (lấy mẫu các mã quy tắc và một ca nghi bẫy). Bằng chứng nằm trong `ket-qua/issue_list.csv` và ảnh trong `ket-qua/issue/`.
- Kết quả xác nhận: 27 lỗi thật, 1 cờ hợp lệ (I-021, ghi “GPS tắt” nhưng không có tọa độ). Precision trên mẫu cờ đã mở: 27/28 ≈ 96,4%.
- Bốn cờ đúng nhưng vị trí sửa khác với gợi ý ban đầu: I-001 (sửa thuộc tính seat), I-002 (sửa age), I-007 (đổi belt thành `unknown`, không vẽ mặt nạ), I-018 (nhãn mắt đúng; điểm bị lóa kính cần xem lại).
- Có cờ trùng cùng hiện tượng ở report dòng 33/34 (cab_1001), 37/41 (cab_1004, frame 92–109) và 38/39 (cab_1007). 14 cờ `phieu_khong_hop_le` quy về 3 phiếu (C021, C045, C026), nên cần sửa phiếu theo mã phiếu thay vì coi mỗi cờ là lỗi độc lập.

**Kiểm ngoài các cờ:** mở 8 ảnh OMS, 2 clip DMS; kiểm toàn bộ cột `ghi_chu` và tên file trong manifest. Mẫu OMS có chọn theo rủi ro (có ghế trẻ em, người nghiêng) và một phần ngẫu nhiên.

| Mục kiểm ngoài cờ | Kết quả |
|---|---|
| OMS 6, 7, 11, 24, 37 | Hợp lệ: xe trống chỉ có item; người lớn bế trẻ; đủ nhãn người; khoanh tay; ghế trẻ em trống đúng kịch bản OMS-02 |
| OMS 15 | Lỗi: trẻ trong child_seat #106 ở S4 nhưng person #107 ghi seat=S5 (`ghe_tre_lech`) |
| OMS 36 | Lỗi: child_seat #237 ở S3 có trẻ nhìn thấy nhưng thiếu nhãn person (`ghe_tre_khong_tre`) |
| OMS 38 | Lỗi: đầu nghiêng sang S4 nhưng hông (12–13) và dây #247–248 ở S3; seat cần là S3 (`seat_theo_hong`) |
| cab_1006 | Hợp lệ: không có sự kiện, khớp kịch bản DMS-06 |
| cab_1008 | Nghi lỗi: khoảng frame ~127–173 có MAR ≈ 1 nhưng nhãn mouth xen kẽ talk/closed, không có sự kiện yawn; cần người gán nhãn xác minh (`mar_vs_nhan`) |
| manifest cab_2078 | Lỗi: ghi chú có tọa độ `21.0131, 105.7768` nhưng không có chữ GPS (`danh_tinh_gps_nang_cao`) |
| manifest cab_2276 | Lỗi: ghi chú lộ biển số `30A-512.34` (`danh_tinh_bien_so`) |
| manifest tran.thi.binh_dms03.mp4 | Lỗi: tên thật dạng chữ thường trong tên file, P031 (`danh_tinh_ten_nang_cao`) |

Trong 8 ảnh OMS không bị cờ đã chọn, phát hiện 3 ảnh có vấn đề. Do mẫu nhỏ và có chọn theo rủi ro, chưa đủ cơ sở ngoại suy đáng tin cậy cho 29 ảnh OMS không bị cờ; hiện xác nhận ít nhất 3 lỗi ngoài cờ và cần mở rộng mẫu ngẫu nhiên để ước lượng phần còn lọt. Ngoài ra phát hiện 3 chỗ lộ danh tính ngoài các cờ đã lấy mẫu.

## 3. Rủi ro đã biết

- Script chưa kiểm các quy tắc nâng cao trong 4 hàm `tuychon_*`: tên thật dạng chữ thường, tọa độ không có chữ GPS, biển số; seat theo hông; child_seat/person lệch ghế hoặc thiếu nhãn trẻ; belt=fastened không có căn cứ; MAR so với nhãn mouth và số sự kiện so với kịch bản.
- Script không phát hiện đáng tin cậy box lỏng/lệch hoặc nhãn bị thiếu hoàn toàn. Kiểm tay ngoài cờ đã tìm thấy lỗi OMS và dấu hiệu lỗi DMS; cần mở rộng lấy mẫu trước khi kết luận chất lượng toàn lô.
- `danh_tinh` còn báo nhầm khi ghi “GPS tắt”; nên kiểm theo mẫu tọa độ thực. `thieu_mat_na` có thể báo đúng hiện tượng nhưng hành động đúng là sửa belt thành `unknown` nếu không nhìn thấy dây (I-007). `ear_vs_nhan` có thể do điểm mặt bị lóa kính, không nên tự động sửa nhãn mắt (I-018).
- Số cờ không đồng nghĩa số lỗi độc lập: có cờ trùng và nhiều cờ cùng bắt nguồn từ một phiếu. Cần theo dõi theo mã issue/đối tượng khi sửa.

## 4. Quyết định lô: Hold

**Lý do:** chưa phát hành vì còn lỗi đồng ý và rò rỉ thông tin/dữ liệu cần xử lý; ngoài ra còn lỗi chia tập và nhãn đã xác nhận. Căn cứ gồm:

- Phiếu đồng ý: P021 đã rút nhưng 5 clip vẫn trong lô (I-024); phiếu C045 do nhân viên tick và C026 thiếu tick `rut_lai`; cab_2033 thiếu consent_id dù có phiếu C035 hợp lệ (I-023), còn cab_2275 thiếu consent_id và chỉ ghi “đã đồng ý miệng” (cờ `thieu_phieu` trong report); cab_2094 dùng phiếu của người khác (I-025).
- Danh tính: tên thật trong tên file (I-022), cùng các phát hiện ngoài cờ ở cab_2078, cab_2276 và tran.thi.binh_dms03.mp4.
- Chia tập: synthetic nằm trong test (I-026), P002 xuất hiện ở cả train và test (I-027).
- Phủ dữ liệu: các ô khau_trang × nang_gat = 0 clip, dem_ir = 7, ham = 8, đều dưới mục tiêu 10 (I-028).
- Nhãn: 11 lỗi OMS và 9 lỗi DMS/Bài 3 được xác nhận; sửa theo `viec_can_lam` trong issue list, sau đó chạy QC và kiểm lại.

**Điều kiện để xem xét phát hành:** loại khỏi lô dữ liệu của P021 và xử lý đúng quy trình rút đồng ý; xin/hoàn thiện phiếu hợp lệ cho các clip liên quan; xóa hoặc ẩn danh tên, tọa độ và biển số; sửa chia tập để không có synthetic trong test và không rò rỉ person giữa train/test; sửa các nhãn theo issue list; bổ sung dữ liệu cho các ô ma trận thiếu; chạy lại script trên CAB-B01 và kiểm tay xác nhận các lỗi đã được khắc phục. Chỉ chuyển sang Release sau khi các mục trên được đóng và người phụ trách xác nhận.
