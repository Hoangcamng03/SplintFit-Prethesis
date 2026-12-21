"""Multi-Hand Benchmark for SplintFit Studio Desktop v4.6.

Tests zero-click auto-import and splint generation across diverse arm/hand 3D meshes
(Artec Eva, Full Hand-Forearm, Forearm-only, Revopoint MIRACO, Synthetic envelopes)
and writes docs/MULTI_HAND_BENCHMARK.md.
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"

APP_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_ROOT))

from PyQt6.QtWidgets import QApplication  # noqa: E402
from desktop.main_window import SplintFitStudioWindow  # noqa: E402

CORPUS = [
    ("1. Artec Eva (Tay phải đầy đủ)", Path(r"D:\SplintFit3D\Demo\Artec3D_Eva_Arm_arm.stl"), 1.0),
    ("2. Mesh_Tay_Khoi (Khuỷu gập 90°)", Path(r"D:\SplintFit3D\Demo\Mesh_Tay_Khoi.stl"), 1.0),
    ("3. Hand & Forearm Full (Tay trái đầy đủ)", Path(r"C:\Users\USER\Downloads\mẫu thử code\Hand and Forearm - Full.stl"), 1.0),
    ("4. tay2 (Bàn tay khép cong)", Path(r"D:\SplintFit3D\Demo\tay2.stl"), 1.0),
    ("5. tay3 (Cẳng tay–cổ tay)", Path(r"D:\SplintFit3D\Demo\tay3.stl"), 1.0),
    ("6. tay4 (Cẳng tay–cổ tay)", Path(r"D:\SplintFit3D\Demo\tay4.stl"), 1.0),
    ("7. tay5 (Scan thiếu nửa bề mặt -> Chặn)", Path(r"D:\SplintFit3D\Demo\tay5.stl"), 1.0),
    ("8. Synthetic Hand Envelope (Mẫu giải phẫu)", APP_ROOT / "sample_data" / "synthetic_hand_envelope_mm.stl", 1.0),
    ("9. Synthetic Forearm (Ống cẳng tay chuẩn)", APP_ROOT / "sample_data" / "synthetic_forearm_mm.obj", 1.0),
]

OUT_MD = APP_ROOT / "docs" / "MULTI_HAND_BENCHMARK.md"


def main():
    app = QApplication.instance() or QApplication([])
    rows = []
    for label, path, scale in CORPUS:
        if not path.is_file():
            rows.append({
                "label": label, "tris": 0, "side": "-", "mode": "-", "qa": "MISSING_FILE",
                "len_mm": "-", "stl_min": "-", "pia_min": "-", "ar": "-", "seam": "-",
                "time_s": 0.0, "note": str(path),
            })
            continue
        win = SplintFitStudioWindow(offscreen=True)
        t0 = time.perf_counter()
        try:
            win.load_scan_file(str(path), scale)
            dt = time.perf_counter() - t0
            res = win.build_result
            if res is None:
                rows.append({
                    "label": label,
                    "tris": win.active_mesh.n_cells if win.active_mesh else 0,
                    "side": win.hand_side_combo.currentText(),
                    "mode": "-",
                    "qa": "BLOCKED/REJECTED",
                    "len_mm": "-",
                    "stl_min": "-",
                    "pia_min": "-",
                    "ar": "-",
                    "seam": "-",
                    "time_s": round(dt, 2),
                    "note": win.status_banner.text()[:85],
                })
            else:
                rep = res["report"]
                qa = rep.get("qa_gate") or {}
                pia = rep.get("pia_compensation") or {}
                sg = rep.get("seam_gap_measured") or {}
                rows.append({
                    "label": label,
                    "tris": win.active_mesh.n_cells,
                    "side": win.hand_side_combo.currentText(),
                    "mode": "Bàn tay (Lỗ ngón cái)" if win.chk_thumb_mode.isChecked() else "Cẳng tay–cổ tay",
                    "qa": qa.get("qa_status", "OK"),
                    "len_mm": round(rep.get("length_mm", 0.0), 1),
                    "stl_min": round(rep.get("sampled_unsigned_surface_distance_min_mm", 0.0), 2),
                    "pia_min": pia.get("compensated_limit_min_mm", "-"),
                    "ar": rep.get("quad_aspect_ratio_max", "-"),
                    "seam": f"{sg.get('min_mm', '-')}-{sg.get('max_mm', '-')}" if sg else "-",
                    "time_s": round(dt, 2),
                    "note": f"dày {win.sp_thickness.value():.1f}mm, {rep.get('ventilation_holes', 0)} lỗ",
                })
        except Exception as exc:
            dt = time.perf_counter() - t0
            rows.append({
                "label": label,
                "tris": 0,
                "side": "-",
                "mode": "-",
                "qa": "ERROR",
                "len_mm": "-",
                "stl_min": "-",
                "pia_min": "-",
                "ar": "-",
                "seam": "-",
                "time_s": round(dt, 2),
                "note": str(exc)[:85],
            })
        finally:
            win.close()
        r = rows[-1]
        print(f"{r['label']} -> {r['qa']} ({r['time_s']}s) | side={r['side']} | mode={r['mode']} | len={r['len_mm']} | stl_min={r['stl_min']} | pia_min={r['pia_min']} | AR={r['ar']} | {r['note']}")

    lines = [
        "# Báo cáo Kiểm thử Đa hình dạng Tay (Multi-Hand Benchmark — v6.0)",
        "",
        f"- **Ngày chạy:** {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        "- **Mục đích:** Đánh giá độ ổn định của SplintFit Studio v6.0 (Direct 3D Surface-Offset Organic + đường ghép lượn sóng chống trượt + lưới All-Quad cho Fusion 360) trên tập mẫu thật đa hình thái.",
        "",
        "| Mẫu quét | Số mặt | Bên tay | Chế độ tự chọn | QA Tổng | Dài (mm) | Hở STL min (mm) | Hở PIA min (mm) | Max Quad AR | Khe 2 mảnh (mm) | Thời gian (s) | Ghi chú |",
        "| :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | ---: | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['label']} | {r['tris']:,} | {r['side']} | {r['mode']} | **{r['qa']}** | {r['len_mm']} | {r['stl_min']} | {r['pia_min']} | {r['ar']} | {r['seam']} | {r['time_s']} | {r['note']} |"
        )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n[SAVED] {OUT_MD}")


if __name__ == "__main__":
    main()
