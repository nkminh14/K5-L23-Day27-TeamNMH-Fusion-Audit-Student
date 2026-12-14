# Báo cáo cá nhân — VuThiNhung-2A202603156

## 1. Thông tin thành viên

- Họ tên: Vũ Thị Nhung
- MSSV: `2A202603156`
- Email: `vuthinhung061005@gmail.com`
- Bí danh & vai trò trong nhóm: `P2` — Trưởng nhật ký & Điều phối (quản lý độc quyền `ket-qua/audit_log.csv` giữ kỷ luật quỹ 30 lượt, phụ trách kiểm định `sequence_03`, tổng hợp bảng Precision trong `check_report.md` và biên soạn 5 slide `present.pdf`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ:** Đề xuất `yaw_jump_deg: 90` và `v_max_car_ms: 35` từ thống kê 41 track trên 4 sequence. Trong `track_health_01..04.csv`, 40/41 track có `max_yaw_jump_deg = 0.0 deg` (xe đi thẳng hoặc đỗ yên), duy nhất `sequence_03` `track_id=2` nhảy góc `180.0 deg`, nên đặt `90 deg` nằm chính giữa khoảng an toàn `[0, 180]`. Với tốc độ tức thời giữa 2 frame liên tiếp (`0.1 s`), xe chạy nhanh nhất chỉ đạt `14.07 m/s` (~51 km/h), trong khi ca lỗi trên `sequence_03` (`track_id=4` và `track_id=6`) vọt lên `84.5 m/s`, do đó `v_max_car_ms: 35` (~126 km/h) không bao giờ bắt nhầm xe lưu thông bình thường.
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao):** Cờ `moving_only` (`moving-static 9.7 px`) tại `sequence_03`, `frame 3`, đối chiếu `track_id=1` (xe đỗ) và `track_id=8` (xe chạy `10.60 m/s`, nằm trọn vẹn trong khung hình) trên `cam05`. Kết quả: **Cờ đúng**. Trên cùng bức ảnh `cam05` tại frame 3, hộp chiếu của xe đỗ `track_id=1` bám sát thân xe (`lệch tâm 3.1 px`), nhưng hộp chiếu của xe chạy `track_id=8` trượt khỏi thân xe `16.3 px` (và `track_id=7` cạnh đó cũng trượt `14.7 px`) dọc theo hướng di chuyển dù cuboid 3D vẫn khớp đám mây điểm LiDAR.
- **Một lần đổi ý khi thấy số liệu mới:** Khi mới nhìn `flags_03.csv` thấy cờ `moving_only` trên `cam05` chỉ báo từ `frame 0` đến `frame 9`, tôi từng nghĩ lỗi đồng bộ tự biến mất từ `frame 10`. Nhưng khi xem dãy độ lệch từng frame (`13.8 px` ở frame 3 giảm dần còn `4.1–5.8 px` ở frame 10–13 và `1.4–2.8 px` ở frame 15–19) kết hợp tọa độ 3D, nhóm nhận ra các xe chạy `track 7..10` đang đi ra xa camera: cùng một độ trễ thời gian $\Delta t$ ở khoảng cách $Z$ lớn hơn tạo ra độ dịch pixel nhỏ hơn ngưỡng `5.5 px`. Vì vậy tôi đổi đề xuất từ "chỉ sửa frame 0–9" sang **Rework đồng bộ timestamp cho toàn bộ kênh `cam05` của `sequence_03`**.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:** Đặt một xe đỗ cạnh một xe chạy nhanh trên **cùng một frame và cùng một camera**: nếu xe đỗ khớp (`~2 px`) mà xe chạy lệch mạnh (`> 10 px`) và độ lệch pixel thay đổi theo tốc độ/khoảng cách thì chắc chắn là **lệch đồng bộ thời gian**, không phải xoay giá camera.

## 3. Bằng chứng

- Các tệp và dòng phụ trách trong `ket-qua/`:
  - Toàn bộ tệp nhật ký [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv) (kiểm soát tổng 16/30 lượt, trực tiếp thực hiện 6 lượt `reviewer = P2` ở các dòng `9..14` cho `sequence_03`).
  - Xác nhận 6 cờ trong [ket-qua/flags_03.csv](../../ket-qua/flags_03.csv) (`moving_only` trên `cam05`, `yaw_flip` trên `track 2`, cặp `implied_speed` và `accel_spike` trên `track 4 & 6`).
  - Bảng Precision `đúng/đã xem` (Mục 1 & Mục 2) trong [ket-qua/check_report.md](../../ket-qua/check_report.md) và bộ 6 slide báo cáo (5 slide chính + Slide 6 Xưởng tính năng CVAT) [ket-qua/present.pdf](../../ket-qua/present.pdf).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nằm ở **đồng bộ thời gian (time synchronization)** giữa luồng ảnh camera và luồng LiDAR/nhãn 3D: do xe đỗ đứng yên nên chụp trễ hay sớm một khoảng $\Delta t$ vị trí trên ảnh vẫn không đổi, còn xe đang chạy đã kịp di chuyển thêm quãng đường $v \cdot \Delta t$ gây lệch `10 px`. Mã nguyên nhân gốc là **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: `sequence_05` đóng vai trò tập **hold-out kiểm định độc lập**. Khóa ngưỡng bằng tag `lock-d27` trước khi mở `sequence_05` đảm bảo nhóm không thể gọt đẽo ngưỡng theo đáp án nhìn thấy sau, nhờ đó đánh giá trung thực tỷ lệ bắt trúng lỗi và tỷ lệ báo động giả của quy trình QC khi áp dụng vào sản xuất thực tế.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời:
     - **Hai nguyên nhân có thể:** (1) **Lỗi đổi nhãn ID (`ID swap`, mã `LBL`)** giữa hai xe ở cách nhau ~8 m giữa hai frame kế tiếp (`0.1 s`), giống hệt cặp `track_id=4` và `track_id=6` ở frame `11 -> 12` của `sequence_03`; hoặc (2) **Lỗi gán sai tọa độ 3D đột ngột (`position outlier / ghost jump`, mã `LBL` hoặc `MDL`)** làm tâm hộp của một chiếc xe bị kéo văng đi ~8 m khỏi thân xe thật.
     - **Một lượt mở ảnh để phân biệt:** Dành 1 lượt mở ảnh ở **frame sau bước nhảy** trên camera nhìn thấy vị trí mới của track: nếu hộp chiếu của track đang ôm khít **một chiếc xe thật khác** (trong khi chiếc xe cũ ở cách đó ~8 m vừa bị gắn sang ID khác hoặc mất ID) thì đó là **ID swap**; nếu hộp chiếu rơi vào vùng trống không có xe thật thì đó là **lỗi đặt sai tọa độ / hộp ma**.
