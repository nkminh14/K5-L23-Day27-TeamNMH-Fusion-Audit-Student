# Bảng đúng/sai của bộ kiểm tra · Day 27

## 1. Bảng kết quả xác nhận cờ và Precision (sequence 01–04 · 6 luật gốc + 5 luật tự viết Nhánh C)

Ngân sách mở ảnh đã dùng ở Chặng T3: **16 / 30 lượt** (còn dư **14 lượt** cho `sequence_05` hold-out; mọi track ≤ 2 lượt, mọi sequence ≤ 6 lượt). Toàn bộ **13 cờ** từ 11 luật bật trong `rules_on` (6 luật chuẩn + 5 luật tự viết theo yêu cầu đầy đủ của Nhánh C trong `docs/lab-day27.html`) đều đã được kiểm chứng trên CVAT.

| Luật | Nguồn luật | Sequence có cờ | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `calib_step` | Gốc | `sequence_01` | 1 | 1 | 1 | 0 | 1/1 | `cam03` frame 8–19 nhảy bậc lên `1.10 deg` (~19.3 px trung vị), cả xe đỗ lẫn xe chạy đều dời sang trái |
| `moving_only` | Gốc | `sequence_03` | 1 | 1 | 1 | 0 | 1/1 | `cam05` frame 0–9 chênh `moving - static = 9.7 px` (xe chạy lệch 12.5 px, xe đỗ 1.9 px); cuối chuỗi xe đi xa nên độ lệch góc giảm theo phối cảnh $1/Z$ |
| `size_plausible` | Gốc | `sequence_04` | 1 | 1 | 1 | 0 | 1/1 | `track_id=5` frame 0–19 có `l = 9.50 m` vượt khung xe con `[3.0, 6.0] m` |
| `size_drift` (gồm `yaw_flip`) | Gốc | `sequence_01`, `sequence_03` | 2 | 2 | 2 | 0 | 2/2 | `seq01` `track_id=3` phình chiều dài +25% (`4.35 -> 5.44 m`) ở f10–19; `seq03` `track_id=2` lật góc hướng `180.0 deg` ở f06–09 |
| `implied_speed` | Gốc | `sequence_03` | 2 | 2 | 2 | 0 | 2/2 | `track_id=4` và `track_id=6` cùng nhảy `84 m/s` tại f11→12 (hoán đổi ID giữa 2 xe đỗ cách nhau `8.45 m`) |
| `no_support` | Gốc | `sequence_04` | 1 | 1 | 1 | 0 | 1/1 | `track_id=90` frame 4–11 chứa `0` điểm LiDAR suốt 8 frame liên tiếp (box ma `MDL`/`LBL` nằm trong FOV của `cam01` và `cam05`) |
| `lidar_span_mismatch` | Tự viết 1 | `sequence_01`, `sequence_04` | 2 | 2 | 2 | 0 | 2/2 | Tỷ lệ phủ dọc cụm điểm LiDAR `span_x / l < 0.85`: bắt `seq01` `track 3` (`0.80` ở f10–19) và `seq04` `track 5` (`0.50` ở f00–19) |
| `floating_box` | Tự viết 2 | Không có | 0 | 0 | 0 | 0 | 0/0 | Kiểm đáy hộp rời mặt đường `|(z - h/2) - (-1.8)| > 0.30 m`: 0 cờ giả trên `seq01..04` (lệch tối đa `0.07 m`), giữ canh `seq05` |
| `point_drop` | Tự viết 3 | Không có | 0 | 0 | 0 | 0 | 0/0 | Kiểm sụt giảm đột ngột số điểm LiDAR `< 30%` trung vị đầu chuỗi: 0 cờ giả trên `seq01..04` (min thực tế `60%`), giữ canh `seq05` |
| `accel_spike` | Tự viết 4 | `sequence_03` | 2 | 2 | 2 | 0 | 2/2 | Gia tốc động học 3 frame `> 150 m/s^2`: bắt đúng cặp ID swap `track 4` (`850 m/s^2`) và `track 6` (`844 m/s^2`), 0 cờ giả (nền sạch $\le 25.8\text{ m/s}^2$) |
| `aspect_ratio_odd` | Tự viết 5 | `sequence_04` | 1 | 1 | 1 | 0 | 1/1 | Tỷ lệ hình học dài/rộng xe con `l/w > 3.4`: bắt `seq04` `track 5` (`l/w = 5.37`), 0 cờ giả (40 track còn lại `l/w` trong `[2.22, 2.95]`) |
| **Tổng cộng** | **11 luật** | `seq01, seq03, seq04` | **13** | **13** | **13** | **0** | **13/13** | **0 cờ giả trên `sequence_02` sạch**; bắt trọn **7/7 sự kiện lỗi độc lập** |

---

## 2. Sequence sạch và điều chỉnh ngưỡng từ dữ liệu

- **Sequence sạch:** `sequence_02` đạt **`0` cờ trên cả 11 luật** (6 luật gốc + 5 luật tự viết).
- **Hậu kiểm đảm bảo ngưỡng không quá lỏng:** Nhóm dùng 2 lượt mở ảnh trên `sequence_02` (`audit_log.csv` dòng 7–8: `frame 1, track 8, cam03` và `frame 10, track 2, cam01`). Cả 10 track của `sequence_02` đều có `size_cv = 0.0`, `max_yaw_jump_deg = 0.0`, tốc độ tức thời tối đa `13.63 m/s`, gia tốc 3 frame tối đa `25.8 m/s^2`, tối thiểu `336` điểm LiDAR/box và độ lệch chiếu trung vị chỉ `1.91–2.29 px` (`<< 8.7 px`).
- **Nhật ký tinh chỉnh ngưỡng nhờ `sequence_02`:**
  1. Khi thử ngưỡng nháp chặt `moving_px = 4.0 px` với `calib_min_frames = 1`, `sequence_02` sinh **2 cờ sai (`false positive`)** ở `frame 1` trên `cam03` (`moving - static = 4.48 px`) và `cam05` (`4.32 px`) do nhiễu mô phỏng rìa ảnh thoáng qua 1 frame. Nâng lên **`moving_px = 5.5 px`** và **`calib_min_frames = 3`** khử sạch cờ giả trên `sequence_02` mà vẫn bắt trọn 10 frame liên tiếp (`6.28–13.79 px`) của `sequence_03` `cam05`.
  2. Khi thử luật chồng lấn mặt bằng BEV thô trên `sequence_02`, nhóm phát hiện bộ sinh dữ liệu đặt các xe chạy độc lập trên cùng làn `y = -1.8 m` (`track 7` và `track 9` cách tâm chỉ `1.28 m` ở frame 0 dù hoàn toàn hợp lệ), nên nhóm loại bỏ luật chồng lấn BEV khỏi `rules_on` và thay bằng bộ luật động học – hình học (`accel_spike`, `aspect_ratio_odd`, `point_drop`) để đảm bảo **0 cờ sai trên sequence sạch**.
  3. Với `size_cv`: hai xe đỗ hoán đổi ID trên `sequence_03` (`track 4` `l=4.42 m` và `track 6` `l=4.48 m`) có `size_cv = 0.0208–0.0210`. Đặt **`size_cv = 0.045`** ngăn báo nhầm `size_drift` cho ca `ID swap`, tách biệt hẳn với ca trôi kích thước thật `seq01` `track 3` (`0.1111`).

---

## 3. Phân biệt đồng bộ thời gian và calibration (Nhánh B · Bảng xe đỗ / xe chạy theo camera)

- **Ca Calibration (`sequence_01`, `cam03`, frame 8–19):** Xe đỗ `track_id=2` tại frame 8 lệch sang trái **15.8 px** (trung vị toàn nhóm xe đỗ đoạn f08–19 là **18.71 px**); xe chạy `track_id=7` (`13.05 m/s`) tại frame 12 cũng lệch sang trái **21.5 px** (trung vị toàn nhóm xe chạy đoạn f08–19 là **20.53 px**). Bước nhảy xuất hiện đồng thời từ frame 8 trên mọi vật thể bất kể vận tốc $\Rightarrow$ **Lỗi Calibration (`SNS`)**.
- **Ca Đồng bộ thời gian (`sequence_03`, `cam05`, frame 0–9):** Tại frame 3 trên `cam05`, xe đỗ `track_id=1` khớp thân xe (**3.1 px**, trung vị nhóm xe đỗ đoạn f00–09 là **1.93 px**), nhưng xe chạy `track_id=8` (`10.60 m/s`) trượt **16.3 px** và `track_id=7` (`11.52 m/s`) trượt **14.7 px** theo phương chuyển động (trung vị nhóm xe chạy đoạn f00–09 là **12.48 px**) $\Rightarrow$ **Lỗi Đồng bộ thời gian (`SNS` / `PRC`)**.

| Sequence | Camera | Trung vị toàn cục (px) | Xe đỗ `static_med` (px) | Xe chạy `moving_med` (px) | Đỉnh `max(moving - static)` theo frame (px) | Kết luận cảm biến |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `sequence_01` | `cam01` | 2.29 | 2.41 | 2.01 | 2.22 | Sạch |
| `sequence_01` | `cam03` | **15.56** *(f08–19: **19.25**)* | **15.84** *(f08–19: **18.71**)* | **13.28** *(f08–19: **20.53**)* | 3.85 | **Lệch Calibration từ frame 8 (`SNS`)** |
| `sequence_01` | `cam05` | 2.38 | 2.44 | 2.15 | 2.44 | Sạch |
| `sequence_02` | `cam01` | 1.91 | 1.70 | 2.31 | 2.32 | Sạch |
| `sequence_02` | `cam03` | 2.24 | 1.60 | 3.06 | 4.48 *(1 frame f01)* | Sạch |
| `sequence_02` | `cam05` | 2.29 | 2.07 | 2.50 | 4.32 *(1 frame f01)* | Sạch |
| `sequence_03` | `cam01` | 1.89 | 2.19 | 1.71 | 1.48 | Sạch |
| `sequence_03` | `cam03` | 2.10 | 2.05 | 2.23 | 2.17 | Sạch |
| `sequence_03` | `cam05` | **3.57** *(f00–09: **4.15**)* | **2.08** *(f00–09: **1.93**)* | **9.59** *(f00–09: **12.48**)* | **13.79** *(f00–09 luôn > 6.2 px)* | **Lệch Đồng bộ thời gian (`SNS`/`PRC`)** |
| `sequence_04` | `cam01` | 2.45 | 2.58 | 2.09 | 4.03 | Sạch *(static nhích nhẹ do `track 5` dài 9.5 m)* |
| `sequence_04` | `cam03` | 2.24 | 1.79 | 2.92 | 3.23 | Sạch |
| `sequence_04` | `cam05` | 2.77 | 3.08 | 2.31 | 2.87 | Sạch *(static nhích nhẹ do `track 5` dài 9.5 m)* |

---

## 4. Phân tích định lượng Nhánh C (CUSUM từng camera, Hồi quy tuyến tính theo từng camera & Recall)

### 4.1. CUSUM tìm điểm đổi (change-point) trên cả 12 kênh camera
Đặt từ đoạn nền sạch: trung vị chuẩn $\mu_0 = 2.2\text{ px}$, độ trễ tham chiếu $k = 2.5\text{ px}$, ngưỡng quyết định $h = 10.0\text{ px}$ với công thức $S_t = \max(0, S_{t-1} + (m_t - \mu_0 - k))$:
- **`sequence_01` · `cam03`:** $S_0 = \dots = S_7 = 0.0$ ($m_t \in [1.2, 3.0]\text{ px}$); tại **frame 8**, $m_8 = 20.3\text{ px}$ làm **$S_8 = 15.6 > h$** (frame đầu tiên vượt $h$ là **frame 8**, điểm khởi phát $\hat{t}_{\text{onset}} = 8$), tích lũy lên $S_{19} = 174.0\text{ px}$.
- **11 kênh camera còn lại:** `seq01 (cam01, cam05)`, `seq02 (cam01, cam03, cam05)`, `seq03 (cam01, cam03)`, `seq04 (cam01, cam03, cam05)` đều có $\max_t S_t = 0.0\text{ px}$; riêng `seq03 cam05` có $\max_t S_t = 1.9\text{ px} < 10.0\text{ px}$ (không báo nhầm lỗi đồng bộ thành lỗi calibration!).

### 4.2. Bảng hệ số hồi quy tuyến tính theo từng camera: $\text{độ lệch (px)} = a \cdot v + b$
*(Ký hiệu đúng theo `docs/lab-day27.html` Mục 5.T3.C: **$a$ là hệ số dốc theo tốc độ** tính bằng $\text{px / (m/s)}$, **$b$ là hệ số chặn tĩnh** tại $v = 0$ tính bằng $\text{px}$).*

| Sequence | Camera | Đoạn frame | Hệ số dốc $a$ (`px / (m/s)`) | Hệ số chặn $b$ (`px`) | Tương quan $r$ | CUSUM $\max S_t$ / Frame vượt $h$ | Giải thích chữ ký $(a, b)$ |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| `sequence_01` | `cam01` | `0–19` | $-0.00$ | $2.82$ | $-0.01$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_01` | `cam03` | `0–7` *(trước lỗi)* | $+0.09$ | $1.86$ | $+0.35$ | `0.0` (—) | Đoạn đầu sạch |
| `sequence_01` | `cam03` | **`8–19` *(trong lỗi)*** | **$-0.10$** | **$20.70$** | $-0.11$ | **`174.0` (Frame 8)** | **$a \approx 0$, $b = 20.70\text{ px}$ nhảy bậc $\Rightarrow$ Calibration (`SNS`)** |
| `sequence_01` | `cam05` | `0–19` | $+0.00$ | $2.71$ | $+0.01$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_02` | `cam01` | `0–19` | $+0.06$ | $2.10$ | $+0.18$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_02` | `cam03` | `0–19` | $+0.11$ | $2.06$ | $+0.25$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_02` | `cam05` | `0–19` | $+0.03$ | $2.50$ | $+0.10$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_03` | `cam01` | `0–19` | $-0.04$ | $2.81$ | $-0.09$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_03` | `cam03` | `0–19` | $+0.04$ | $2.16$ | $+0.14$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_03` | `cam05` | **`0–9` *(xe ở gần)*** | **$+2.17$** | **$0.54$** | **$+0.59$** | `1.9` (—) | **$a = +2.17 > 0$, $b \approx 0.5\text{ px} \Rightarrow$ Đồng bộ (`SNS`/`PRC`)** |
| `sequence_03` | `cam05` | `0–19` *(toàn chuỗi)* | **$+1.98$** | **$1.28$** | **$+0.49$** | `1.9` (—) | $a = +1.98 > 0$; từ vận tốc ảnh 2D suy ra độ trễ $\Delta t \approx 191\text{ ms}$ (~0.2 s) |
| `sequence_04` | `cam01` | `0–19` | $-0.08$ | $4.10$ | $-0.13$ | `0.0` (—) | $a \approx 0$ ($b$ nhích nhẹ do riêng `track 5` dài 9.5 m) $\Rightarrow$ Cảm biến sạch |
| `sequence_04` | `cam03` | `0–19` | $+0.09$ | $2.34$ | $+0.19$ | `0.0` (—) | $a \approx 0, b$ nhỏ $\Rightarrow$ Sạch |
| `sequence_04` | `cam05` | `0–19` | $-0.12$ | $4.03$ | $-0.27$ | `0.0` (—) | $a \approx 0$ ($b$ nhích nhẹ do riêng `track 5` dài 9.5 m) $\Rightarrow$ Cảm biến sạch |

### 4.3. Ước lượng Recall có tử số và mẫu số (Nhánh C)
- **Mẫu số:** Tổng cộng **7 sự kiện lỗi độc lập** đã được nhóm xác nhận qua phân tích toàn bộ 41 track, 12 chuỗi camera và 16 lượt hậu kiểm CVAT (gồm cả kiểm ngẫu nhiên trên `sequence_02` sạch): (1) `seq01 cam03` calib f08–19; (2) `seq01 track 3` size drift f10–19; (3) `seq03 cam05` sync lag; (4) `seq03 track 2` yaw flip f06–09; (5) `seq03 track 4<->6` ID swap f11–12; (6) `seq04 track 5` oversized box `l=9.50 m` f00–19; (7) `seq04 track 90` ghost box 0 điểm LiDAR f04–11.
- **Recall = `7 / 7` sự kiện lỗi** *(đây là ước lượng trên mẫu lỗi nhóm đã xác nhận vì không có nhãn chuẩn golden annotation)*, đi kèm **Precision = `13 / 13` cờ đúng** (`0` cờ sai).
