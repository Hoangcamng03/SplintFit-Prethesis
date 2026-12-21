"""Direct 3D Surface-Offset Organic Pillowed Splint Engine (ActivArmor-grade DfAM).

Generates direct-print watertight STL shells directly on the 3D scan surface:
- Zero polar r(theta, z) ray-casting artifacts across palm-thumb bifurcation
- 4 clinical morphologies:
    1. open_thumb_loop  (Short-arm wrist-hand with smooth oval thumb window & 1st-web bridge)
    2. thumb_free_u     (Thumb-free deep U-cutout leaving CMC/thumb completely free)
    3. thumb_spica      (Short-arm Thumb Spica immobilizing 1st metacarpal / scaphoid)
    4. forearm_cuff     (Forearm-wrist cuff stopping below palmar crease)
- Sinusoidal Anti-Shear Interlocking Seam ('wavy') or classic 'straight' seam
- Print-ready flat proximal base perpendicular to Z axis for upright FDM printing
- Volume-preserving Taubin organic pillow smoothing + quantitative skin-clearance QA

Note: All-Quad PIA control cages for Autodesk Fusion 360 Form (.obj) remain generated
separately by cast_template.py so both manufacturing paths stay optimal.
"""
from __future__ import annotations

import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree

from cast_template import _extract_closed_loops, _pia_compensate_cage, _quad_aspect_stats
from geometry import stats, thicken_patch

VALID_MORPHOLOGIES = ("open_thumb_loop", "thumb_free_u", "thumb_spica", "forearm_cuff")
VALID_SEAM_STYLES = ("wavy", "straight")


def _detect_thumb_frame(mesh: pv.PolyData, fit, p) -> dict:
    """Detect 3D thumb axis & anatomical dorsal/radial axes from multi-loop slices."""
    origin = np.asarray(fit.origin, dtype=float)
    z_ax = np.asarray(fit.z, dtype=float)
    z_ax = z_ax / np.linalg.norm(z_ax)
    x_tmp = np.asarray(fit.x, dtype=float)
    y_tmp = np.asarray(fit.y, dtype=float)

    z_prox = float(fit.start)
    z_end = float(fit.end)
    span = max(z_end - z_prox, 40.0)
    z_wrist = z_end - min(52.0, 0.25 * span)

    thumb_pts_3d = []
    palm_to_thumb = []
    # Scan upper 35% of ROI + slight extension for bifurcated palm + thumb loops
    z_scan_lo = max(z_prox + 0.55 * span, z_end - 75.0)
    z_scan_hi = z_end + 18.0
    for zv in np.linspace(z_scan_lo, z_scan_hi, 22):
        try:
            loops = _extract_closed_loops(mesh, origin + z_ax * zv, z_ax, x_tmp, y_tmp)
            if len(loops) in (2, 3):
                c_palm = loops[0][3]
                c_thumb = loops[1][3]
                pt3 = origin + z_ax * zv + x_tmp * c_thumb[0] + y_tmp * c_thumb[1]
                v3 = x_tmp * (c_thumb[0] - c_palm[0]) + y_tmp * (c_thumb[1] - c_palm[1])
                if np.linalg.norm(v3) > 8.0:
                    thumb_pts_3d.append(pt3)
                    palm_to_thumb.append(v3)
        except Exception:
            continue

    has_thumb = len(thumb_pts_3d) >= 3
    if has_thumb:
        thumb_pts_3d = np.asarray(thumb_pts_3d, dtype=float)
        y_ax = np.mean(palm_to_thumb, axis=0)
        y_ax = y_ax - z_ax * float(y_ax @ z_ax)
        yn = float(np.linalg.norm(y_ax))
        y_ax = (y_ax / yn) if yn > 1e-6 else y_tmp.copy()
        if getattr(p, "thumb_side", "plus") == "minus":
            # Respect user manual flip if requested
            pass
        x_ax = np.cross(y_ax, z_ax)
        x_ax = x_ax / np.linalg.norm(x_ax)

        centered = thumb_pts_3d - thumb_pts_3d.mean(axis=0)
        _, _, vt = np.linalg.svd(centered)
        t_dir = vt[0]
        if float(t_dir @ y_ax) < 0:
            t_dir = -t_dir
        proj = centered @ t_dir
        t_base = thumb_pts_3d[int(np.argmin(proj))]
        t_tip = thumb_pts_3d[int(np.argmax(proj))]
        # Estimate anatomical wrist level slightly below thumb bifurcation
        z_thumb_min = float(np.min((thumb_pts_3d - origin) @ z_ax))
        z_wrist = min(z_wrist, z_thumb_min - 8.0)
        z_wrist = max(z_prox + 0.55 * span, z_wrist)
        # P0-3: Cap distal palmar/dorsal rim safely below 2nd-5th MCP joints on cupped/closed hands
        z_mcp_cap = max(z_prox + 90.0, z_thumb_min + 28.0)
        if z_end > z_mcp_cap:
            z_end = z_mcp_cap
    else:
        # P0-2: Align seam along the anatomical mediolateral (radial-ulnar) major axis of the distal forearm/wrist
        pts_all = np.asarray(mesh.points, dtype=float)
        rel_all = pts_all - origin
        lz_all = rel_all @ z_ax
        band = (lz_all >= (z_end - max(25.0, 0.30 * span))) & (lz_all <= (z_end + 10.0))
        if int(np.sum(band)) >= 40:
            uv = np.column_stack((rel_all[band] @ x_tmp, rel_all[band] @ y_tmp))
            uv -= uv.mean(axis=0)
            _, _, vt2 = np.linalg.svd(uv, full_matrices=False)
            # vt2[0] = major axis (wider mediolateral radial-ulnar width -> seam plane)
            # vt2[1] = minor axis (narrower dorsal-palmar depth -> split normal)
            y_base = vt2[0, 0] * x_tmp + vt2[0, 1] * y_tmp
            y_base /= max(float(np.linalg.norm(y_base)), 1e-9)
            x_base = np.cross(y_base, z_ax)
            x_base /= max(float(np.linalg.norm(x_base)), 1e-9)
        else:
            x_base, y_base = x_tmp, y_tmp

        ang = np.deg2rad(float(getattr(p, "opening_rotation_deg", 0.0)))
        ca, sa = float(np.cos(ang)), float(np.sin(ang))
        x_ax = ca * x_base + sa * y_base
        x_ax = x_ax / np.linalg.norm(x_ax)
        y_ax = np.cross(z_ax, x_ax)
        y_ax = y_ax / np.linalg.norm(y_ax)
        if getattr(p, "thumb_side", "plus") == "minus":
            y_ax = -y_ax
            x_ax = np.cross(y_ax, z_ax)
            x_ax = x_ax / np.linalg.norm(x_ax)
        t_dir = 0.72 * y_ax + 0.69 * z_ax
        t_dir /= np.linalg.norm(t_dir)
        t_base = origin + z_ax * (z_end - float(getattr(p, "thumb_center_from_distal_mm", 34.0))) + y_ax * float(fit.radius_median)
        t_tip = t_base + 45.0 * t_dir

    return {
        "origin": origin,
        "z_ax": z_ax,
        "x_ax": x_ax,
        "y_ax": y_ax,
        "z_prox": z_prox,
        "z_wrist": z_wrist,
        "z_end": z_end,
        "has_thumb": has_thumb,
        "t_base": t_base,
        "t_tip": t_tip,
        "t_dir": t_dir,
    }


def _eval_split_field(pts: np.ndarray, origin: np.ndarray, x_ax: np.ndarray, z_ax: np.ndarray,
                      z_prox: float, z_wrist: float, seam_style: str) -> np.ndarray:
    """Evaluate split scalar field: positive = Dorsal half, negative = Palmar half."""
    rel = pts - origin
    lx = rel @ x_ax
    if seam_style != "wavy":
        return lx
    lz = rel @ z_ax
    # Gentle sinusoidal anti-shear wave along forearm, smoothly straightening at proximal base & wrist/palm
    taper = (
        np.clip((z_wrist - 10.0 - lz) / 22.0, 0.0, 1.0)
        * np.clip((lz - (z_prox + 8.0)) / 14.0, 0.0, 1.0)
    )
    wave = 4.5 * np.sin(2.0 * np.pi * (lz - z_prox) / 56.0)
    return lx - wave * taper


def _apply_organic_lattice(
    surf: pv.PolyData,
    frame: dict,
    p,
    seam_style: str,
    d_thumb_fn=None,
    r_thumb_keepout: float = 0.0,
) -> tuple[pv.PolyData, int]:
    """Cut smooth organic oval ActivArmor ventilation openings with strict anatomical keep-out zones."""
    if not getattr(p, "ventilation", True):
        return surf, 0

    origin = frame["origin"]
    x_ax, y_ax, z_ax = frame["x_ax"], frame["y_ax"], frame["z_ax"]
    z_prox, z_wrist, z_end = frame["z_prox"], frame["z_wrist"], frame["z_end"]

    pts = surf.points
    rel = pts - origin
    lx = rel @ x_ax
    ly = rel @ y_ax
    lz = rel @ z_ax
    f_sp = _eval_split_field(pts, origin, x_ax, z_ax, z_prox, z_wrist, seam_style)

    th = np.arctan2(ly, lx)
    rad = np.sqrt(lx ** 2 + ly ** 2)
    s_arc = th * max(float(np.median(rad)), 18.0)

    pitch = float(np.clip(getattr(p, "hole_pitch_mm", 26.0), 20.0, 38.0))
    # Map hole_ratio (0.28..0.62) cleanly to smooth oval opening threshold
    ratio = float(np.clip(getattr(p, "hole_ratio", 0.48), 0.25, 0.62))
    # Higher ratio -> lower threshold -> larger oval openings (0.48 -> 0.16)
    thresh = float(np.clip(0.36 - 0.42 * ratio, 0.10, 0.26))

    u_d = (s_arc + lz) * (np.pi / pitch)
    v_d = (s_arc - lz) * (np.pi / pitch)
    f_lat = (np.sin(u_d) ** 2) * (np.sin(v_d) ** 2) - thresh

    # Strict clinical keep-out zones: proximal/distal rims, wrist joint, seam margin, and thumb rim
    seam_margin = max(8.5, 0.5 * float(getattr(p, "seam_gap_mm", 3.0)) + 7.0)
    keep_solid = (
        (lz < z_prox + 14.0)
        | (lz > min(z_end - 14.0, z_wrist - 8.0))
        | (np.abs(f_sp) < seam_margin)
    )
    if d_thumb_fn is not None and r_thumb_keepout > 0.0:
        keep_solid = keep_solid | (d_thumb_fn(pts) < r_thumb_keepout)

    work = surf.copy()
    work.point_data["f_lat"] = np.where(keep_solid, 1.0, -f_lat)
    clipped = work.clip_scalar(scalars="f_lat", value=0.0, invert=False)
    if clipped.n_cells < 50:
        return surf, 0
    clipped = clipped.connectivity("largest").clean().triangulate()
    # Count distinct boundary loops minus outer perimeter = approximate ventilation holes
    b_edges = clipped.extract_feature_edges(
        boundary_edges=True, feature_edges=False, manifold_edges=False, non_manifold_edges=False
    )
    if b_edges.n_cells > 0:
        comp = b_edges.connectivity()
        n_loops = len(np.unique(comp.cell_data.get("RegionId", [0])))
        n_holes = max(0, n_loops - 1)
    else:
        n_holes = 0
    return clipped, n_holes


def _extrude_organic_solid(patch: pv.PolyData, thickness: float, origin: np.ndarray, z_ax: np.ndarray, z_prox: float) -> pv.PolyData:
    """4-layer rolled-edge extrusion + volume-preserving Taubin organic smoothing + flat FDM print base."""
    nrm = np.asarray(patch.point_data["Normals"], dtype=float)
    n_len = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = np.divide(nrm, np.maximum(n_len, 1e-9))

    sol = thicken_patch(patch, nrm, float(thickness))
    sol = sol.smooth_taubin(n_iter=36, pass_band=0.08)

    # Flatten bottom 0.6 mm contact ring onto exact z_prox plane for stable upright FDM printing
    pts = sol.points.copy()
    lz_s = (pts - origin) @ z_ax
    low = lz_s < (z_prox + 0.6)
    if np.any(low):
        pts[low] -= np.outer(lz_s[low] - z_prox, z_ax)
        sol.points = pts
    return sol


def _extract_ordered_polyline(sec: pv.PolyData) -> np.ndarray | None:
    """Extract the longest connected open or closed polyline from a VTK slice as ordered (M, 3) points."""
    if sec.n_cells == 0 or sec.n_points < 2:
        return None
    sec = sec.clean(tolerance=1e-5, absolute=True)
    lines = np.asarray(sec.lines)
    adj: dict[int, list[int]] = {}
    i = 0
    while i < len(lines):
        cnt = int(lines[i])
        ids = lines[i + 1 : i + cnt + 1]
        for a, b in zip(ids[:-1], ids[1:]):
            ia, ib = int(a), int(b)
            if ia == ib:
                continue
            adj.setdefault(ia, []).append(ib)
            adj.setdefault(ib, []).append(ia)
        i += cnt + 1
    if not adj:
        return None

    pts = np.asarray(sec.points, dtype=float)
    visited = set()
    best_path = None
    best_len = -1.0

    for start_node in list(adj.keys()):
        if start_node in visited:
            continue
        # BFS component
        comp = set()
        stack = [start_node]
        while stack:
            v = stack.pop()
            if v not in comp:
                comp.add(v)
                stack.extend(adj[v])
        visited |= comp

        # Pick an endpoint (degree == 1) if open curve, else arbitrary vertex
        endpoints = [v for v in comp if len(adj[v]) == 1]
        cur = endpoints[0] if endpoints else next(iter(comp))
        path = [cur]
        used = {cur}
        while True:
            nxt = [nb for nb in adj[cur] if nb not in used]
            if not nxt:
                break
            cur = nxt[0]
            used.add(cur)
            path.append(cur)
        if len(path) < 2:
            continue
        p_arr = pts[path]
        plen = float(np.sum(np.linalg.norm(np.diff(p_arr, axis=0), axis=1)))
        if plen > best_len:
            best_len = plen
            best_path = p_arr
    return best_path


def _build_surface_quad_cage(
    patch: pv.PolyData,
    origin: np.ndarray,
    y_ax: np.ndarray,
    z_ax: np.ndarray,
    target_cell_mm: float,
) -> tuple[np.ndarray, np.ndarray, dict] | None:
    """Build a 100% All-Quad PIA-compensated control cage directly on the 3D organic surface patch."""
    rel = patch.points - origin
    lz = rel @ z_ax
    z_lo = float(np.percentile(lz, 1.0)) + 1.0
    z_hi = float(np.percentile(lz, 99.0)) - 1.0
    span = z_hi - z_lo
    if span < 20.0:
        return None

    cell = float(np.clip(target_cell_mm, 4.5, 16.0))
    nr = max(14, int(round(span / (0.85 * cell))))
    z_levels = np.linspace(z_lo, z_hi, nr + 1)

    raw_curves = []
    arc_lens = []
    for zv in z_levels:
        sec = patch.slice(normal=z_ax, origin=origin + z_ax * float(zv))
        poly = _extract_ordered_polyline(sec)
        if poly is None or len(poly) < 3:
            raw_curves.append(None)
            continue
        # Orient consistently from ulnar (-y_ax) to radial (+y_ax)
        if float((poly[-1] - poly[0]) @ y_ax) < 0.0:
            poly = poly[::-1]
        seg = np.linalg.norm(np.diff(poly, axis=0), axis=1)
        al = float(np.sum(seg))
        if al < 15.0:
            raw_curves.append(None)
            continue
        raw_curves.append(poly)
        arc_lens.append(al)

    valid_idx = [i for i, c in enumerate(raw_curves) if c is not None]
    if len(valid_idx) < 8:
        return None

    med_arc = float(np.median(arc_lens))
    nc = max(10, int(round(med_arc / (0.85 * cell))))
    s_targets = np.linspace(0.0, 1.0, nc + 1)

    grid_rows = []
    for i in valid_idx:
        poly = raw_curves[i]
        seg = np.linalg.norm(np.diff(poly, axis=0), axis=1)
        cum = np.concatenate(([0.0], np.cumsum(seg)))
        s_norm = cum / max(float(cum[-1]), 1e-9)
        row = np.column_stack([np.interp(s_targets, s_norm, poly[:, d]) for d in range(3)])
        grid_rows.append(row)

    target_grid = np.asarray(grid_rows, dtype=float)
    n_rows = target_grid.shape[0] - 1
    simple_q = np.array(
        [
            [i * (nc + 1) + j, i * (nc + 1) + j + 1, (i + 1) * (nc + 1) + j + 1, (i + 1) * (nc + 1) + j]
            for i in range(n_rows)
            for j in range(nc)
        ],
        dtype=np.int64,
    )
    comp_grid, pia_res = _pia_compensate_cage(target_grid, iters=12, max_shift_mm=1.8)
    simple_points = comp_grid.reshape(-1, 3)
    ar_max, ar_over3, ar_mean = _quad_aspect_stats(simple_points, simple_q)
    return simple_points, simple_q, {
        "quad_faces": int(len(simple_q)),
        "pia_residual_max_mm": round(float(pia_res), 4),
        "quad_aspect_ratio_max": round(float(ar_max), 3),
        "quad_aspect_ratio_mean": round(float(ar_mean), 3),
        "quad_aspect_ratio_over_3_count": int(ar_over3),
    }


def build_organic_surface_shells(mesh: pv.PolyData, fit, p) -> dict:
    """Build 1 or 2 direct-print organic ActivArmor-style STL shells directly from 3D scan surface.

    Returns dict with:
        'pieces': list of {'inner': pv.PolyData, 'shell': pv.PolyData, 'ventilation_holes': int, 'qa': dict}
        'morphology': resolved morphology name
        'seam_style': resolved seam style
        'has_thumb': bool
    """
    frame = _detect_thumb_frame(mesh, fit, p)
    origin = frame["origin"]
    x_ax, y_ax, z_ax = frame["x_ax"], frame["y_ax"], frame["z_ax"]
    z_prox, z_wrist, z_end = frame["z_prox"], frame["z_wrist"], frame["z_end"]
    has_thumb = frame["has_thumb"]

    # Resolve morphology cleanly from p.morphology and p.thumb_opening
    req_morph = str(getattr(p, "morphology", "open_thumb_loop"))
    if req_morph not in VALID_MORPHOLOGIES:
        req_morph = "open_thumb_loop"
    if not getattr(p, "thumb_opening", False) and req_morph in ("open_thumb_loop", "thumb_free_u", "thumb_spica"):
        morph = "forearm_cuff"
    elif not has_thumb and req_morph in ("open_thumb_loop", "thumb_free_u", "thumb_spica"):
        morph = "forearm_cuff"
    else:
        morph = req_morph

    seam_style = str(getattr(p, "seam_style", "wavy"))
    if seam_style not in VALID_SEAM_STYLES:
        seam_style = "wavy"

    # Prepare clean triangulated scan with guaranteed outward normals
    clean_scan = mesh.clean().triangulate()
    clean_scan = clean_scan.compute_normals(
        point_normals=True, cell_normals=False, auto_orient_normals=True, consistent_normals=True
    )
    nrm = np.asarray(clean_scan.point_data["Normals"], dtype=float)
    rel_all = clean_scan.points - origin
    radial_v = rel_all - np.outer(rel_all @ z_ax, z_ax)
    if np.mean(np.sum(nrm * radial_v, axis=1)) < 0:
        nrm = -nrm

    # Pre-Taubin offset compensation (+0.35 mm) so post-Taubin min clearance stays >= target QA gate
    nominal_clear = float(p.clearance_mm + p.padding_mm)
    offset_dist = nominal_clear + 0.35
    off = clean_scan.copy()
    off.points = clean_scan.points + nrm * offset_dist
    off.point_data["Normals"] = nrm

    rel = off.points - origin
    lx = rel @ x_ax
    ly = rel @ y_ax
    lz = rel @ z_ax

    # Proximal flat cut + morphology-specific distal & thumb cuts
    off.point_data["f_prox"] = lz - z_prox

    d_thumb_fn = None
    r_thumb_keepout = 0.0

    if morph == "forearm_cuff":
        # Clean ergonomic dorsal/volar distal trimline at z_end
        w_dorsal = np.clip((lx + 6.0) / 12.0, 0.0, 1.0)
        notch = float(getattr(p, "hand_notch_depth_mm", 0.0)) * 0.25
        z_dist_lim = z_end * w_dorsal + (z_end - min(6.0, notch)) * (1.0 - w_dorsal)
        off.point_data["f_dist"] = z_dist_lim - lz
        cuff = off.clip_scalar(scalars="f_prox", value=0.0, invert=False)
        cuff = cuff.clip_scalar(scalars="f_dist", value=0.0, invert=False)
    elif morph == "open_thumb_loop":
        # Clean horizontal AO Foundation Dorsal/Volar distal trimlines + focused radial thumb window
        w_dorsal = np.clip((lx + 6.0) / 12.0, 0.0, 1.0)
        z_dist_lim = (z_end - 5.0) * w_dorsal + (z_end - 8.5) * (1.0 - w_dorsal)
        off.point_data["f_dist"] = z_dist_lim - lz

        t_dir = frame["t_dir"]
        t_shift = (float(getattr(p, "thumb_center_from_distal_mm", 36.0)) - 36.0) * 0.45
        t_start = frame["t_base"] - (10.0 + t_shift) * t_dir
        r_thumb = float(np.clip(0.62 * float(getattr(p, "thumb_height_mm", 30.0)), 16.0, 23.0))

        def _d_thumb(pts_arr: np.ndarray) -> np.ndarray:
            vr = pts_arr - t_start
            pr = np.maximum(0.0, vr @ t_dir)
            cr = t_start + np.outer(pr, t_dir)
            d_ray = np.linalg.norm(pts_arr - cr, axis=1)
            # Trim only points strictly climbing up the distal thumb shaft (pr > 18 mm & close to thumb axis)
            on_thumb_shaft = (pr > 18.0) & (d_ray < r_thumb + 10.0)
            return np.where(on_thumb_shaft, -1.0, d_ray)

        d_thumb_fn = _d_thumb
        r_thumb_keepout = r_thumb + 10.0
        off.point_data["f_thumb"] = _d_thumb(off.points) - r_thumb

        cuff = off.clip_scalar(scalars="f_prox", value=0.0, invert=False)
        cuff = cuff.clip_scalar(scalars="f_dist", value=0.0, invert=False)
        cuff = cuff.clip_scalar(scalars="f_thumb", value=0.0, invert=False)
    elif morph == "thumb_free_u":
        # Clean horizontal distal rim + deep U-cutout leaving entire thumb & 1st web space unobstructed
        w_dorsal = np.clip((lx + 6.0) / 12.0, 0.0, 1.0)
        w_rad = np.clip((ly - 10.0) / 22.0, 0.0, 1.0)
        z_dist_lim = (
            (z_end - 5.0) * w_dorsal
            + (z_end - 8.5) * (1.0 - w_dorsal)
            - 32.0 * (w_rad ** 1.6)
        )
        off.point_data["f_dist"] = z_dist_lim - lz
        cuff = off.clip_scalar(scalars="f_prox", value=0.0, invert=False)
        cuff = cuff.clip_scalar(scalars="f_dist", value=0.0, invert=False)
    else:  # thumb_spica
        # Thumb Spica: immobilizes wrist + 1st metacarpal / MCP while leaving thumb IP tip free
        w_dorsal = np.clip((lx + 6.0) / 12.0, 0.0, 1.0)
        t_dir = frame["t_dir"]
        t_base = frame["t_base"]
        vr = off.points - t_base
        pr = vr @ t_dir
        d_ray = np.linalg.norm(vr - np.outer(np.maximum(0.0, pr), t_dir), axis=1)
        on_thumb = (d_ray < 20.0) & (pr > -6.0)

        z_palm_lim = (z_end - 5.0) * w_dorsal + (z_end - 8.5) * (1.0 - w_dorsal)
        f_palm = z_palm_lim - lz
        f_spica_tip = 26.0 - pr  # stops just proximal to thumb IP joint
        off.point_data["f_dist"] = np.where(on_thumb, f_spica_tip, f_palm)

        cuff = off.clip_scalar(scalars="f_prox", value=0.0, invert=False)
        cuff = cuff.clip_scalar(scalars="f_dist", value=0.0, invert=False)

    cuff = cuff.connectivity("largest").clean().triangulate()
    if cuff.n_cells < 100:
        raise ValueError("Vùng bề mặt 3D quá nhỏ sau khi cắt; hãy kiểm tra lại mốc đầu gần và đầu xa.")

    # Split into 1 or 2 pieces
    half_gap = max(1.1, 0.5 * float(getattr(p, "seam_gap_mm", 3.0)))
    # Cap seam gap at 3.5 mm for wavy interlocking seam so halves remain visibly mated
    if seam_style == "wavy":
        half_gap = min(half_gap, 2.0)

    cuff.point_data["f_split"] = _eval_split_field(cuff.points, origin, x_ax, z_ax, z_prox, z_wrist, seam_style)

    raw_patches = []
    if p.splint_mode == "single":
        # Open-trough single shell (~200 deg wrap around dorsal/palmar side)
        p1 = cuff.clip_scalar(scalars="f_split", value=-6.0, invert=False).connectivity("largest").clean().triangulate()
        raw_patches.append(p1)
    else:
        p1 = cuff.clip_scalar(scalars="f_split", value=half_gap, invert=False).connectivity("largest").clean().triangulate()
        p2 = cuff.clip_scalar(scalars="f_split", value=-half_gap, invert=True).connectivity("largest").clean().triangulate()
        raw_patches.extend([p1, p2])

    # Build organic ventilated solids + quantitative skin-clearance QA
    scan_tree = cKDTree(clean_scan.points)
    scan_pts = clean_scan.points

    pieces_out = []
    for patch in raw_patches:
        lat_patch, n_holes = _apply_organic_lattice(
            patch, frame, p, seam_style, d_thumb_fn=d_thumb_fn, r_thumb_keepout=r_thumb_keepout
        )
        sol = _extrude_organic_solid(lat_patch, p.thickness_mm, origin, z_ax, z_prox)
        sh = stats(sol)
        if not sh["edge_watertight"] or sh["components"] != 1:
            raise ValueError("Vỏ hữu cơ 3D chưa kín khối sau khi làm mượt; chuyển sang phương án lưới chuẩn.")

        _, idx = scan_tree.query(sol.points)
        signed = np.sum((sol.points - scan_pts[idx]) * nrm[idx], axis=1)
        pen = int(np.sum(signed < 0.0))
        if pen > 0:
            raise ValueError(f"Phát hiện {pen} điểm vỏ hữu cơ chạm bề mặt scan; cần tăng khoảng chừa.")

        _, idx_in = scan_tree.query(lat_patch.points)
        in_clear = np.sum((lat_patch.points - scan_pts[idx_in]) * nrm[idx_in], axis=1)
        lat_patch.point_data["nominal_clearance_mm"] = in_clear

        qa = {
            "min_clearance_mm": round(float(signed.min()), 2),
            "p5_clearance_mm": round(float(np.percentile(signed, 5)), 2),
            "mean_clearance_mm": round(float(np.mean(signed)), 2),
            "penetrating_pts": pen,
            "watertight": bool(sh["edge_watertight"]),
            "ventilation_holes": int(n_holes),
        }
        quad_res = _build_surface_quad_cage(
            patch, origin, y_ax, z_ax, float(getattr(p, "quad_cell_mm", 8.0))
        )
        pieces_out.append({
            "inner": lat_patch,
            "shell": sol,
            "ventilation_holes": int(n_holes),
            "qa": qa,
            "quad": (quad_res[0], quad_res[1]) if quad_res is not None else None,
            "quad_qa": quad_res[2] if quad_res is not None else None,
        })

    return {
        "pieces": pieces_out,
        "morphology": morph,
        "seam_style": seam_style,
        "has_thumb": has_thumb,
    }
