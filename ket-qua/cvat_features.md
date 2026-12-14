# Xưởng tính năng CVAT · Nhóm NKM

Hướng dẫn đầy đủ: [ngay-27/nang-cao-cvat.md](../ngay-27/nang-cao-cvat.md).
Chỉ ghi số tổng hợp. Không dán ảnh, ảnh chụp màn hình hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Tìm frame bắt đầu lệch calibration trên `seq01 cam03` và phân biệt với lệch đồng bộ trên `seq03 cam05` | Phải lướt tay 20 frame × 3 camera = 60 khung nhìn/sequence (~180 giây) và tự nhẩm xem xe đỗ có lệch cùng xe chạy không | Hiện thanh **Đèn tín hiệu Camera × Frame** (Xanh/Vàng/Đỏ) ngay trên timeline kèm gợi ý góc bù yaw (deg) hoặc độ trễ $\Delta t$ (ms) | không |
| 2 | Xác nhận 10 cờ từ 8 luật trên 4 sequence mà không làm lố quỹ 30 lượt mở ảnh | Tốn 16/30 lượt mở ảnh khi duyệt từng cờ riêng lẻ (nhiều luật như `size_drift` + `lidar_span_mismatch` trỏ trùng 1 track, hoặc mở riêng frame xe đỗ và xe chạy) | Tự động gộp các cờ trùng sự kiện và **định tuyến bộ `(frame, cam)` tối thiểu** kiểm được cả xe đỗ lẫn xe chạy trên cùng 1 khung ảnh | không |
| 3 | Kiểm tra cuboid kéo dài dư khoảng trống (`seq04 track 5` `l=9.50 m`) hoặc hộp ma 0 điểm (`seq04 track 90`) trong workspace 3D | Mất ~25 giây/track xoay 3 góc chiếu 3D (Top/Side/Front) trên từng frame để đếm mắt xem điểm LiDAR có phủ hết chiều dài hộp không | Thanh cảnh báo vật lý tức thời (*LiDAR Span Coverage %* & *Point Count Sparkline*) ngay trên thanh thuộc tính Object của CVAT 3D | không (bản Enterprise có QA chung nhưng chưa có checker vật lý LiDAR) |

## Thẻ 1 · CVAT Audit Copilot (Đèn tín hiệu + Tự bù góc Yaw + Ước lượng trễ ms + Định tuyến lượt mở ảnh)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Ghép chỗ đau số 1 & số 2 trong nhật ký cùng 2 lỗi cảm biến thật hôm nay |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `cam03` · frame `8–19` lệch `19.25 px` (`1.10 deg`, xe đỗ `18.71 px`) **và** `sequence_03` · `cam05` · frame `0–9` lệch `moving - static = 9.7 px` (xe chạy `12.48 px`, xe đỗ `1.93 px`); tốn 16 lượt mở ảnh thủ công |
| Họ lỗi | calibration + đồng bộ + tối ưu ngân sách thao tác CVAT |
| Người gán nhãn đang khổ ở đâu | Khi thấy hộp chiếu lệch khỏi xe trên ảnh 2D trong CVAT 3D, annotator dễ sửa nhầm cuboid 3D (làm hỏng nhãn LiDAR đang đúng) vì CVAT không báo lỗi đó đến từ xoay giá camera hay trễ đồng bộ bao nhiêu ms. |
| Hành vi mong muốn trong CVAT | Khi mở job 3D có ngữ cảnh đa camera, CVAT hiển thị lưới đèn tín hiệu `Camera × Frame` (Xanh/Vàng/Đỏ), tự động quét góc bù yaw trên xe đỗ nếu nghi calibration, ước lượng độ trễ $\Delta t$ (ms) trên xe chạy nếu nghi đồng bộ, và gợi ý danh sách lượt mở ảnh ngắn nhất để QC xác nhận. |
| CVAT hiện có | Từ CVAT `>= v2.84.0` đã chiếu được khung dây cuboid 3D lên các khung ảnh camera ngữ cảnh theo `calib.json`. |
| Còn thiếu | Chưa có chẩn đoán sai số chiếu tự động, chưa tách xe đỗ/xe chạy để khóa sửa nhầm cuboid khi lỗi thuộc về calibration/sync ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396)), và chưa có tab Issues trên workspace 3D. |
| Tier | ⭐⭐⭐ + ⭐⭐ *(Ghép 3 ý tưởng: Đèn tín hiệu camera + Tự hiệu chỉnh góc & Ước lượng độ trễ + Bộ định tuyến lượt mở ảnh)* |

## Thẻ 2 · Thước khóa phủ dọc LiDAR (LiDAR Longitudinal Span Guard)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi nhãn thật + chỗ đau số 3 trong nhật ký |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `track_id=3` · frame `10–19` (`l` phình từ `4.35 m` lên `5.44 m`, `size_cv = 0.1111`, `span/l = 0.80`) và `sequence_04` · `track_id=5` · frame `0–19` (`l = 9.50 m` trong khi cụm LiDAR chỉ dài `4.77 m`, `span/l = 0.50`, làm tâm chiếu 2D lệch `8.5 px`) |
| Họ lỗi | size drift / vật lý kích thước cuboid |
| Người gán nhãn đang khổ ở đâu | Khi kéo cạnh hộp trong góc nhìn phối cảnh 3D hoặc dùng nội suy track (interpolation), annotator rất khó nhận ra đầu/đuôi hộp đã thừa ra 1–4.7 m khoảng không rỗng vì hộp vẫn chứa > 350 điểm LiDAR ở nửa còn lại. |
| Hành vi mong muốn trong CVAT | Khi người gán nhãn thay đổi kích thước cuboid `Car`, CVAT tính tức thời tỷ lệ `span_x / l` của cụm điểm LiDAR cao hơn mặt đường 0.2 m và cảnh báo viền vàng khi `span_x / l < 0.85` hoặc `size_cv > 0.045`, kèm nút *"Snap length to LiDAR cluster / Lock median LWH"*. |
| CVAT hiện có | Cho phép nội suy kích thước cuboid giữa các keyframe và xem 3 hình chiếu trực giao (Top/Side/Front). |
| Còn thiếu | Chưa có nút khóa cứng kích thước vật thể rắn (`Lock rigid dimensions across track`) và chưa đo tỷ lệ lấp đầy dọc của điểm LiDAR bên trong hộp ([cvat#6417](https://github.com/cvat-ai/cvat/issues/6417)). |
| Tier | ⭐⭐ |

## Thẻ 3 · Máy dò Bóng ma & Khóa Hoán đổi ID theo Vật lý (Ghost & Kinematic ID Guard)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi nhãn/model thật trên `sequence_03` và `sequence_04` |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_04` · `track_id=90` · frame `4–11` (`0` điểm LiDAR suốt 8 frame) **và** `sequence_03` · `track_id=4 <-> track_id=6` · frame `11 -> 12` (vận tốc tức thời nhảy lên `84.5 m/s` do tráo ID hai xe đỗ cách nhau `8.45 m`) + `track_id=2` lật yaw `180.0 deg` ở frame `6–9` |
| Họ lỗi | ghost + ID swap + yaw lật (kiểm tra vật lý) |
| Người gán nhãn đang khổ ở đâu | Khi gộp kết quả pre-labeling 3D hoặc gán tiếp giữa hai phiên, các hộp ma `0` điểm ở xa và lỗi tráo nhãn ID giữa hai xe đỗ cạnh nhau rất dễ lọt qua mắt thường nếu không bấm chạy liên tục qua đúng frame chuyển tiếp. |
| Hành vi mong muốn trong CVAT | Trước khi bấm *Save / Finish Job*, CVAT chạy bộ kiểm vật lý 1 giây: tô đỏ mọi track có `< 10` điểm LiDAR trong $\ge 3$ frame, cảnh báo bước nhảy vận tốc `> 35 m/s` kèm nút *"Swap Track IDs from frame k"*, và nút *"Flip Heading 180°"* khi phát hiện yaw đảo ngược trên xe đứng yên. |
| CVAT hiện có | Có tính năng *Merge / Split tracks* thủ công trên giao diện 3D và bộ lọc đối tượng theo thuộc tính. |
| Còn thiếu | Bản Community chưa có *Automatic QA*; ngay cả bản trả phí cũng chưa có bộ luật động học 3D (vận tốc, gia tốc, điểm đỡ LiDAR, chống lật yaw 180°). |
| Tier | ⭐⭐ |

---

## Tính năng đã làm thật: Thẻ số 1 (`CVAT Audit Copilot`)

**Chạy lại (1 dòng lệnh từ gốc repo, ≤ 5 dòng theo quy định):**

```bash
python ket-qua/tinh-nang/cvat_audit_copilot.py --data data --flags-dir ket-qua --out-dir ket-qua/tinh-nang
```

**Đầu ra:**
- `ket-qua/tinh-nang/copilot_dashboard.html`: Mở trực tiếp bằng trình duyệt web — hiển thị bảng **Đèn tín hiệu `Camera × Frame`** (Xanh / Vàng / Đỏ) cho cả 4 sequence, kết quả **tự động quét bù góc yaw** cho camera lỗi calibration, **ước lượng độ trễ $\Delta t$ (ms)** kèm khoảng tứ phân vị (IQR) cho camera lỗi đồng bộ, và **danh sách định tuyến lượt mở ảnh tối ưu**.
- `ket-qua/tinh-nang/copilot_summary.json`: Tệp số liệu JSON tổng hợp toàn bộ tham số chẩn đoán để tích hợp tự động vào pipeline QC.

**Số đo trước / sau (có mẫu số, so với cách làm cũ của nhóm):**

| Sequence | Trước (cách cũ / chưa có Copilot) | Sau (có `CVAT Audit Copilot`) | Ghi chú & Giá trị định lượng mới đo được |
| --- | --- | --- | --- |
| `01` | Dùng **5/10 lượt** mở ảnh; sai số chiếu `cam03` f08–19 là **18.71 px** (xe đỗ), chỉ biết lệch `> 0.5 deg` | Chỉ cần **3/10 lượt** (trên **2 khung ảnh** vì gộp xe đỗ + xe chạy cùng frame 8); tự tìm góc bù **`yaw = -0.90 deg`** kéo sai số xe đỗ từ **`18.71 px` xuống `2.24 px`** | Khôi phục `cam03` f08–19 về dưới ngưỡng lô `8.7 px` (`2.24 / 18.71 px`, giảm **88% sai số chiếu**) |
| `02` | Dùng **2/10 lượt** (hoặc phải lướt `60` khung ảnh nếu duyệt tay) | Chỉ cần **1/10 lượt** spot-check; lưới `3 × 20 = 60/60` ô xanh hoàn toàn | Xác nhận sequence sạch tức thì trong `< 2 giây` |
| `03` | Dùng **6/10 lượt** mở ảnh; chỉ biết `cam05` chênh `moving - static = 9.7 px`, không rõ trễ bao nhiêu ms | Chỉ cần **4/10 lượt** (trên **3 khung ảnh**); định lượng trực tiếp độ trễ `cam05` **$\Delta \hat{t} = 191.2\text{ ms}$** (IQR `172.1–212.4 ms`, $n=37$ mẫu, xấp xỉ **2 frame ở 10 Hz**) | Cung cấp đúng con số `~191 ms` để đội kỹ thuật cảm biến bù offset timestamp |
| `04` | Dùng **3/10 lượt** mở ảnh để kiểm 3 cờ của `track 5` và `track 90` | Chỉ cần **2/10 lượt** (gộp `size_plausible` + `lidar_span_mismatch` trên `track 5` thành 1 lượt) | Bắt trọn 2/2 lỗi (`track 5` và `track 90`), lưới 3 camera xanh `60/60` ô |
| **Tổng 4 seq** | **16 / 30 lượt** mở ảnh thủ công (hoặc `240` khung ảnh nếu duyệt tuần tự) | **10 / 30 lượt** theo `track_id` (chỉ **8 / 240 khung ảnh mở thực tế**), vẫn bắt đủ **7 / 7 sự kiện lỗi** | **Tiết kiệm `6 / 16` lượt mở ảnh (37.5%)**, giữ lại **20 / 30 lượt** cho các sequence tiếp theo |

**Giới hạn đã biết:**
- Thuật toán tự hiệu chỉnh góc hiện mới quét 1 bậc tự do `yaw` quanh trục đứng của camera (`rotate_camera`); nếu giá đỡ camera bị lệch đồng thời cả `pitch` và `roll` thì cần mở rộng tìm kiếm sang không gian 3 trục `SO(3)`.
- Ước lượng độ trễ $\Delta t$ (ms) yêu cầu trong khung nhìn có ít nhất 1 xe chạy với tốc độ ảnh 2D $\ge 15\text{ px/s}$; nếu cảnh chỉ toàn xe đỗ thì lỗi đồng bộ không biểu hiện trên hình chiếu và công cụ sẽ không ước lượng được $\Delta t$.
- Chưa chạy thử trên `sequence_05` (tuân thủ nghiêm ngặt luật hold-out: không chạm `sequence_05` bằng công cụ phụ trợ trước và ngoài quy trình chuẩn).

**Dùng AI?** Có: dùng trợ lý AI hỗ trợ cấu trúc mã Python cho hàm quét lưới góc `rotate_camera` và xuất bảng HTML từ dữ liệu số JSON/CSV (không đưa ảnh camera vào); nhóm kiểm lại gợi ý bằng cách đối chiếu góc bù `-0.90 deg` (`1000 * tan(0.90°) ≈ 15.7 px` cộng nền `~2.2 px` khớp với số đo `18.71 px` trên `seq01 cam03`) và kiểm tra độ trễ `191.2 ms` (`~0.19 s × 12.9 m/s ≈ 2.45 m` trượt dọc đường khớp với độ lệch `~15 px` của `track 10` trên `seq03 cam05`).

**Tốn lượt mở ảnh?** Không tốn thêm lượt mở ảnh nào (`0` lượt phát sinh ngoài 16 lượt đã ghi trong `ket-qua/audit_log.csv`), vì dashboard HTML chỉ tính toán và hiển thị ma trận số liệu độ lệch pixel, không tải hay hiển thị ảnh camera.
