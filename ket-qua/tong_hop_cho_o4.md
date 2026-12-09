# Tổng hợp đối chiếu cờ CAB-B01 — gửi người làm Ô 4

Nguồn: `ket-qua/report_CAB-B01.csv` (53 cờ, đã kiểm lại khớp script hiện tại) và `ket-qua/issue_list.csv` (28 issue).
Chi tiết từng cờ (bằng chứng, quyết định, việc cần làm): `ket-qua/issue_list.csv`; ảnh bằng chứng: `ket-qua/issue/`.

## 1. Máy quét gì (điền mục 1 của Ô 4)

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 real, 54 synth), 56 phiếu, ma trận 3×5 ô | 27 | 24 (3 cờ `o_thieu` mức tb) |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame, 11 sự kiện, 143 695 dòng điểm mặt | 15 (ở 7 clip) | 13 (2 cờ `ear_vs_nhan` mức tb) |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 150 seatbelt, 10 child_seat, 7 item), 1 632 dòng pose | 11 (ở 11 ảnh) | 11 |

## 2. Người xem gì (điền mục 2)

- Đã mở **28 cờ**: toàn bộ 11 cờ OMS mức cao, 7 cờ DMS (mỗi mã quy tắc 1 cờ), 2 cờ Bài 3, 8 cờ hồ sơ (mỗi mã 1 cờ + 1 ca nghi bẫy).
- Kết quả: **27 lỗi thật, 1 hợp lệ** (I-021, "GPS tắt khi thu") → precision ước lượng **≈ 96%**.
- 4 ca cờ đúng nhưng sửa khác chỗ: I-001 (seat), I-002 (age), I-007 (belt=unknown thay vì vẽ mặt nạ), I-018 (điểm Bài 3 lóa kính, nhãn eye đúng).
- Cờ trùng cùng một lỗi: report dòng 33/34 (cab_1001), 37/41 (cab_1004 92–109), 38/39 (cab_1007). 14 cờ `phieu_khong_hop_le` chỉ đến từ 3 phiếu (C021, C045, C026).

**Mẫu kiểm tay ngoài cờ**: 8 ảnh OMS, 2 clip DMS, toàn bộ cột ghi_chu và tên file trong manifest. Ảnh OMS chọn một phần theo rủi ro (có child_seat, người nghiêng), một phần ngẫu nhiên.

| Mục | Kết quả | Loại lỗi (mã nâng cao) |
|---|---|---|
| oms 6, 7, 11, 24, 37 | ổn: xe trống chỉ có item; người lớn bế trẻ; 5 người đủ nhãn; khoanh tay; ghế trẻ em trống (đúng kịch bản OMS-02) | — |
| oms 15 | **lỗi**: trẻ ngồi trong child_seat #106 ở S4 nhưng person #107 ghi seat=S5 | `ghe_tre_lech` |
| oms 36 | **lỗi**: child_seat #237 ở S3 có trẻ ngồi nhìn thấy rõ nhưng không có nhãn person | `ghe_tre_khong_tre` / thiếu nhãn trẻ |
| oms 38 | **lỗi**: #246 nghiêng đầu sang S4 nhưng hông (12–13) và dây #247–248 ở S3 → seat phải là S3 | `seat_theo_hong` |
| cab_1006 | ổn: không sự kiện, đúng kịch bản DMS-06 | — |
| cab_1008 | **nghi lỗi**: frame ~127–173 MAR ≈ 1 (há miệng lớn) nhưng nhãn mouth xen kẽ talk/closed, không có sự kiện yawn | `mar_vs_nhan` |
| manifest cab_2078 | **lỗi**: ghi_chu "bãi thử 21.0131, 105.7768": toạ độ không có chữ GPS | `danh_tinh_gps_nang_cao` |
| manifest cab_2276 | **lỗi**: ghi_chu có biển số "30A-512.34" | `danh_tinh_bien_so` |
| manifest tran.thi.binh_dms03.mp4 | **lỗi**: tên thật chữ thường trong tên file (P031) | `danh_tinh_ten_nang_cao` |

→ OMS: 3/8 ảnh không bị cờ vẫn có lỗi. Mẫu có chọn theo rủi ro nên tỉ lệ này cao hơn thực tế; ước lượng thận trọng **≈ 4–10 trong 29 ảnh không bị cờ** còn lỗi. Hồ sơ: **3 chỗ lộ danh tính bị lọt**.

## 3. Rủi ro đã biết (điền mục 3)

- **Script chưa thấy**: các quy tắc nâng cao chưa làm (4 hàm `tuychon_*` còn `pass`), gồm:
  - danh tính dạng chữ thường, toạ độ không có chữ GPS, biển số;
  - seat theo hông;
  - trẻ/ghế trẻ em lệch ghế, ghế trẻ em có trẻ mà không có nhãn;
  - belt=fastened không có căn cứ;
  - MAR so với nhãn mouth, số sự kiện so với kịch bản.
  Ngoài ra script không thấy box lỏng/lệch và nhãn thiếu hẳn.
- **Quy tắc còn báo nhầm**:
  - `danh_tinh` bắt chữ "GPS" kể cả "GPS tắt". Sửa: chỉ cờ khi có toạ độ dạng số.
  - `thieu_mat_na` không tách "thiếu mặt nạ" với "belt không có căn cứ" (I-007). Sửa: kiểm vai Visible trước.
  - `ear_vs_nhan` gặp người đeo kính bị lóa (I-018). Cờ đúng nhưng phải sửa điểm, không sửa nhãn.

## 4. Gợi ý quyết định lô (để người làm Ô 4 chốt)

Đề xuất **Hold**. Lý do: lỗi pháp lý/đồng ý và rò rỉ tập phải xử lý trước khi gửi:

- **Đồng ý**:
  - P021 đã rút phiếu nhưng 5 clip vẫn trong lô (I-024);
  - phiếu C045 do nhân viên tick (4 clip) và C026 thiếu tick rut_lai (5 clip);
  - cab_2033 và cab_2275 thiếu phiếu (I-023);
  - cab_2094 dùng phiếu của người khác (I-025).
- **Danh tính**: tên thật trong tên file (I-022), và thêm 3 chỗ lộ phát hiện ngoài cờ (cab_2078, cab_2276, tran.thi.binh_dms03.mp4).
- **Chia tập**: synthetic trong test (I-026), P002 rò rỉ train/test (I-027).
- **Phủ dữ liệu**: ô khau_trang × nang_gat 0 clip, dem_ir 7, ham 8 (< 10) (I-028).
- **Nhãn**: 11 lỗi OMS và 9 lỗi DMS/Bài 3 đã xác nhận; sửa được theo cột `viec_can_lam`, không cần thu lại.

Việc phải xong trước khi gửi:
1. xoá dữ liệu P021;
2. xin lại phiếu C045, C026, và phiếu cho cab_2033, cab_2275;
3. đổi tên/xoá metadata lộ danh tính;
4. sửa chia tập;
5. sửa 20 nhãn theo issue list;
6. thu thêm clip cho 3 ô ma trận thiếu.
