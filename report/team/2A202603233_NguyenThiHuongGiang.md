# Báo cáo cá nhân · Day 23

- MSSV: 2A202603233
- Họ và tên: Nguyễn Thị Hương Giang
- Tên nhóm: N001

## Phần việc và bằng chứng

Tôi phụ trách tổng hợp Ô 4 và đề xuất quyết định lô CAB-B01. Tôi đối chiếu report QC tái tạo với issue list: report có 53 cờ (27 hồ sơ, 15 DMS, 11 OMS); nhóm đã kiểm 28 cờ, xác nhận 27 lỗi thật và 1 cờ hợp lệ (I-021). Tôi ghi lại các rủi ro còn lọt, bằng chứng kiểm ngoài cờ và đề xuất Hold trong `report/team/group_report.md`. Nhóm đã rà soát và xác nhận nội dung. Bằng chứng: `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv`, `ket-qua/issue/` và các issue I-021, I-024, I-026–I-028.

## Điều rút ra

Một cờ QC là yêu cầu xem xét, không phải lệnh sửa nhãn tự động. I-021 là cờ hợp lệ vì ghi “GPS tắt” nhưng không có tọa độ. I-007 cần đổi `belt` thành `unknown` do dây không nhìn thấy, thay vì vẽ thêm mặt nạ; I-018 cần xem lại điểm mặt bị lóa kính, không sửa nhãn mắt ngay. Kiểm ngoài cờ cũng phát hiện 3 ảnh lỗi trong 8 ảnh OMS được chọn, nhưng mẫu nhỏ và có chọn theo rủi ro nên chưa thể ngoại suy cho toàn bộ ảnh chưa bị cờ.

Trước Day 24, tôi sẽ theo dõi cùng nhóm việc xử lý các issue về đồng ý, định danh, chia tập và nhãn; sau khi nhóm cập nhật, đối chiếu report QC mới trước khi đề xuất thay đổi quyết định Hold. Dữ liệu đầu vào của lab được giữ nguyên.
