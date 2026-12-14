# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: **NKM** (`K5-L23-DAY27-NKM-FusionAudit`)
- Lớp / Level: **L23** (nhóm 3 thành viên đã được Lab Coach phê duyệt)
- Nhánh thực hiện: **Nhánh C** (bao gồm trọn vẹn 2 luật mở rộng & bảng trung vị xe đỗ/xe chạy của **Nhánh B**, cộng thêm **CUSUM**, **hồi quy tốc độ** và **ước lượng Recall có mẫu số** của **Nhánh C**)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)
  - `P1` — Nguyễn Khoa Minh (`2A202603160`): Trưởng guideline & Người chạy lệnh
  - `P2` — Vũ Thị Nhung (`2A202603156`): Trưởng nhật ký & Điều phối
  - `P3` — Cao Thị Thúy Hiền (`2A202603193`): Trưởng QC

## 2. Tóm tắt ngưỡng và kết quả kiểm định (sequence 01–04)

- **Bảng ngưỡng đã khóa tại tag `lock-d27`:** xem [ket-qua/thresholds.yaml](../../ket-qua/thresholds.yaml)
  - Giữ cố định tiêu chí lô `calib_deg: 0.5` (~8.7 px tại tâm ảnh `fx = 1000 px`).
  - Tinh chỉnh 6 ngưỡng cốt lõi từ phân bố 41 track: `calib_min_frames: 3`, `moving_px: 5.5`, `moving_speed_ms: 2.0`, `size_cv: 0.045`, `yaw_jump_deg: 90`, `v_max_car_ms: 35`, `no_support_frames: 3`.
  - Bổ sung **5 luật tự viết** (đạt chuẩn đầy đủ Nhánh C trong `docs/lab-day27.html`) vào [scripts/fusion_checks_l2.py](../../scripts/fusion_checks_l2.py): `lidar_span_mismatch` (`min_lidar_span_ratio: 0.85`), `floating_box` (`max_ground_offset_m: 0.30`), `point_drop` (`min_point_retain_ratio: 0.30`), `accel_spike` (`max_accel_ms2: 150.0`), và `aspect_ratio_odd` (`max_len_width_ratio: 3.4`).
- **Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ:** xem [ket-qua/check_report.md](../../ket-qua/check_report.md)
  - Tổng số cờ trên `sequence_01..04`: **13 cờ** từ 11 luật, đã hậu kiểm **13/13 cờ**, đạt **Precision = `13/13`** (`0` cờ sai) và **Recall ước lượng = `7/7` sự kiện lỗi độc lập**.
  - Sequence sạch `sequence_02` (`0` cờ trên cả 11 luật) giúp nhóm hiệu chỉnh `moving_px` từ mức nháp `4.0 px` lên `5.5 px` kết hợp `calib_min_frames: 3` để khử nhiễu 1 frame (`gap = 4.48 px` tại `cam03` frame 1).
  - **CUSUM & Hồi quy Nhánh C ($\text{px} = a \cdot v + b$):** CUSUM định vị chính xác điểm bùng phát lỗi calibration của `sequence_01` `cam03` tại **frame 8** ($S_8 = 15.6 \to S_{19} = 174.0$, hồi quy $a = -0.10\text{ px/(m/s)}, b = 20.70\text{ px}$); hồi quy tốc độ tách bạch lỗi đồng bộ của `sequence_03` `cam05` ($a = +2.17\text{ px/(m/s)}, b = 0.54\text{ px}$, $r = +0.59$ ở frame `0–9`, độ trễ ước lượng $\Delta t \approx 191\text{ ms}$).
- **Quỹ lượt mở ảnh đã dùng:** **`16 / 30` lượt** (chi tiết trong [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv)), bảo toàn **14 lượt** dự phòng cho `sequence_05`.

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt trạng thái `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

- Nhóm đã khóa ngưỡng và gắn tag `lock-d27` đúng quy trình sau khi hoàn thành kiểm định `sequence_01..04`.
- Hiện tại đang ở trạng thái chờ nhận gói `day27_holdout_seq05.zip` từ Coach để giải nén vào `data/sequence_05` và chạy `fusion_checks_l2.py` đúng **1 lần duy nhất** với bộ ngưỡng đã khóa. Trong thời gian chờ, `sequence_05` được ghi nhận minh bạch ở trạng thái `sync_signature=chua_kiem`, quyết định **Hold** kèm điều kiện kiểm tra bằng 14 lượt mở ảnh còn lại.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong [ket-qua/qc6.csv](../../ket-qua/qc6.csv) và [ket-qua/decision.md](../../ket-qua/decision.md)):

- **`sequence_01`:** **Release** `cam03` frame `0–7` cùng dữ liệu cảm biến `cam01`, `cam05`; **Rework (`SNS`)** hiệu chuẩn ngoại tham số `cam03` từ **frame `8–19`** (`1.10 deg`); **Rework (`LBL`)** đưa chiều dài `track_id=3` từ **frame `10–19`** về `4.35 m`.
- **`sequence_02`:** **Release** toàn bộ 3 camera (`cam01`, `cam03`, `cam05`) và cả 10 track (`0` lỗi).
- **`sequence_03`:** **Release** phần hiệu chuẩn cảm biến `cam01`, `cam03`; **Rework (`SNS`/`PRC`)** đồng bộ lại timestamp `cam05` (`moving - static = 9.7 px`); **Rework (`LBL`)** đảo lại yaw `180 deg` cho `track_id=2` ở **frame `6–9`** và hoán đổi lại ID `track_id=4 <-> track_id=6` từ **frame `12–19`**.
- **`sequence_04`:** **Release** phần cảm biến cả 3 camera; **Rework (`LBL`)** thu gọn hộp `track_id=5` (`l = 9.50 m -> ~4.77 m`, frame `0–19`) và **Rework (`MDL`)** xóa box ma `track_id=90` (`0` điểm LiDAR, frame `4–11`).
- **`sequence_05`:** **Hold** (`chua_kiem`) — chạy bộ kiểm tra đã khóa tại `lock-d27` ngay khi nhận gói hold-out.

## 5. Tổng hợp đóng góp, kiểm chứng AI và phần nâng cao

- **Chi tiết đóng góp cá nhân và Exit ticket:**
  - [report/team/2A202603160_NguyenKhoaMinh.md](2A202603160_NguyenKhoaMinh.md)
  - [report/team/2A202603156_VuThiNhung.md](2A202603156_VuThiNhung.md)
  - [report/team/2A202603193_CaoThiThuyHien.md](2A202603193_CaoThiThuyHien.md)
- **Ghi chú quy trình kiểm chứng công cụ hỗ trợ (theo `RULES.md`):** Công cụ AI chỉ được sử dụng trên bảng số liệu CSV/JSON và mã nguồn Python (tuyệt đối không đưa ảnh camera vào). Mọi ngưỡng, điểm nhảy CUSUM và cờ gợi ý từ script đều được các thành viên kiểm tra chéo lại trên phân bố `track_health_01..04.csv` và đối chiếu theo danh sách 16 lượt mở ảnh trong `ket-qua/audit_log.csv`.
- **Phần cộng điểm Xưởng tính năng CVAT (+10đ):** Xem [ket-qua/cvat_features.md](../../ket-qua/cvat_features.md) và công cụ chạy thực tế trong `ket-qua/tinh-nang/`.
