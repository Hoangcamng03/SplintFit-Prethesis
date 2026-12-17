"""Synthetic robustness & stress-test benchmark for SplintFit Studio v4.2.

Generates 7 controlled perturbations from a real optical arm scan (Artec Eva)
to quantify pipeline robustness, PIA smoothing recovery, uniform seam gap,
and No-Hole-Filling safety rejection. Outputs docs/STRESS_TEST_REPORT.md.
"""
from __future__ import annotations

import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pyvista as pv

APP_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_ROOT))
sys.path.insert(0, str(APP_ROOT / "engine"))

from geometry import DesignProblem, Parameters, build, clean_surface, read_mesh, suggested_points  # noqa: E402

DEFAULT_SCAN = Path(r"D:\SplintFit3D\Data\Demo\Artec3D_Eva_Arm_arm.stl")
OUT_REPORT = APP_ROOT / "docs" / "STRESS_TEST_REPORT.md"


def _rotate_mesh(mesh: pv.PolyData, deg: float) -> pv.PolyData:
    m = mesh.copy(deep=True)
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    # Tilt around X then Y
    rx = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    m.points = (m.points @ rx.T) @ ry.T
    return clean_surface(m, 1.0)


def _add_gaussian_noise(mesh: pv.PolyData, sigma_mm: float, seed: int = 42) -> pv.PolyData:
    rng = np.random.default_rng(seed)
    m = mesh.copy(deep=True)
    m = m.compute_normals(point_normals=True, cell_normals=False, auto_orient_normals=True)
    normals = np.asarray(m.point_data["Normals"], dtype=float)
    nlen = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, np.maximum(nlen, 1e-8))
    noise = rng.normal(0.0, sigma_mm, size=(m.n_points, 1))
    m.points = np.asarray(m.points, dtype=float) + normals * noise
    return clean_surface(m, 1.0)


def _punch_synthetic_hole(mesh: pv.PolyData, radius_mm: float = 10.0) -> pv.PolyData:
    """Delete triangles within radius_mm of the forearm midpoint to verify No-Hole-Filling rejection."""
    s = suggested_points(mesh)
    sf = s["safe_frame"]
    o = np.asarray(sf["origin"], dtype=float)
    z = np.asarray(sf["axis_z"], dtype=float)
    x = np.asarray(sf["axis_x"], dtype=float)
    z_mid = 0.5 * (sf["safe_min_mm"] + sf["safe_max_mm"])
    target = o + z * z_mid + x * sf["radius_est_mm"]
    centers = mesh.cell_centers().points
    keep = np.linalg.norm(centers - target[None, :], axis=1) > radius_mm
    sub = mesh.extract_cells(np.flatnonzero(keep)).extract_surface(algorithm="dataset_surface")
    return clean_surface(sub, 1.0)


def _decimate_to(mesh: pv.PolyData, target_tris: int = 20000) -> pv.PolyData:
    if mesh.n_cells <= target_tris:
        return mesh.copy(deep=True)
    red = 1.0 - target_tris / mesh.n_cells
    dec = mesh.decimate_pro(red, preserve_topology=True)
    return clean_surface(dec, 1.0)


def _scale_mesh(mesh: pv.PolyData, factor: float) -> pv.PolyData:
    return clean_surface(mesh.copy(deep=True), factor)


def run_case(name: str, mesh: pv.PolyData, expect_reject: bool = False, fixed_sf: dict | None = None) -> dict:
    t0 = time.perf_counter()
    try:
        sf = fixed_sf if fixed_sf is not None else suggested_points(mesh)["safe_frame"]
        o = np.asarray(sf["origin"], dtype=float)
        z = np.asarray(sf["axis_z"], dtype=float)
        x = np.asarray(sf["axis_x"], dtype=float)
        y = np.asarray(sf["axis_y"], dtype=float)

        use_thumb = bool(sf.get("thumb_detected") and sf.get("palm_span_mm", 0) > sf.get("safe_span_mm", 0) + 12.0)
        z_start = sf["safe_min_mm"]
        z_end = sf["palm_max_mm"] if use_thumb else sf["safe_max_mm"]
        ang = math.radians(sf["thumb_seam_angle_deg"]) if use_thumb else 0.0
        r_side = (sf.get("radius_est_mm") or 30.0) + 12.0
        side_pt = (o + z * (0.5 * (z_start + z_end)) + (math.cos(ang) * x + math.sin(ang) * y) * r_side).tolist()

        params = Parameters(
            axis="AUTO",
            proximal_point=(o + z * z_start).tolist(),
            distal_point=(o + z * z_end).tolist(),
            side_point=side_pt,
            splint_mode="bivalve",
            cast_template=True,
            clearance_mm=1.5,
            padding_mm=0.5,
            thickness_mm=3.2,
            rim_flare_mm=1.4,
            seam_gap_mm=4.0,
            ventilation=True,
            hole_pitch_mm=20.0,
            hole_ratio=0.58,
            thumb_opening=use_thumb,
            thumb_side=sf.get("thumb_side", "plus"),
            thumb_height_mm=sf.get("thumb_height_mm", 38.0),
            thumb_depth_deg=22.0,
            thumb_center_from_distal_mm=sf.get("thumb_center_from_distal_mm", 24.0),
            max_sampled_deviation_mm=14.0 if use_thumb else 1.5,
            auto_orient_open_normals=True,
        )
        res = build(mesh, params)
        dt = time.perf_counter() - t0
        rep = res["report"]
        qa = rep.get("qa_gate") or {}
        pia = rep.get("pia_compensation") or {}
        sg = rep.get("seam_gap_measured") or {}
        qa_status = qa.get("qa_status", "BLOCKED" if not res["export_ready"] else "PASS")
        status = "FAIL (Should have rejected hole!)" if expect_reject else qa_status
        stl_ok = "PASS" if qa.get("stl_qa_passed") else "FAIL"
        obj_ok = "PASS" if qa.get("obj_qa_passed") else "WARN"
        return {
            "name": name,
            "tris": mesh.n_cells,
            "mode": "v4.0 Thumb" if use_thumb else "v3.2 Wrist",
            "status": status,
            "stl_obj": f"{stl_ok} / {obj_ok}",
            "time_s": round(dt, 2),
            "uncomp_min": pia.get("uncompensated_limit_min_mm", "-"),
            "comp_min": pia.get("compensated_limit_min_mm", "-"),
            "seam_range": f"{sg.get('min_mm', '-')}-{sg.get('max_mm', '-')}" if sg else "-",
            "ar_max": rep.get("quad_aspect_ratio_max", "-"),
            "note": f"len={rep.get('length_mm', 0):.1f}mm, holes={rep.get('ventilation_holes', 0)}",
        }
    except (DesignProblem, ValueError) as exc:
        dt = time.perf_counter() - t0
        status = "PASS (Rejected safely)" if expect_reject else "REJECTED"
        return {
            "name": name,
            "tris": mesh.n_cells,
            "mode": "-",
            "status": status,
            "stl_obj": "-",
            "time_s": round(dt, 2),
            "uncomp_min": "-",
            "comp_min": "-",
            "seam_range": "-",
            "ar_max": "-",
            "note": str(exc)[:95],
        }


def main():
    scan_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SCAN
    base = read_mesh(str(scan_path), 1.0)
    base_sf = suggested_points(base)["safe_frame"]
    scenarios = [
        ("1. Baseline (Artec Eva goc)", base, False, None),
        ("2. Nhieu Gauss sigma = 0.5 mm", _add_gaussian_noise(base, 0.5), False, None),
        ("3. Nhieu Gauss sigma = 1.0 mm", _add_gaussian_noise(base, 1.0), False, None),
        ("4. Duc lo gia 10 mm trong ROI (No Hole Filling)", _punch_synthetic_hole(base, 10.0), True, base_sf),
        ("5. Giam mat do luoi (~20k mat)", _decimate_to(base, 20000), False, None),
        ("6a. Xoay truc 10 deg", _rotate_mesh(base, 10.0), False, None),
        ("6b. Xoay truc 20 deg", _rotate_mesh(base, 20.0), False, None),
        ("7a. Thu nho chu vi -15% (0.85x)", _scale_mesh(base, 0.85), False, None),
        ("7b. Phong to chu vi +15% (1.15x)", _scale_mesh(base, 1.15), False, None),
    ]

    rows = []
    for title, m, expect_reject, fsf in scenarios:
        print(f"Running: {title} ...")
        row = run_case(title, m, expect_reject=expect_reject, fixed_sf=fsf)
        rows.append(row)
        print(f"  -> {row['status']} ({row['time_s']}s) | comp_min={row['comp_min']} | seam={row['seam_range']} | AR={row['ar_max']} | {row['note']}")

    lines = [
        "# Báo cáo Kiểm thử Độ bền Tổng hợp (Synthetic Stress-Test Report)",
        "",
        f"- **Ngày chạy:** {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"- **Mẫu gốc:** `{scan_path.name}` ({base.n_cells:,} tam giác)",
        "- **Mục đích:** Đánh giá độ bền của pipeline SplintFit Studio v4.2 trước nhiễu quét, mật độ thấp, góc nghiêng trục, biến thiên kích thước chi và xác minh cơ chế từ chối lỗ quét (*No Hole Filling*).",
        "- **Lưu ý khoa học:** Bảng này kiểm chứng độ ổn định phần mềm trên biến thể tổng hợp, **không thay thế** thử nghiệm trên nhiều cánh tay thật và kiểm chứng lâm sàng.",
        "",
        "| Kịch bản | Số mặt | Chế độ | QA Tổng | STL / OBJ | Thời gian (s) | Hở min trước PIA (mm) | Hở min sau PIA (mm) | Khe 2 mảnh (mm) | Max Quad AR | Ghi chú |",
        "| :--- | ---: | :--- | :--- | :---: | ---: | ---: | ---: | :---: | ---: | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['name']} | {r['tris']:,} | {r['mode']} | **{r['status']}** | {r['stl_obj']} | {r['time_s']} | {r['uncomp_min']} | {r['comp_min']} | {r['seam_range']} | {r['ar_max']} | {r['note']} |"
        )
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n[SAVED] {OUT_REPORT}")


if __name__ == "__main__":
    main()
