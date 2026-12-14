# Báo cáo cá nhân — NguyenKhoaMinh-2A202603160

## 1. Thông tin thành viên

- Họ tên: Nguyễn Khoa Minh
- MSSV: `2A202603160`
- Email: `ngyenkhoaminh0104@gmail.com`
- Bí danh & vai trò trong nhóm: `P1` — Trưởng guideline & Người chạy lệnh (thiết lập ngưỡng `thresholds.yaml`, phát triển 5 luật tự viết Nhánh C trong `fusion_checks_l2.py`, kiểm định `sequence_01` & `sequence_02`, quản lý tag `lock-d27`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ:** Đề xuất `size_cv: 0.045` và `moving_speed_ms: 2.0` dựa trên phân bố toàn bộ 41 track của `track_health_01..04.csv`. Cụ thể, 38/41 track có `size_cv = 0.0`, 2 track bị đổi ID (`seq03` track 4, 6) có `size_cv = 0.0208–0.0210`, trong khi track trôi kích thước thật (`seq01` track 3) vọt lên `0.1111`; đặt `0.045` tách sạch hai hiện tượng. Về tốc độ, cụm 25 xe đỗ đều `<= 0.75 m/s` còn cụm 16 xe chạy đạt `6.77–13.36 m/s`, nên `2.0 m/s` chia tách hoàn hảo hai nhóm mà không lẫn nhiễu. Ngoài ra tôi cài đặt luật `lidar_span_mismatch` (`min_lidar_span_ratio: 0.85`) đo tỷ lệ chiều dài cụm điểm LiDAR trên chiều dài hộp.
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao):** Cờ `calib_step` tại `sequence_01`, `frame 8`, `track_id=2` (xe đỗ), `cam03`. Kết quả: **Cờ đúng**. Ở frame 7 hộp chiếu lên `cam03` còn ôm khít xe đỗ (`lệch tâm 0.8 px`), sang frame 8 cuboid 3D vẫn ôm nguyên 393 điểm LiDAR nhưng hình chiếu trên `cam03` dời sang trái `15.8 px` (`dx = -15.7 px`) khỏi thân xe, cùng chiều với xe chạy `track_id=7` ở frame 12 (`dời sang trái 21.5 px`).
- **Một lần đổi ý khi thấy số liệu mới:** Lúc đầu tôi định đặt `moving_px: 4.0 px` và `calib_min_frames: 1` để bắt lỗi đồng bộ thật nhạy. Tuy nhiên khi chạy thử trên `sequence_02` (sequence sạch), `cam03` và `cam05` tại frame 1 xuất hiện chênh lệch `moving - static` lần lượt `4.48 px` và `4.32 px` chỉ trong đúng 1 frame do nhiễu rìa ảnh. Khi xem chuỗi thời gian thấy lỗi đồng bộ thật trên `sequence_03` `cam05` kéo dài 10 frame liên tiếp (`6.28–13.79 px`), tôi đổi sang `moving_px: 5.5` và `calib_min_frames: 3`, khử sạch cờ giả trên `sequence_02`.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ:** Kết hợp độ lệch của **nhóm xe đỗ** với **hệ số hồi quy tuyến tính $\text{px} = a + b \cdot v$**: lỗi calibration làm xe đỗ lệch ngang bằng xe chạy ($a \gg 0, b \approx 0$, như `seq01 cam03` có $a = 20.70\text{ px}, b = -0.10$), còn lỗi đồng bộ giữ xe đỗ khớp ảnh và chỉ kéo lệch xe chạy tỷ lệ với vận tốc ($a \approx 0, b > 0$, như `seq03 cam05` có $a = 0.54\text{ px}, b = +2.17$).

## 3. Bằng chứng

- Các tệp và dòng phụ trách trong `ket-qua/`:
  - Toàn bộ [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml) và 4 bảng `ket-qua/track_health_01..04.csv`.
  - Năm hàm luật tự viết Nhánh C (`lidar_span_mismatch`, `floating_box`, `point_drop`, `accel_spike`, `aspect_ratio_odd`) trong [scripts/fusion_checks_l2.py](../../scripts/fusion_checks_l2.py).
  - Các dòng `1..3` của [ket-qua/flags_01.csv](../../ket-qua/flags_01.csv), [ket-qua/flags_02.csv](../../ket-qua/flags_02.csv) và 7 lượt kiểm tra đầu tiên (`reviewer = P1`, dòng `2..8`) trong [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv).
  - Phần thống kê CUSUM (`seq01 cam03` onset tại frame 8) trong Mục 4.1 của [ket-qua/check_report.md](../../ket-qua/check_report.md).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng nằm ở **lệch đồng bộ thời gian (time-sync offset $\Delta t$)** giữa thời điểm chụp ảnh của camera và mốc thời gian của LiDAR / cuboid 3D (ví dụ xe chạy `10 m/s` trễ `0.15 s` sẽ trôi `1.5 m` làm hộp chiếu trượt ~10 px khỏi thân xe, trong khi xe đỗ có $v = 0$ nên giữ nguyên vị trí và vẫn khớp). Mã nguyên nhân gốc là **`SNS`** (hoặc **`PRC`** nếu do pipeline gán/ghép sai timestamp).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để ngăn chặn **hiện tượng quá khớp (overfitting / data leakage)** vào bộ dữ liệu đã biết. Nếu nhìn kết quả `sequence_05` rồi mới quay lại sửa ngưỡng, bộ luật chỉ đang "học thuộc" vài ca lỗi cụ thể chứ không chứng minh được khả năng tổng quát hóa (precision và recall thực tế) khi đưa vào dây chuyền QC tự động cho các lô thu thập mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời:
     - **Hai nguyên nhân có thể:** (1) **Hoán đổi ID (`ID swap`, mã `LBL`)** giữa hai xe khác nhau đứng cách nhau ~8 m trong khoảng $\Delta t = 0.1\text{ s}$; hoặc (2) **Vẽ nhảy tọa độ / hộp ma nhảy vị trí (`box jump` / `ghost`, mã `LBL` hoặc `MDL`)** khi người gán nhãn hoặc model đặt nhầm cuboid của cùng track sang một cụm điểm nhiễu cách đó ~8 m (ngoài ra có thể do lỗi rơi frame làm $\Delta t$ ghi sai trong log).
     - **Một lượt mở ảnh để phân biệt:** Mở đúng **1 frame ngay sau bước nhảy** (frame `frame_to`) trên camera bao quát vùng tọa độ cũ và mới của `track_id` đó: nếu trên ảnh có **hai xe con thật** cùng tồn tại ở hai vị trí cách nhau ~8 m và nhãn `track_id` vừa nhảy từ xe thứ nhất sang xe thứ hai thì chắc chắn là **ID swap**; ngược lại nếu chỉ có 1 xe hoặc tại vị trí mới hộp nằm lơ lửng không có xe/điểm LiDAR thì là **lỗi nhảy hộp / ghost box**.
