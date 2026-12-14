# Báo cáo cá nhân — CaoThiThuyHien-2A202603193

## 1. Thông tin thành viên

- Họ tên: Cao Thị Thúy Hiền
- MSSV: `2A202603193`
- Email: `hiwn1222@gmail.com`
- Bí danh & vai trò trong nhóm: `P3` — Trưởng QC (phụ trách kiểm định `sequence_04`, lập bảng đối chiếu độ lệch xe đỗ/xe chạy & hồi quy Nhánh B/C, hoàn thiện phiếu `ket-qua/qc6.csv`, `ket-qua/decision.md` và `report/team/group_report.md`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ:** Đề xuất giữ `no_support_frames: 3` (đi kèm `min_points: 10`) và `calib_min_frames: 3`, đồng thời bổ sung ngưỡng `max_ground_offset_m: 0.30` cho luật Nhánh B `floating_box`. Căn cứ số liệu: trên 4 sequence, 40/41 track có lượng điểm LiDAR rất dày (`336–404` điểm/frame) và đáy hộp chạm sát mặt đường `z = -1.80 m` (sai lệch tối đa `0.07 m`), riêng track ma `track_id=90` của `sequence_04` rơi thẳng về `0` điểm suốt 8 frame liên tiếp (`frame 4–11`). Ngưỡng `3 frame` đủ chặt để chặn nhiễu thoáng qua 1–2 frame do che khuất tạm thời nhưng bắt gọn mọi chuỗi ghost box và lệch calibration kéo dài.
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao):** Cờ `no_support` (`< 10 pts`) tại `sequence_04`, `frame 5`, `track_id=90` trên `cam05` (kiểm chéo thêm tại `frame 11` trên `cam01`). Kết quả: **Cờ đúng**. Cuboid `track_id=90` có kích thước chuẩn xe con (`4.50 x 1.80 x 1.50 m`) nhưng bên trong chứa **0 điểm LiDAR**, nằm ngoài góc nhìn `cam03` và vùng hình chiếu `[759..905, 518..591]` trên ảnh `cam05` (cũng như `[1297..1466, 518..597]` trên `cam01`) chỉ là mặt đường trống không có phương tiện nào → xác nhận hộp ma (`MDL`/`LBL`) tồn tại từ frame 4 đến frame 11.
- **Một lần đổi ý khi thấy số liệu mới:** Ở `sequence_04`, ban đầu nhìn `track_health_04.csv` thấy độ lệch trung vị nhóm xe đỗ trên `cam05` (`3.08 px`) cao hơn nhóm xe chạy (`2.31 px`) và `track_id=5` có `median_residual_px = 8.5 px`, tôi thoáng nghi `sequence_04` bị chớm lệch calibration. Nhưng khi kiểm tra riêng từng track và chạy luật `lidar_span_mismatch`, tôi phát hiện `track_id=5` bị vẽ dài gấp đôi xe thật (`l = 9.50 m` trong khi cụm LiDAR chỉ dài `4.77 m`, `span/l = 0.50`), làm tâm hình chiếu 2D của riêng hộp này bị kéo lệch `8.5 px` trong khi 9 track còn lại đều khớp `1.5–4.4 px`. Nhờ đó tôi đổi quyết định từ "nghi ngờ cảm biến `cam05`" sang **Release cảm biến cả 3 camera của `sequence_04` và chỉ Rework nhãn `track_id=5` + xóa `track_id=90`**.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:** Bảng kết hợp **độ lệch trung vị xe đỗ (`static_med`) vs xe chạy (`moving_med`)** và **độ dốc hồi quy theo tốc độ**: chỉ khi cả `static_med` lẫn `moving_med` cùng vượt ngưỡng `~8.7 px` (`0.5 deg`) và độ dốc theo tốc độ xấp xỉ `0` mới kết luận lỗi calibration; nếu `static_med ~ 2 px` mà `moving_med` vọt cao kèm độ dốc dương rõ rệt (`+2.17 px/(m/s)` như `seq03 cam05`) thì chắc chắn là lỗi đồng bộ.

## 3. Bằng chứng

- Các tệp và dòng phụ trách trong `ket-qua/`:
  - Toàn bộ 15 dòng `camera × sequence` trong [ket-qua/qc6.csv](../../ket-qua/qc6.csv) và bảng quyết định đơn vị nhỏ nhất trong [ket-qua/decision.md](../../ket-qua/decision.md).
  - Xác nhận 4 cờ của [ket-qua/flags_04.csv](../../ket-qua/flags_04.csv) và 3 lượt mở ảnh (`reviewer = P3`, dòng `15..17`) trong [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv).
  - Bảng độ lệch trung vị Xe đỗ vs Xe chạy theo 12 kênh camera (Mục 3) và bảng hồi quy tuyến tính (Mục 4.2) trong [ket-qua/check_report.md](../../ket-qua/check_report.md), cùng báo cáo tổng hợp [report/team/group_report.md](group_report.md).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Đây là chữ ký đặc trưng của **lỗi lệch đồng bộ thời gian (time-sync mismatch)** giữa đồng hồ camera và LiDAR. Xe đỗ có vận tốc bằng 0 nên lệch thời gian không tạo ra độ dịch không gian trên ảnh, trong khi xe chạy dịch chuyển $\Delta s = v \cdot \Delta t$ giữa thời điểm quét LiDAR và thời điểm phơi sáng camera gây lệch `10 px`. Mã nguyên nhân gốc là **`SNS`** (cảm biến/trigger đồng bộ) hoặc **`PRC`** (quy trình ghép frame theo timestamp).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Khóa ngưỡng trước khi chạy `sequence_05` giúp tách biệt hoàn toàn giai đoạn **thiết kế/hiệu chỉnh luật** (`sequence_01..04`) với giai đoạn **kiểm thử độc lập** (`sequence_05`). Nếu được sửa ngưỡng sau khi xem `sequence_05`, nhóm sẽ vô tình tinh chỉnh ngưỡng để bắt vừa khít lỗi của riêng sequence đó (overfitting), làm mất giá trị kiểm chứng khách quan của tiêu chí bàn giao lô.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời:
     - **Hai nguyên nhân có thể:** (1) **Hoán đổi `track_id` (`ID swap`, mã `LBL`)** giữa hai xe con khác nhau đứng cách nhau khoảng `8 m` giữa hai frame cách nhau `0.1 s`; hoặc (2) **Cuboid bị dịch/vẽ nhầm tọa độ đột biến (`annotation jump` / `ghost box`, mã `LBL` hoặc `MDL`)** khiến hộp nhảy vọt ~8 m khỏi chiếc xe thật trong 1 frame.
     - **Một lượt mở ảnh để phân biệt:** Mở ảnh camera tại **frame ngay sau bước nhảy (`frame_to`)** nơi nhìn thấy cả vị trí cũ lẫn vị trí mới của track: nếu tại vị trí mới hộp đang bọc quanh **một chiếc xe thứ hai có thật** còn chiếc xe ban đầu vẫn nằm ở vị trí cũ (với ID bị tráo) thì là **ID swap**; nếu vị trí mới không có chiếc xe nào trên ảnh (và ít/không có điểm LiDAR) thì là **vẽ nhảy hộp / hộp ma**.
