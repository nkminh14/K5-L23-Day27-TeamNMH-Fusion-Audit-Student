# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): NKM
- Lớp / Level: L23 (Coach đã duyệt nhóm 3 thành viên)
- Nhánh thực hiện: C (tích hợp đầy đủ Nhánh B và Nhánh C)
- Repo nhóm: `K5-L23-DAY27-NKM-FusionAudit`

## Thành viên

Nhóm gồm 3 thành viên (đã được Lab Coach phê duyệt). Dùng cột `Bí danh` (`P1` … `P3`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Nguyễn Khoa Minh | 2A202603160 | ngyenkhoaminh0104@gmail.com | P1 | Trưởng guideline & Người chạy lệnh (chốt ngưỡng `thresholds.yaml`, chạy `labkit`, `fusion_checks_l2.py`) |
|   2 | Vũ Thị Nhung | 2A202603156 | vuthinhung061005@gmail.com | P2 | Trưởng nhật ký & Điều phối (`audit_log.csv` giữ quỹ 30 lượt, `check_report.md`, giữ giờ, 5 slide `present.pdf`) |
|   3 | Cao Thị Thúy Hiền | 2A202603193 | hiwn1222@gmail.com | P3 | Trưởng QC (`qc6.csv`, `decision.md`, bảng tách calib/sync, kiểm mỗi nhận định có một con số) |

Phân công phụ trách sequence 01–04: `P1` phụ trách `sequence_01` & `sequence_02`, `P2` phụ trách `sequence_03`, `P3` phụ trách `sequence_04`. Trưởng nhật ký (`P2`) là người duy nhất đối soát và ghi `ket-qua/audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: `track_id` 1, 2, 3, 4, 5, 6 (tốc độ trung vị 0.36–0.58 m/s; ví dụ `track_id=1` có 375 điểm LiDAR trong hộp, độ lệch chiếu frame 0 là 0.96 px trên `cam01` và 1.37 px trên `cam05`; `track_id=2` có 378 điểm LiDAR, lệch 0.87 px trên `cam01` và 1.07 px trên `cam03`).
- Xe chạy track: `track_id` 7, 8, 9, 10 (tốc độ trung vị 6.77–13.36 m/s; ví dụ `track_id=7` chạy 13.05 m/s, độ lệch chiếu frame 0 là 0.78 px trên `cam01`, 2.95 px trên `cam03`, 2.27 px trên `cam05`).
- Nhân chứng đang bất đồng (nếu có): Ở **frame 0** của `sequence_01`, cả ba nhân chứng (đám mây điểm LiDAR, ảnh camera `cam01`/`cam03`/`cam05`, và hình chiếu cuboid 3D) **đồng ý với nhau** — độ lệch tâm hình chiếu chỉ từ 0.34–3.43 px (nhiễu mô phỏng ~1–2 px) và mọi cuboid đều ôm khít cụm điểm LiDAR (363–390 điểm/xe). Sự bất đồng trên `cam03` chỉ xuất hiện ở các frame về sau (từ frame 8).

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

- `report/team/2A202603160_NguyenKhoaMinh.md`
- `report/team/2A202603156_VuThiNhung.md`
- `report/team/2A202603193_CaoThiThuyHien.md`
