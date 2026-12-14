#!/usr/bin/env python3
"""CVAT Audit Copilot (Day 27 Bonus Feature - Nhom NKM).

Ket hop 3 tinh nang:
1. Den tin hieu Camera x Frame (HTML heatmap xanh/vang/do)
2. Tu hieu chinh goc xoay camera (Grid-search yaw bang rotate_camera tren xe do)
3. Uoc luong do tre dong bo thoi gian dt (ms) & Bo dinh tuyen luot mo anh toi thieu

Chay tren sequence 01..04 (1 dong lenh):
  python ket-qua/tinh-nang/cvat_audit_copilot.py --data data --flags-dir ket-qua --out-dir ket-qua/tinh-nang
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from day27_geometry import project_box, rotate_camera, velo_to_cam  # noqa: E402
from fusion_checks_l2 import DEFAULTS, load_context  # noqa: E402


def estimate_yaw_correction(ctx, cam, frames):
    """Scan camera yaw perturbation in [-2.5, +2.5] deg on parked cars to minimize residual."""
    size = ctx["calib"]["image_size"]
    intrinsic = ctx["calib"]["intrinsic"][cam]
    static_ids = {tid for tid, sp in ctx["speeds"].items() if sp <= ctx["th"]["moving_speed_ms"]}
    grid = np.linspace(-2.5, 2.5, 201)
    best_deg, best_med = 0.0, float("inf")
    baseline_med = None
    for delta in grid:
        errs = []
        for f in frames:
            mount = rotate_camera(ctx["calib"]["cam_to_velo_by_frame"][cam][f], float(delta))
            ext = velo_to_cam(mount)
            dets = np.array(ctx["dets"][f].get(cam) or np.zeros((0, 4)))
            if not len(dets):
                continue
            centres = (dets[:, :2] + dets[:, 2:]) / 2
            for obj in ctx["labels"][f]["objects"]:
                if obj["track_id"] not in static_ids:
                    continue
                box = project_box(obj, intrinsic, ext, size)
                if box is None:
                    continue
                c = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if 0 <= c[0] <= size[0] and 0 <= c[1] <= size[1]:
                    d = float(np.linalg.norm(centres - c, axis=1).min())
                    if d <= ctx["th"]["match_gate_px"]:
                        errs.append(d)
        med = float(np.median(errs)) if errs else float("inf")
        if abs(delta) < 1e-9:
            baseline_med = med
        if med < best_med:
            best_med, best_deg = med, float(delta)
    return round(best_deg, 2), round(baseline_med or 0.0, 2), round(best_med, 2)


def estimate_sync_lag_ms(ctx, cam, frames):
    """Estimate time-sync lag (ms) by comparing moving car pixel offset against 2D pixel velocity."""
    size = ctx["calib"]["image_size"]
    intrinsic = ctx["calib"]["intrinsic"][cam]
    moving_ids = {tid for tid, sp in ctx["speeds"].items() if sp > ctx["th"]["moving_speed_ms"]}
    dts_ms = []
    for f in frames:
        if f + 1 >= len(ctx["labels"]):
            continue
        dt_frame = ctx["labels"][f + 1]["timestamp"] - ctx["labels"][f]["timestamp"]
        if dt_frame <= 0:
            continue
        ext0 = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][f])
        ext1 = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][f + 1])
        dets = np.array(ctx["dets"][f].get(cam) or np.zeros((0, 4)))
        if not len(dets):
            continue
        centres = (dets[:, :2] + dets[:, 2:]) / 2
        objs0 = {o["track_id"]: o for o in ctx["labels"][f]["objects"]}
        objs1 = {o["track_id"]: o for o in ctx["labels"][f + 1]["objects"]}
        for tid in moving_ids:
            if tid not in objs0 or tid not in objs1:
                continue
            b0 = project_box(objs0[tid], intrinsic, ext0, size)
            b1 = project_box(objs1[tid], intrinsic, ext1, size)
            if b0 is None or b1 is None:
                continue
            c0 = np.array([(b0[0] + b0[2]) / 2, (b0[1] + b0[3]) / 2])
            c1 = np.array([(b1[0] + b1[2]) / 2, (b1[1] + b1[3]) / 2])
            pix_vel = float(np.linalg.norm(c1 - c0)) / dt_frame  # px / s
            if pix_vel < 15.0:
                continue
            err_px = float(np.linalg.norm(centres - c0, axis=1).min())
            if err_px <= ctx["th"]["match_gate_px"]:
                dts_ms.append(1000.0 * err_px / pix_vel)
    if not dts_ms:
        return None
    arr = np.array(dts_ms)
    return {
        "median_ms": round(float(np.median(arr)), 1),
        "iqr_ms": [round(float(np.percentile(arr, 25)), 1), round(float(np.percentile(arr, 75)), 1)],
        "samples": len(dts_ms),
    }


def route_views(ctx, flags):
    """Deduplicate overlapping rules into minimal high-information CVAT views."""
    picks = []
    seen_events = set()
    for fl in flags:
        rule = fl["rule"]
        f0, f1 = int(fl["frame_from"]), int(fl["frame_to"])
        cam = fl["cam"] or "cam01"
        tid = int(fl["track_id"]) if fl["track_id"] else None
        if rule == "calib_step":
            key = ("calib", cam, f0)
            if key not in seen_events:
                seen_events.add(key)
                st_tid = min(t for t, sp in ctx["speeds"].items() if sp <= ctx["th"]["moving_speed_ms"])
                mv_tid = max(ctx["speeds"], key=lambda t: ctx["speeds"][t])
                picks.append({"seq": ctx["seq"], "frame": f0, "cam": cam, "track_id": st_tid,
                              "why": f"Xac nhan calib_step ({fl['value']}) tren xe do tai diem bat dau f{f0}"})
                picks.append({"seq": ctx["seq"], "frame": f0, "cam": cam, "track_id": mv_tid,
                              "why": f"Doi chieu xe chay nhanh tai f{f0} de tach khoi lech dong bo"})
        elif rule == "moving_only":
            key = ("sync", cam)
            if key not in seen_events:
                seen_events.add(key)
                mid = (f0 + f1) // 3
                st_tid = min(t for t, sp in ctx["speeds"].items() if sp <= ctx["th"]["moving_speed_ms"])
                mv_tid = max(ctx["speeds"], key=lambda t: ctx["speeds"][t])
                picks.append({"seq": ctx["seq"], "frame": mid, "cam": cam, "track_id": st_tid,
                              "why": f"Moc xe do khop anh tren {cam} f{mid}"})
                picks.append({"seq": ctx["seq"], "frame": mid, "cam": cam, "track_id": mv_tid,
                              "why": f"Xac nhan xe chay truot khoi than xe ({fl['value']}) tren {cam}"})
        elif rule in ("size_drift", "size_plausible", "lidar_span_mismatch", "aspect_ratio_odd"):
            key = ("size", tid, f0)
            if key not in seen_events:
                seen_events.add(key)
                picks.append({"seq": ctx["seq"], "frame": f0, "cam": cam, "track_id": tid,
                              "why": f"Kiem kich thuoc hop track {tid} ({rule}: {fl['value']})"})
        elif rule == "yaw_flip":
            key = ("yaw", tid, f0)
            if key not in seen_events:
                seen_events.add(key)
                picks.append({"seq": ctx["seq"], "frame": f0, "cam": cam, "track_id": tid,
                              "why": f"Xac nhan lat huong 180 deg track {tid} tai f{f0}"})
        elif rule in ("implied_speed", "accel_spike"):
            key = ("id_swap", f1)
            if key not in seen_events:
                seen_events.add(key)
                picks.append({"seq": ctx["seq"], "frame": f1, "cam": cam, "track_id": tid,
                              "why": f"Kiem 1 luot tai f{f1} phan biet ID swap vs nhay toa do ({fl['value']})"})
        elif rule in ("no_support", "floating_box", "point_drop"):
            key = (rule, tid)
            if key not in seen_events:
                seen_events.add(key)
                mid_f = (f0 + f1) // 2
                vis_cam = "cam01"
                objs_mid = [o for o in ctx["labels"][mid_f]["objects"] if o["track_id"] == tid]
                if objs_mid:
                    for c_try in ("cam01", "cam05", "cam03"):
                        ext_try = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][c_try][mid_f])
                        if project_box(objs_mid[0], ctx["calib"]["intrinsic"][c_try], ext_try, ctx["calib"]["image_size"]) is not None:
                            vis_cam = c_try
                            break
                picks.append({"seq": ctx["seq"], "frame": mid_f, "cam": vis_cam, "track_id": tid,
                              "why": f"Xac nhan ghost/floating box track {tid} tren {vis_cam} ({fl['value']})"})
    if not picks:
        st_tid = min(ctx["tracks"])
        picks.append({"seq": ctx["seq"], "frame": 10, "cam": "cam01", "track_id": st_tid,
                      "why": "Spot-check 1 luot xac nhan sequence sach"})
    return picks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--flags-dir", type=Path, default=ROOT / "ket-qua")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "ket-qua/tinh-nang")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    th = dict(DEFAULTS, moving_speed_ms=2.0, moving_px=5.5)
    summary = {"sequences": {}, "recommended_views": [], "total_views": 0}
    html_blocks = []

    for s in ("01", "02", "03", "04"):
        seq_dir = args.data / f"sequence_{s}"
        if not seq_dir.is_dir():
            continue
        ctx = load_context(seq_dir, th)
        flags_path = args.flags_dir / f"flags_{s}.csv"
        flags = list(csv.DictReader(flags_path.open(encoding="utf-8"))) if flags_path.is_file() else []
        picks = route_views(ctx, flags)
        summary["recommended_views"].extend(picks)

        seq_info = {"cameras": {}, "routed_views": len(picks)}
        rows_html = []
        for cam in ("cam01", "cam03", "cam05"):
            cells = []
            calib_bad, sync_bad = [], []
            for f in range(20):
                fr = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f]
                st = [r["px"] for r in fr if not r["moving"]]
                mv = [r["px"] for r in fr if r["moving"]]
                med_all = float(np.median([r["px"] for r in fr])) if fr else 0.0
                gap = float(np.median(mv) - np.median(st)) if (st and mv) else 0.0
                if med_all > 8.73:
                    cls = "red"
                    calib_bad.append(f)
                elif gap > 5.5:
                    cls = "amber"
                    sync_bad.append(f)
                else:
                    cls = "green"
                cells.append(f"<td class='{cls}' title='all={med_all:.1f}px, gap={gap:.1f}px'>{med_all:.0f}</td>")
            diag = "Sach"
            cam_meta = {"status": "clean"}
            if len(calib_bad) >= 3:
                deg_fix, before_px, after_px = estimate_yaw_correction(ctx, cam, calib_bad)
                diag = f"CALIB f{calib_bad[0]}..{calib_bad[-1]}: bu yaw {deg_fix:+.2f} deg -> giam lech {before_px:.1f} px xuong {after_px:.1f} px"
                cam_meta = {"status": "calib_fault", "frames": [calib_bad[0], calib_bad[-1]],
                            "yaw_fix_deg": deg_fix, "before_px": before_px, "after_px": after_px}
            elif len(sync_bad) >= 3:
                lag = estimate_sync_lag_ms(ctx, cam, sync_bad)
                if lag:
                    diag = f"SYNC f{sync_bad[0]}..{sync_bad[-1]}: uoc luong do tre dt ~ {lag['median_ms']} ms (IQR {lag['iqr_ms'][0]}..{lag['iqr_ms'][1]} ms)"
                    cam_meta = {"status": "sync_fault", "frames": [sync_bad[0], sync_bad[-1]], "lag_estimate": lag}
            seq_info["cameras"][cam] = cam_meta
            rows_html.append(f"<tr><th>{cam}</th>{''.join(cells)}<td class='diag'>{diag}</td></tr>")

        summary["sequences"][f"sequence_{s}"] = seq_info
        hdr = "".join(f"<th>{f}</th>" for f in range(20))
        picks_li = "".join(f"<li><b>Frame {p['frame']} · {p['cam']} · track {p['track_id']}</b>: {p['why']}</li>" for p in picks)
        html_blocks.append(
            f"<section><h2>sequence_{s} (Định tuyến tối ưu: {len(picks)} lượt mở ảnh)</h2>"
            f"<table><tr><th>Cam\\Frame</th>{hdr}<th>Chẩn đoán tự động & Tự hiệu chỉnh</th></tr>"
            f"{''.join(rows_html)}</table><ul>{picks_li}</ul></section>"
        )

    summary["total_views"] = len(summary["recommended_views"])
    json_out = args.out_dir / "copilot_summary.json"
    html_out = args.out_dir / "copilot_dashboard.html"
    json_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    html = (
        "<!doctype html><html lang='vi'><head><meta charset='utf-8'>"
        "<title>CVAT Audit Copilot · Nhóm NKM</title>"
        "<style>body{font-family:'Segoe UI',Arial,sans-serif;margin:24px;background:#f8fafc;color:#101828}"
        "h1{color:#1a3355}section{background:#fff;border:1px solid #d0d5dd;border-radius:8px;padding:16px;margin-bottom:18px}"
        "table{border-collapse:collapse;width:100%;font-size:13px}th,td{border:1px solid #e4e7ec;padding:5px;text-align:center}"
        "td.green{background:#dcfce7;color:#166534}td.amber{background:#fef3c7;color:#92400e;font-weight:bold}"
        "td.red{background:#fee2e2;color:#991b1b;font-weight:bold}td.diag{text-align:left;padding-left:10px;font-size:12.5px}</style>"
        f"</head><body><h1>CVAT Audit Copilot · Đèn tín hiệu, Tự bù góc Yaw, Ước lượng độ trễ & Định tuyến ({summary['total_views']}/30 lượt)</h1>"
        "<p>Màu ô: <b>Xanh</b> = Khớp (&le; 8.7 px) · <b>Vàng</b> = Nghi lệch đồng bộ (moving-static &gt; 5.5 px) · <b>Đỏ</b> = Lệch Calibration (&gt; 0.5&deg; ~ 8.7 px). Con số trong ô là độ lệch trung vị (px).</p>"
        f"{''.join(html_blocks)}</body></html>"
    )
    html_out.write_text(html, encoding="utf-8")
    print(f"Da xuat {json_out} va {html_out} (tong {summary['total_views']} luot dinh tuyen toi uu).")


if __name__ == "__main__":
    main()
