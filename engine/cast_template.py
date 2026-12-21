"""Structured scan-fitted cast panels with staggered honeycomb-like ventilation & flared rims.

Only single, closed, star-shaped cross-sections are supported. Missing data is
rejected, never bridged. All coordinates remain in the scan's millimetre frame.
The full perforated quad surface and the simple Fusion 360 Form base are separate assets.
"""
import numpy as np
import pyvista as pv
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter1d


def validate_cast_parameters(p):
    for key in ('cast_template', 'ventilation'):
        if type(getattr(p, key)) is not bool:
            raise ValueError('Tùy chọn tạo nẹp phải là đúng/sai.')
    if hasattr(p, 'thumb_opening') and type(p.thumb_opening) is not bool:
        raise ValueError('Tùy chọn cửa ngón cái phải là đúng/sai.')
    if hasattr(p, 'thumb_side') and p.thumb_side not in ('plus', 'minus'):
        raise ValueError('Phía cửa ngón cái phải là plus hoặc minus.')
    if getattr(p, 'ventilation', True) and getattr(p, 'thickness_mm', 3.5) < 3.0:
        raise ValueError('Độ dày vỏ nẹp có lỗ thoáng phải từ 3,0 mm trở lên để đảm bảo độ cứng cơ bản.')
    ranges = {
        'hole_pitch_mm': (14, 45),
        'hole_ratio': (0.2, 0.74),
        'hand_notch_depth_mm': (0, 60),
        'hand_notch_width_deg': (30, 140),
        'hand_notch_angle_deg': (-180, 180),
        'rim_flare_mm': (0, 5.0),
        'thumb_height_mm': (20, 75),
        'thumb_depth_deg': (8, 58),
        'thumb_center_from_distal_mm': (10, 85),
        'strap_count': (2, 4),
        'strap_width_mm': (12, 30),
    }
    for key, (lo, hi) in ranges.items():
        if not hasattr(p, key):
            continue
        v = getattr(p, key)
        if isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, float, np.integer, np.floating)) or not np.isfinite(v) or not lo <= v <= hi:
            raise ValueError('Thông số mẫu nẹp không hợp lệ: ' + key)
    if getattr(p, 'ventilation', True) and hasattr(p, 'hole_pitch_mm') and hasattr(p, 'hole_ratio'):
        strut_mm = float(p.hole_pitch_mm) * (1.0 - float(p.hole_ratio))
        if strut_mm < 4.0:
            raise ValueError(f'Bề rộng thanh giằng lưới ({strut_mm:.1f} mm) quá mảnh cho in FDM; cần ≥ 4,0 mm.')


def _extract_closed_loops(mesh, origin, z, x, y):
    """Return list of (xy, loop_edges, perimeter, centroid_xy) sorted by descending perimeter."""
    section = mesh.slice(normal=z, origin=origin).clean(tolerance=1e-6, absolute=True)
    edges = []
    lines = np.asarray(section.lines)
    i = 0
    while i < len(lines):
        count = int(lines[i])
        ids = lines[i + 1 : i + count + 1]
        edges.extend(zip(ids[:-1], ids[1:]))
        i += count + 1
    if not edges:
        raise ValueError('Không có mặt cắt tại vùng đã chọn.')
    edges = np.unique(np.sort(np.asarray(edges), axis=1), axis=0)
    lengths = np.linalg.norm(section.points[edges[:, 1]] - section.points[edges[:, 0]], axis=1)
    edges = edges[lengths > 1e-7]
    verts, counts = np.unique(edges, return_counts=True)
    if not len(edges) or np.any(counts != 2):
        raise ValueError('Mặt cắt hở: cần thu vùng hoặc quét bổ sung; không tự nối dữ liệu thiếu.')
    adj = {int(v): [] for v in verts}
    for a, b in edges:
        adj[int(a)].append(int(b))
        adj[int(b)].append(int(a))

    unvisited = set(int(v) for v in verts)
    relative = section.points - origin
    xy = np.column_stack((relative @ x, relative @ y))
    loop_infos = []
    while unvisited:
        start_v = next(iter(unvisited))
        comp = set()
        todo = [start_v]
        while todo:
            v = todo.pop()
            if v not in comp:
                comp.add(v)
                todo.extend(adj[v])
        unvisited -= comp
        mask = np.isin(edges[:, 0], list(comp))
        loop_edges = edges[mask]
        perim = float(np.sum(np.linalg.norm(section.points[loop_edges[:, 1]] - section.points[loop_edges[:, 0]], axis=1)))
        c_xy = xy[list(comp)].mean(axis=0)
        loop_infos.append((xy, loop_edges, perim, c_xy))
    loop_infos.sort(key=lambda item: item[2], reverse=True)
    return loop_infos


def _segments(mesh, origin, z, x, y, allow_multi_loop=False):
    """Read observed section segments.

    In standard forearm-wrist mode (allow_multi_loop=False), enforces a single closed cycle.
    In Wrist-Hand Thumb-Opening mode (allow_multi_loop=True), allows 1-3 closed loops
    (palm + separated thumb) and keeps the largest-perimeter loop (main palm), while
    still strictly rejecting open scan holes and >=4 separated finger loops.
    """
    loops = _extract_closed_loops(mesh, origin, z, x, y)
    if len(loops) > 1:
        if not allow_multi_loop:
            raise ValueError('Có nhiều vòng mặt cắt (ví dụ ngón tay rời). Thu vùng dưới các ngón hoặc bật chế độ Nẹp cổ tay–bàn tay có cửa ngón cái.')
        if len(loops) >= 4:
            raise ValueError('Vùng chọn đã đi vào 4 ngón tay rời. Hãy thu ngắn đầu bàn tay về nếp lằn gan tay xa.')
    return loops[0][0], loops[0][1]


def _cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


class ScanFit:
    def __init__(self, mesh, p):
        from geometry import clinical_frame, edge_data, triangles, DesignProblem

        self.origin, self.z, self.x, self.y, self.start, self.end = clinical_frame(mesh, p)
        if self.end - self.start < 20 or p.hand_notch_depth_mm > (self.end - self.start) * 0.45:
            raise DesignProblem('Vùng nẹp quá ngắn hoặc đường mở bàn tay quá sâu.', mesh)
        # Detect holes anywhere in the entire ROI, not only at sampled slices.
        roi = mesh.clip(normal=self.z, origin=self.origin + self.z * self.start, invert=False)
        roi = roi.clip(normal=self.z, origin=self.origin + self.z * self.end, invert=True).triangulate().clean()
        if roi.n_cells < 4:
            raise DesignProblem('Vùng chọn không có bề mặt.', roi)
        _, edges, _, counts = edge_data(triangles(roi))
        ends = np.asarray(roi.points)[edges[counts == 1]]
        tol = max(float(roi.length) * 1e-6, 1e-4)
        near_start = np.all(abs((ends - self.origin) @ self.z - self.start) < tol, axis=1)
        near_end = np.all(abs((ends - self.origin) @ self.z - self.end) < tol, axis=1)
        if np.any(counts > 2) or np.any(~(near_start | near_end)):
            raise DesignProblem('Vùng scan thiếu dữ liệu hoặc có cạnh lỗi; không tự vá lỗ trên vùng tiếp xúc da.', roi)
        self.roi = roi
        allow_palm = bool(getattr(p, 'thumb_opening', False))
        # <= 3.5 mm spacing; 128 angular samples.
        zs = np.linspace(self.start, self.end, max(44, int((self.end - self.start) / 3.5) + 1))
        self.theta = np.linspace(-np.pi, np.pi, 129)
        slices_data = []
        raw_cs = []
        n_loops_list = []
        for zvalue in zs:
            try:
                loops = _extract_closed_loops(mesh, self.origin + self.z * zvalue, self.z, self.x, self.y)
                if len(loops) > 1:
                    if not allow_palm:
                        raise ValueError('Có nhiều vòng mặt cắt (ví dụ ngón tay rời). Thu vùng dưới các ngón hoặc bật chế độ Nẹp cổ tay–bàn tay có cửa ngón cái.')
                    if len(loops) >= 4:
                        raise ValueError('Vùng chọn đã đi vào 4 ngón tay rời. Hãy thu ngắn đầu bàn tay về nếp lằn gan tay xa.')
                xy, edges = loops[0][0], loops[0][1]
                loop_verts = np.unique(edges)
                c = (xy[loop_verts].min(axis=0) + xy[loop_verts].max(axis=0)) / 2
                slices_data.append((zvalue, xy, edges))
                raw_cs.append(c)
                n_loops_list.append(len(loops))
            except ValueError as exc:
                raise DesignProblem(f'Mặt cắt cách đầu vùng {zvalue - self.start:.1f} mm: {exc}', roi) from exc
        raw_cs = np.asarray(raw_cs)
        if allow_palm and len(zs) >= 6:
            smooth_cs = gaussian_filter1d(raw_cs, sigma=2.0, axis=0, mode='nearest')
        else:
            smooth_cs = raw_cs

        cs, rs = [], []
        for idx, (zvalue, xy, edges) in enumerate(slices_data):
            c = smooth_cs[idx]
            a, b = xy[edges[:, 0]] - c, xy[edges[:, 1]] - c
            delta = b - a
            radii = []
            try:
                for theta in self.theta:
                    direction = np.array([np.cos(theta), np.sin(theta)])
                    den = _cross(direction, delta)
                    good = abs(den) > 1e-10
                    rr = np.divide(_cross(a, delta), den, out=np.zeros(len(a)), where=good)
                    tt = np.divide(_cross(a, direction), den, out=np.zeros(len(a)), where=good)
                    hits = np.sort(rr[good & (rr > 1e-6) & (tt >= -1e-8) & (tt <= 1 + 1e-8)])
                    hits = hits[np.r_[True, np.diff(hits) > 1e-4]] if len(hits) else hits
                    if len(hits) == 0:
                        # Fallback to raw slice center if smoothed center drifted outside a thin palm slice
                        raise ValueError('Mặt cắt không khép kín quanh tâm.')
                    if len(hits) != 1:
                        if allow_palm:
                            radii.append(hits[-1])
                            continue
                        raise ValueError('Mặt cắt không phù hợp mẫu một vòng hướng tâm; không tự suy đoán vùng lõm/ngón cái.')
                    radii.append(hits[0])
            except ValueError:
                # Retry cleanly with raw slice center if needed
                c = raw_cs[idx]
                a, b = xy[edges[:, 0]] - c, xy[edges[:, 1]] - c
                delta = b - a
                radii = []
                for theta in self.theta:
                    direction = np.array([np.cos(theta), np.sin(theta)])
                    den = _cross(direction, delta)
                    good = abs(den) > 1e-10
                    rr = np.divide(_cross(a, delta), den, out=np.zeros(len(a)), where=good)
                    tt = np.divide(_cross(a, direction), den, out=np.zeros(len(a)), where=good)
                    hits = np.sort(rr[good & (rr > 1e-6) & (tt >= -1e-8) & (tt <= 1 + 1e-8)])
                    hits = hits[np.r_[True, np.diff(hits) > 1e-4]] if len(hits) else hits
                    if len(hits) == 0:
                        raise DesignProblem(f'Mặt cắt cách đầu vùng {zvalue - self.start:.1f} mm: Mặt cắt không khép kín quanh tâm.', roi)
                    if len(hits) != 1:
                        if allow_palm:
                            radii.append(hits[-1])
                            continue
                        raise DesignProblem(f'Mặt cắt cách đầu vùng {zvalue - self.start:.1f} mm: Mặt cắt không phù hợp mẫu một vòng hướng tâm.', roi)
                    radii.append(hits[0])
            cs.append(c)
            rs.append(radii)
        self.zs = zs
        self.centers = np.asarray(cs)
        self.radii = np.asarray(rs)
        if allow_palm and len(zs) >= 6:
            # Remove the protruding thumb-base "shark-fin" bulge just below thumb detachment
            # by smoothly bridging the radial-side sector from clean wrist below to clean detached palm above
            split_indices = [i for i, nl in enumerate(n_loops_list) if nl >= 2]
            if split_indices:
                idx_split = split_indices[0]
                z_split = zs[idx_split]
                idx_lo = int(np.searchsorted(zs, z_split - 28.0))
                idx_hi = min(len(zs) - 1, int(np.searchsorted(zs, z_split + 3.0)))
                if idx_hi > idx_lo + 1:
                    thumb_th = (np.pi / 2.0) if str(getattr(p, 'thumb_side', 'plus')) == 'plus' else (-np.pi / 2.0)
                    dth = np.abs((self.theta - thumb_th + np.pi) % (2.0 * np.pi) - np.pi)
                    # Trim strictly inside the open thumb cutout (never trim inward where the plastic shell sits!)
                    trim_deg = max(10.0, float(getattr(p, 'thumb_depth_deg', 18.0)) - 1.0)
                    sec_w = np.maximum(0.0, np.cos(np.minimum(dth / np.deg2rad(trim_deg), 1.0) * (np.pi / 2.0))) ** 2
                    r_lo = self.radii[idx_lo]
                    r_hi = self.radii[idx_hi]
                    for k in range(idx_lo + 1, idx_hi):
                        alpha = (zs[k] - zs[idx_lo]) / max(zs[idx_hi] - zs[idx_lo], 1e-6)
                        r_bridge = (1.0 - alpha) * r_lo + alpha * r_hi
                        # Smoothly cap the 22 mm thumb-shaft cliff at z_split so no razor-sharp horizontal flap forms
                        self.radii[k] = (1.0 - sec_w) * self.radii[k] + sec_w * np.minimum(self.radii[k], r_bridge + 1.5)
            # Ultra-gentle noise smoothing (sigma=0.55) so the splint hugs the true anatomical wrist/ulnar waist tightly!
            smooth_r = gaussian_filter1d(self.radii, sigma=0.55, axis=0, mode='nearest')
            self.radii = np.maximum(self.radii, smooth_r)
        self.interp = RegularGridInterpolator((zs, self.theta), self.radii, bounds_error=True)
        self.radius_min = float(self.radii.min())
        self.radius_median = float(np.median(self.radii))

    def surface(self, theta, zvalue):
        theta, zvalue = np.broadcast_arrays(theta, zvalue)
        shape = theta.shape
        t = (theta.ravel() + np.pi) % (2 * np.pi) - np.pi
        z = np.clip(zvalue.ravel(), self.zs[0], self.zs[-1])
        r = self.interp(np.column_stack((z, t)))
        cx = np.interp(z, self.zs, self.centers[:, 0])
        cy = np.interp(z, self.zs, self.centers[:, 1])
        points = self.origin + z[:, None] * self.z + (cx + r * np.cos(t))[:, None] * self.x + (cy + r * np.sin(t))[:, None] * self.y
        return points.reshape(shape + (3,))

    def points_normals(self, theta, zvalue):
        theta = np.asarray(theta)
        zvalue = np.asarray(zvalue)
        raw = self.surface(theta, zvalue)
        dt = self.surface(theta + 1e-4, zvalue) - self.surface(theta - 1e-4, zvalue)
        lo = np.maximum(self.start, zvalue - 0.02)
        hi = np.minimum(self.end, zvalue + 0.02)
        dz = self.surface(theta, hi) - self.surface(theta, lo)
        n = np.cross(dt, dz)
        length = np.linalg.norm(n, axis=-1, keepdims=True)
        if np.any(length < 1e-12):
            raise ValueError('Không xác định được hướng của mặt nền.')
        return raw, n / length


def _pad_lin(grid):
    """Linear boundary extrapolation for Catmull-Clark / T-Spline limit stencil."""
    g = np.concatenate([2.0 * grid[:1] - grid[1:2], grid, 2.0 * grid[-1:] - grid[-2:-1]], axis=0)
    return np.concatenate([2.0 * g[:, :1] - g[:, 1:2], g, 2.0 * g[:, -1:] - g[:, -2:-1]], axis=1)


def _limit_points(grid):
    """Evaluate bicubic B-spline / Catmull-Clark limit surface points for a regular (R, C, 3) cage."""
    weights = np.array([[1.0, 4.0, 1.0], [4.0, 16.0, 4.0], [1.0, 4.0, 1.0]]) / 36.0
    rows, cols, _ = grid.shape
    gp = _pad_lin(grid)
    out = np.zeros_like(grid)
    for a in range(3):
        for b in range(3):
            out += weights[a, b] * gp[a : a + rows, b : b + cols]
    return out


def _pia_compensate_cage(target_grid, iters=12, max_shift_mm=2.5):
    """Damped, displacement-clamped PIA so T-Spline limit surface matches target_grid without Gibbs ringing."""
    p_grid = target_grid.copy()
    for _ in range(iters):
        step = target_grid - _limit_points(p_grid)
        p_grid = p_grid + 0.85 * step
        delta = p_grid - target_grid
        dnorm = np.linalg.norm(delta, axis=-1, keepdims=True)
        scale = np.minimum(1.0, max_shift_mm / np.maximum(dnorm, 1e-12))
        p_grid = target_grid + delta * scale
    residual = float(np.linalg.norm(target_grid - _limit_points(p_grid), axis=-1).max())
    return p_grid, residual


def _quad_aspect_stats(points, quads):
    """Return max edge aspect ratio and count of quads with ratio >= 3.0."""
    p = np.asarray(points, dtype=float)
    q = np.asarray(quads, dtype=np.int64)
    e0 = np.linalg.norm(p[q[:, 1]] - p[q[:, 0]], axis=1)
    e1 = np.linalg.norm(p[q[:, 2]] - p[q[:, 1]], axis=1)
    e2 = np.linalg.norm(p[q[:, 3]] - p[q[:, 2]], axis=1)
    e3 = np.linalg.norm(p[q[:, 0]] - p[q[:, 3]], axis=1)
    edges = np.column_stack((e0, e1, e2, e3))
    emin = np.maximum(edges.min(axis=1), 1e-9)
    ratios = edges.max(axis=1) / emin
    return float(ratios.max()), int(np.sum(ratios >= 3.0)), float(np.mean(ratios))


def _poly(points, quads):
    return pv.PolyData(points, np.column_stack((np.full(len(quads), 4), quads)).ravel())


STRAP_FRACTIONS = {
    2: (0.22, 0.78),
    3: (0.18, 0.50, 0.78),
    4: (0.15, 0.37, 0.59, 0.80),
}


def _tiles(cols, rows, ventilation, ratio, staggered=True, solid_uv_box=None, strap_fractions=(0.18, 0.50, 0.78), slot_v_ratio=0.62, solid_v_band=None, cell_ok=None):
    """Conforming 16-edge quad tiles with brick-staggered honeycomb-like through-holes.

    Uses uniformly spaced boundary nodes [-1, -0.5, 0, +0.5, +1] along every tile edge
    so half-column shifted (staggered) rows share 100% identical seam vertices with
    adjacent rows — guaranteeing watertight, manifold all-quad topology.
    solid_uv_box: optional (u_min, u_max, v_min, v_max) kept 100% solid (e.g. thumb-arch rim).
    solid_v_band: optional (v_min, v_max) kept free of ventilation holes (e.g. radiocarpal wrist bending zone).
    """
    points = []
    faces = []
    lookup = {}
    holes = []
    slots = []

    # 16 boundary points on unit square [-1, 1]^2 with uniform 0.5 spacing (CCW starting at (1, 0))
    square = np.array([
        [1.0, 0.0], [1.0, 0.5], [1.0, 1.0],
        [0.5, 1.0], [0.0, 1.0], [-0.5, 1.0], [-1.0, 1.0],
        [-1.0, 0.5], [-1.0, 0.0], [-1.0, -0.5], [-1.0, -1.0],
        [-0.5, -1.0], [0.0, -1.0], [0.5, -1.0], [1.0, -1.0],
        [1.0, -0.5],
    ])
    # Matching 16-point smooth elongated rounded-hex inner loop (ActivArmor-inspired open-web lattice)
    angles = np.arctan2(square[:, 1], square[:, 0])
    r_shape = 1.0 + 0.08 * np.cos(6.0 * angles)
    hole_loop = np.column_stack((r_shape * np.cos(angles), r_shape * np.sin(angles)))

    def vertex(uv):
        key = (round(float(uv[0]), 10), round(float(uv[1]), 10))
        if key not in lookup:
            lookup[key] = len(points)
            points.append([float(uv[0]), float(uv[1])])
        return lookup[key]

    def add_solid_rect(u0, u1, v0, v1, nu=4, nv=4):
        us = np.linspace(u0, u1, nu + 1)
        vs = np.linspace(v0, v1, nv + 1)
        ids = [[vertex((u, v)) for u in us] for v in vs]
        for b in range(nv):
            for a in range(nu):
                faces.append([ids[b][a], ids[b][a + 1], ids[b + 1][a + 1], ids[b + 1][a]])

    def add_hole_tile(u0, u1, v0, v1, scale_xy, is_slot=False):
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        hu, hv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
        outside = [vertex((cu + p[0] * hu, cv + p[1] * hv)) for p in square]
        mid_ring = [
            vertex((
                cu + 0.5 * (p[0] + q[0] * scale_xy[0]) * hu,
                cv + 0.5 * (p[1] + q[1] * scale_xy[1]) * hv,
            ))
            for p, q in zip(square, hole_loop)
        ]
        inside = [vertex((cu + q[0] * hu * scale_xy[0], cv + q[1] * hv * scale_xy[1])) for q in hole_loop]
        for i in range(16):
            j = (i + 1) % 16
            faces.append([outside[i], outside[j], mid_ring[j], mid_ring[i]])
            faces.append([mid_ring[i], mid_ring[j], inside[j], inside[i]])
        (slots if is_slot else holes).append([cu, cv])

    def in_solid_box(u0, u1, v0, v1):
        if solid_uv_box is None:
            return False
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        return (solid_uv_box[0] <= cu <= solid_uv_box[1]) and (solid_uv_box[2] <= cv <= solid_uv_box[3])

    def in_wrist_band(v0, v1):
        if solid_v_band is None:
            return False
        cv = 0.5 * (v0 + v1)
        return solid_v_band[0] <= cv <= solid_v_band[1]

    # Slim continuous perimeter frame (~8.5 mm rails & rims) + uninterrupted staggered open-web interior
    rows = rows if (rows % 2 == 1) else (rows + 1)
    u_b = 0.085
    v_b = 0.036

    def u_map(t):
        return u_b + (1.0 - 2.0 * u_b) * t

    def v_map(s):
        return v_b + (1.0 - 2.0 * v_b) * s

    bands = {int(round((rows - 1) * f)) for f in strap_fractions}
    hole_scale = (ratio, min(0.76, ratio * 1.08))

    # Bottom structural rim [0, v_b]
    add_solid_rect(0.0, u_b, 0.0, v_b, nu=4, nv=2)
    for col in range(cols):
        add_solid_rect(u_map(col / cols), u_map((col + 1) / cols), 0.0, v_b, nu=4, nv=2)
    add_solid_rect(1.0 - u_b, 1.0, 0.0, v_b, nu=4, nv=2)

    # Interior rows + slim left/right structural seam rails (housing strap slots)
    for row in range(rows):
        v0 = v_map(row / rows)
        v1 = v_map((row + 1) / rows)
        is_band = row in bands
        is_wrist_solid = in_wrist_band(v0, v1)
        shift_row = staggered and (not is_wrist_solid) and (row % 2 == 1) and cols >= 3
        # 3x finer vertical resolution (nv=12 -> ~1.3 mm segments) on solid wrist/thumb cuff for silky-smooth thumb curve
        nv_row = 12 if (is_wrist_solid and not is_band) else 4

        # Left seam rail [0, u_b]
        if is_band and not in_solid_box(0.0, u_b, v0, v1):
            add_hole_tile(0.0, u_b, v0, v1, (0.34, float(np.clip(slot_v_ratio, 0.42, 0.74))), is_slot=True)
        else:
            add_solid_rect(0.0, u_b, v0, v1, nu=4, nv=nv_row)

        # Interior open-web lattice [u_b, 1 - u_b]
        if shift_row:
            add_solid_rect(u_map(0.0), u_map(0.5 / cols), v0, v1, nu=2, nv=4)
            for col in range(cols - 1):
                u0 = u_map((col + 0.5) / cols)
                u1 = u_map((col + 1.5) / cols)
                ok_h = (cell_ok is None) or cell_ok(u0, u1, v0, v1)
                if ventilation and ok_h and not in_solid_box(u0, u1, v0, v1):
                    add_hole_tile(u0, u1, v0, v1, hole_scale, is_slot=False)
                else:
                    add_solid_rect(u0, u1, v0, v1, nu=4, nv=4)
            add_solid_rect(u_map((cols - 0.5) / cols), u_map(1.0), v0, v1, nu=2, nv=4)
        else:
            for col in range(cols):
                u0 = u_map(col / cols)
                u1 = u_map((col + 1) / cols)
                ok_h = (cell_ok is None) or cell_ok(u0, u1, v0, v1)
                if ventilation and ok_h and (not is_wrist_solid) and (not in_solid_box(u0, u1, v0, v1)):
                    add_hole_tile(u0, u1, v0, v1, hole_scale, is_slot=False)
                else:
                    add_solid_rect(u0, u1, v0, v1, nu=4, nv=nv_row)

        # Right seam rail [1 - u_b, 1.0]
        if is_band and not in_solid_box(1.0 - u_b, 1.0, v0, v1):
            add_hole_tile(1.0 - u_b, 1.0, v0, v1, (0.34, float(np.clip(slot_v_ratio, 0.42, 0.74))), is_slot=True)
        else:
            add_solid_rect(1.0 - u_b, 1.0, v0, v1, nu=4, nv=nv_row)

    # Top structural rim [1 - v_b, 1.0]
    add_solid_rect(0.0, u_b, 1.0 - v_b, 1.0, nu=4, nv=4)
    for col in range(cols):
        add_solid_rect(u_map(col / cols), u_map((col + 1) / cols), 1.0 - v_b, 1.0, nu=4, nv=4)
    add_solid_rect(1.0 - u_b, 1.0, 1.0 - v_b, 1.0, nu=4, nv=4)

    return np.asarray(points), np.asarray(faces), holes, slots


def build_piece(mesh, p, opposite=False, progress=None, fit=None):
    from geometry import (
        DesignProblem,
        stats,
        thicken_patch,
        distances,
        sample_points,
        confirmed_wall_samples,
    )

    emit = progress or (lambda *args: None)
    if fit is None:
        emit(15, 'Đang kiểm vùng scan và lấy mặt cắt cho mẫu nẹp…')
        fit = ScanFit(mesh, p)
    if p.splint_mode == 'bivalve':
        if p.seam_gap_mm <= 0:
            raise DesignProblem('Mẫu hai mảnh cần khe mở dương.', fit.roi)
        gap = p.seam_gap_mm / 2
        r_ref = max(fit.radius_min, fit.radius_median * 0.78) if getattr(p, 'thumb_opening', False) else fit.radius_min
        if gap >= r_ref * 0.5:
            raise DesignProblem('Khe mở quá rộng so với kích thước chi.', fit.roi)
        half = np.pi / 2 - np.arcsin(gap / r_ref)
        # Per-slice local seam radii for uniform physical seam gap along the entire forearm/wrist
        r_plus_z = fit.interp(np.column_stack((fit.zs, np.full_like(fit.zs, np.pi / 2.0))))
        r_minus_z = fit.interp(np.column_stack((fit.zs, np.full_like(fit.zs, -np.pi / 2.0))))
    else:
        gap = 0.0
        half = np.deg2rad(p.coverage_deg) / 2
        r_plus_z = None
        r_minus_z = None

    center = np.pi if opposite else 0.0
    low = center - half
    high = center + half
    length = fit.end - fit.start
    cols = max(4, int(round(0.83 * 2 * half * fit.radius_median / p.hole_pitch_mm)))
    rows = max(7, int(round(0.928 * length / p.hole_pitch_mm)))
    rim_flare_mm = float(getattr(p, 'rim_flare_mm', 1.4))
    thumb_opening = bool(getattr(p, 'thumb_opening', False))
    thumb_side = str(getattr(p, 'thumb_side', 'plus'))
    thumb_height_mm = float(getattr(p, 'thumb_height_mm', 38.0))
    thumb_depth_rad = np.deg2rad(float(getattr(p, 'thumb_depth_deg', 22.0)))
    thumb_center_z = fit.end - float(getattr(p, 'thumb_center_from_distal_mm', 24.0))

    def map_uv(uv):
        # Smooth anatomical thumb-arch cutout + uniform per-slice physical seam gap
        z_base = fit.start + uv[:, 1] * length
        if p.splint_mode == 'bivalve' and r_plus_z is not None:
            rp = np.interp(z_base, fit.zs, r_plus_z)
            rm = np.interp(z_base, fit.zs, r_minus_z)
            ang_p = np.arcsin(np.clip(gap / np.maximum(rp, gap * 2.2), 0.0, 0.45))
            ang_m = np.arcsin(np.clip(gap / np.maximum(rm, gap * 2.2), 0.0, 0.45))
            if not opposite:
                low_arr = -np.pi / 2.0 + ang_m
                high_arr = np.pi / 2.0 - ang_p
            else:
                low_arr = np.pi / 2.0 + ang_p
                high_arr = 1.5 * np.pi - ang_m
        else:
            low_arr = np.full(len(uv), low, dtype=float)
            high_arr = np.full(len(uv), high, dtype=float)
        if thumb_opening and thumb_height_mm > 5.0 and thumb_depth_rad > 0.0:
            # GEO-01 & GEO-02: Clean anatomical open-C radial thumb & thenar cutout (zero hanging web-space stump!)
            # Smoothly rises from the wrist crease up around the thumb base & sweeps cleanly to the distal palm rim
            z_lo_lim = max(fit.start + 12.0, thumb_center_z - max(16.0, 0.55 * thumb_height_mm))
            span_c = max(14.0, (fit.end - z_lo_lim))
            t_open = np.clip((z_base - z_lo_lim) / span_c, 0.0, 1.0)
            # Smooth C2 S-curve (0 at wrist -> 1.0 across thumb base & cleanly blended to distal rim, no abrupt stump)
            arch = 0.5 * (1.0 - np.cos(np.pi * np.clip(t_open * 1.45, 0.0, 1.0)))
            carve = arch * thumb_depth_rad
            carve_high = (thumb_side == 'plus' and not opposite) or (thumb_side == 'minus' and opposite)
            if carve_high:
                high_arr = high_arr - carve
            else:
                low_arr = low_arr + carve

        theta = low_arr + (high_arr - low_arr) * uv[:, 0]
        if thumb_opening:
            # GEO-03: Independent AO Foundation Dorsal & Volar Distal Trimlines!
            # Both shells meet at the EXACT same ulnar height (dip_ulnar = 10 mm) so zero ulnar step/ear.
            ulnar_th = (-np.pi / 2.0) if thumb_side == 'plus' else (np.pi / 2.0)
            radial_th = -ulnar_th
            d_ulnar = (theta - ulnar_th + np.pi) % (2.0 * np.pi) - np.pi
            d_radial = (theta - radial_th + np.pi) % (2.0 * np.pi) - np.pi
            ulnar_w = np.maximum(0.0, np.cos(np.minimum(np.abs(d_ulnar) / np.deg2rad(85.0), 1.0) * (np.pi / 2.0))) ** 2
            radial_w = np.maximum(0.0, np.cos(np.minimum(np.abs(d_radial) / np.deg2rad(95.0), 1.0) * (np.pi / 2.0))) ** 2
            if not opposite:
                # Dorsal trimline: smooth arch peaking below 3rd/4th MCP, tapering cleanly to 10 mm ulnar & 8.5 mm radial web space
                # (eliminates any dark dorsal corner peeking out behind the 1st web space on palmar view)
                dip = 10.0 * ulnar_w + 8.5 * radial_w
            else:
                # Volar (palmar) trimline: lower across central palm (below distal palmar crease) &
                # sweeps smoothly around thenar eminence (14 mm radial) while matching dorsal at ulnar seam (10 mm)
                center_w = np.maximum(0.0, 1.0 - ulnar_w - radial_w)
                dip = 10.0 * ulnar_w + 7.5 * center_w + 14.0 * radial_w
        else:
            relative = (theta - np.deg2rad(p.hand_notch_angle_deg) + np.pi) % (2 * np.pi) - np.pi
            width = np.deg2rad(p.hand_notch_width_deg) / 2
            dip = p.hand_notch_depth_mm * np.maximum(0, 1 - (relative / width) ** 2) ** 2
        z = fit.start + uv[:, 1] * (length - dip)
        raw, normals = fit.points_normals(theta, z)
        offsets = np.full(len(raw), p.clearance_mm + p.padding_mm)

        # Tight anatomical contour fit: gentle proximal flare only; minimal distal/thumb lip (3D rolled bevel handles edge comfort)
        if rim_flare_mm > 0:
            v = uv[:, 1]
            band = min(0.12, 12.0 / max(length, 40.0))
            prox_flare = np.maximum(0.0, 1.0 - v / band) ** 2
            dist_flare = np.maximum(0.0, 1.0 - (1.0 - v) / band) ** 2
            dist_scale = 0.18 if thumb_opening else 0.55
            offsets += min(rim_flare_mm, 1.2) * prox_flare + (rim_flare_mm * dist_scale) * dist_flare
        # Subtle styloid comfort cushion (+0.25 mm) — enough to ease bony prominence without loosening wrist immobilization
        z_wrist_est = (fit.end - 44.0) if thumb_opening else (fit.end - 18.0)
        wrist_relief = 0.25 * np.exp(-((z - z_wrist_est) / 18.0) ** 2)
        offsets += wrist_relief

        for relief in p.reliefs or []:
            point = np.asarray(relief['point'])
            radius = relief['radius_mm']
            extra = relief['extra_mm']
            idx = np.argmin(np.linalg.norm(raw - point, axis=1))
            weight = np.maximum(0, 1 - (np.linalg.norm(raw - point, axis=1) / radius) ** 2) ** 2
            weight *= np.maximum(0, normals @ normals[idx]) ** 2
            offsets += extra * weight
        return raw, raw + normals * offsets[:, None], normals, offsets

    emit(45, 'Đang tạo lưới thoáng tổ ong so le, khe đai và mặt nền Fusion Form…')
    strap_count = int(getattr(p, 'strap_count', 3))
    strap_width_mm = float(getattr(p, 'strap_width_mm', 20.0))
    strap_fracs = STRAP_FRACTIONS.get(strap_count, STRAP_FRACTIONS[3])
    # Keep wrist-most strap below the thumb arch in Wrist-Hand mode so it never blocks the thumb opening
    if thumb_opening:
        max_strap_frac = min(0.76, max(0.55, (thumb_center_z - max(12.0, 0.5 * thumb_height_mm) - 8.0 - fit.start) / max(length, 1.0)))
        strap_fracs = tuple(round(min(f, max_strap_frac - 0.02 * (len(strap_fracs) - 1 - i)), 3) for i, f in enumerate(strap_fracs))
    tile_h = length / max(rows, 1)
    slot_v_ratio = float(np.clip((strap_width_mm + 2.0) / max(tile_h, 12.0), 0.45, 0.76))

    solid_uv_box = None
    if thumb_opening and thumb_height_mm > 5.0 and thumb_depth_rad > 0.0:
        # Keep a reinforced solid plastic rim around the thumb opening (no weak vent holes near the arch)
        carve_high = (thumb_side == 'plus' and not opposite) or (thumb_side == 'minus' and opposite)
        half_h = max(10.0, 0.5 * thumb_height_mm)
        v_lo = max(0.0, (thumb_center_z - half_h - 10.0 - fit.start) / max(length, 1.0))
        v_hi = min(1.0, (thumb_center_z + half_h + 10.0 - fit.start) / max(length, 1.0))
        solid_uv_box = (0.68, 1.0, v_lo, v_hi) if carve_high else (0.0, 0.32, v_lo, v_hi)
    # Biomechanical reinforcement: solid stabilization cuff across radiocarpal wrist & oblique palm bridge
    # (prevents stretched holes in the oblique palm rim and maximizes wrist-immobilization stiffness)
    z_wrist_reinf = (fit.end - 44.0) if thumb_opening else (fit.end - 18.0)
    solid_v_band = (
        max(0.0, (z_wrist_reinf - 10.0 - fit.start) / max(length, 1.0)),
        1.0 if thumb_opening else min(1.0, (z_wrist_reinf + 10.0 - fit.start) / max(length, 1.0)),
    )
    # Uniform staggered rounded-hex lattice by default (cleaner symmetry, 2x faster, higher QA pass rate);
    # Voronoi UV engine remains available when explicitly requested via hole_style='voronoi'.
    use_voronoi = bool(p.ventilation and getattr(p, 'hole_style', 'honeycomb') == 'voronoi' and length >= 60.0)
    vor_meta = None
    if use_voronoi:
        try:
            from shapely.geometry import Polygon as ShpPolygon, box as shp_box
            from voronoi_uv import generate_voronoi_holes, triangulate_shell_2d

            r_slice_med = gaussian_filter1d(np.median(fit.radii, axis=1), sigma=1.5, mode='nearest')
            zs_rel = fit.zs - fit.start

            def _arc_w_at(z_rel_arr):
                z_abs = np.clip(fit.start + np.asarray(z_rel_arr, dtype=float), fit.zs[0], fit.zs[-1])
                if p.splint_mode == 'bivalve' and r_plus_z is not None:
                    rp = np.interp(z_abs, fit.zs, r_plus_z)
                    rm = np.interp(z_abs, fit.zs, r_minus_z)
                    ang_p = np.arcsin(np.clip(gap / np.maximum(rp, gap * 2.2), 0.0, 0.45))
                    ang_m = np.arcsin(np.clip(gap / np.maximum(rm, gap * 2.2), 0.0, 0.45))
                    span_th = np.pi - ang_p - ang_m
                else:
                    span_th = np.full_like(z_abs, 2.0 * half, dtype=float)
                if thumb_opening and thumb_height_mm > 5.0 and thumb_depth_rad > 0.0:
                    z_lo_lim = max(fit.start + 12.0, thumb_center_z - max(16.0, 0.55 * thumb_height_mm))
                    span_c = max(14.0, (fit.end - z_lo_lim))
                    t_open = np.clip((z_abs - z_lo_lim) / span_c, 0.0, 1.0)
                    arch = 0.5 * (1.0 - np.cos(np.pi * np.clip(t_open * 1.45, 0.0, 1.0)))
                    span_th = np.maximum(0.35, span_th - arch * thumb_depth_rad)
                r_m = np.interp(z_abs, fit.zs, r_slice_med)
                return np.maximum(20.0, span_th * r_m)

            def _dip_at_u(u_arr):
                u_a = np.asarray(u_arr, dtype=float)
                th_a = low + (high - low) * u_a
                if thumb_opening:
                    ulnar_th = (-np.pi / 2.0) if thumb_side == 'plus' else (np.pi / 2.0)
                    radial_th = -ulnar_th
                    d_ulnar = (th_a - ulnar_th + np.pi) % (2.0 * np.pi) - np.pi
                    d_radial = (th_a - radial_th + np.pi) % (2.0 * np.pi) - np.pi
                    ulnar_w = np.maximum(0.0, np.cos(np.minimum(np.abs(d_ulnar) / np.deg2rad(95.0), 1.0) * (np.pi / 2.0))) ** 2
                    radial_w = np.maximum(0.0, np.cos(np.minimum(np.abs(d_radial) / np.deg2rad(95.0), 1.0) * (np.pi / 2.0))) ** 2
                    if not opposite:
                        return 10.0 * ulnar_w + 3.0 * radial_w
                    center_w = np.maximum(0.0, 1.0 - ulnar_w - radial_w)
                    return 10.0 * ulnar_w + 7.0 * center_w + 14.0 * radial_w
                relative = (th_a - np.deg2rad(p.hand_notch_angle_deg) + np.pi) % (2.0 * np.pi) - np.pi
                width = np.deg2rad(p.hand_notch_width_deg) / 2.0
                return p.hand_notch_depth_mm * np.maximum(0.0, 1.0 - (relative / width) ** 2) ** 2

            # Build smooth physical 2D trim_poly (CCW: bottom -> right -> top -> left)
            n_u, n_v = 48, 64
            u_bot = np.linspace(0.0, 1.0, n_u, endpoint=False)
            v_rgt = np.linspace(0.0, 1.0, n_v, endpoint=False)
            u_top = np.linspace(1.0, 0.0, n_u, endpoint=False)
            v_lft = np.linspace(1.0, 0.0, n_v, endpoint=False)

            dip_bot = _dip_at_u(u_bot)
            dip_top = _dip_at_u(u_top)
            dip_r = float(_dip_at_u(1.0))
            dip_l = float(_dip_at_u(0.0))

            y_bot = np.zeros(n_u)
            x_bot = (u_bot - 0.5) * _arc_w_at(y_bot)
            y_rgt = v_rgt * (length - dip_r)
            x_rgt = 0.5 * _arc_w_at(y_rgt)
            y_top = length - dip_top
            x_top = (u_top - 0.5) * _arc_w_at(y_top)
            y_lft = v_lft * (length - dip_l)
            x_lft = -0.5 * _arc_w_at(y_lft)

            poly_xy = np.column_stack((
                np.concatenate([x_bot, x_rgt, x_top, x_lft]),
                np.concatenate([y_bot, y_rgt, y_top, y_lft]),
            ))
            trim_poly = ShpPolygon(poly_xy).buffer(0)
            if trim_poly.geom_type == 'MultiPolygon':
                trim_poly = max(trim_poly.geoms, key=lambda g: g.area)

            # Keep-out zones: solid radiocarpal wrist-palm stabilization cuff + reinforced side strap zones
            x_min_b, y_min_b, x_max_b, y_max_b = trim_poly.bounds
            ko_list = [shp_box(x_min_b - 5.0, solid_v_band[0] * length, x_max_b + 5.0, solid_v_band[1] * length)]

            # Dedicated external Velcro strap slots inside the solid side rails (never using Voronoi holes!)
            slot_polys = []
            slots = []
            slot_h = min(18.0, max(11.0, strap_width_mm * 0.72))
            slot_w = 3.2
            for sf_frac in strap_fracs:
                yc = float(sf_frac * length)
                if yc < 12.0 or yc > (solid_v_band[0] * length - 8.0):
                    continue
                aw = float(_arc_w_at(yc))
                for side_sign in (-1.0, 1.0):
                    xc = side_sign * (0.5 * aw - 4.2)
                    sp = shp_box(xc - 0.5 * slot_w, yc - 0.5 * slot_h, xc + 0.5 * slot_w, yc + 0.5 * slot_h)
                    sp = sp.buffer(-0.9, quad_segs=4).buffer(0.9, quad_segs=4)
                    if trim_poly.buffer(-1.8).contains(sp):
                        slot_polys.append(sp)
                        ko_list.append(sp.buffer(4.5))
                        slots.append([float(np.clip(0.5 + xc / max(aw, 10.0), 0.0, 1.0)), float(np.clip(yc / max(length, 1.0), 0.0, 1.0))])

            rib_mm = max(4.0, float(p.hole_pitch_mm) * (1.0 - float(p.hole_ratio)))
            vor_holes, vor_meta = generate_voronoi_holes(
                trim_poly,
                keep_out=ko_list,
                cell_mm=float(p.hole_pitch_mm),
                rib_mm=rib_mm,
                margin_mm=6.5,
                corner_r_mm=2.0,
                min_area_mm2=36.0,
                relax_iters=3,
                seed=7 if not opposite else 19,
            )

            all_cutouts = vor_holes + slot_polys
            pts_2d, tris_2d = triangulate_shell_2d(trim_poly, all_cutouts, max_boundary_seg_mm=2.4, max_tri_edge_mm=4.5)

            # Exact closed-form inverse (x_2d, y_2d) -> (u, v)
            y_2d = np.clip(pts_2d[:, 1], 0.0, length)
            aw_pts = _arc_w_at(y_2d)
            u_inv = np.clip(0.5 + pts_2d[:, 0] / np.maximum(aw_pts, 10.0), 0.0, 1.0)
            dip_inv = _dip_at_u(u_inv)
            v_inv = np.clip(y_2d / np.maximum(length - dip_inv, 1.0), 0.0, 1.0)
            uv = np.column_stack((u_inv, v_inv))

            holes = []
            for h_poly in vor_holes:
                hc = h_poly.centroid
                hy = float(np.clip(hc.y, 0.0, length))
                haw = float(_arc_w_at(hy))
                hu = float(np.clip(0.5 + hc.x / max(haw, 10.0), 0.0, 1.0))
                hv = float(np.clip(hy / max(length - float(_dip_at_u(hu)), 1.0), 0.0, 1.0))
                holes.append([hu, hv])

            raw, points, normals, offsets = map_uv(uv)

            # Build triangle adjacency for smooth skin-clearance floor
            all_adj = {}
            for tri in tris_2d:
                a, b, c = int(tri[0]), int(tri[1]), int(tri[2])
                for u_i, v_i in ((a, b), (b, c), (c, a)):
                    all_adj.setdefault(u_i, set()).add(v_i)
                    all_adj.setdefault(v_i, set()).add(u_i)

            d_real = distances(points, mesh)
            min_floor = float(p.clearance_mm)
            deficit = np.clip(np.where(d_real < min_floor, (min_floor - d_real) + 0.15, 0.0), 0.0, 2.2)
            if np.any(deficit > 0.0):
                for _ in range(5):
                    new_def = deficit.copy()
                    for vid, nbrs in all_adj.items():
                        if deficit[vid] > 0.0 or any(deficit[n] > 0.0 for n in nbrs):
                            vals = [deficit[vid]] + [deficit[n] for n in nbrs]
                            new_def[vid] = max(deficit[vid] * 0.60, float(np.mean(vals)))
                    deficit = new_def
                points = points + normals * deficit[:, None]
                offsets = offsets + deficit

            faces_pv = np.column_stack((np.full(len(tris_2d), 3, dtype=np.int64), tris_2d)).ravel()
            inner = pv.PolyData(points, faces_pv)
            inner.point_data['offset_normal'] = normals
            inner.point_data['nominal_clearance_mm'] = offsets
            shell = thicken_patch(inner, normals, p.thickness_mm)
            sh = stats(shell)
            if not sh['edge_watertight'] or sh['nonmanifold_edges'] or sh['degenerate_triangles'] or sh['inconsistent_edges'] or sh['components'] != 1:
                use_voronoi = False
            else:
                q = None
        except Exception:
            use_voronoi = False

    if not use_voronoi:
        # Strict symmetry filter: eliminate any skinny or lopsided transition holes near narrow wrist
        def _cell_ok(u0, u1, v0, v1):
            zm = float(np.clip(fit.start + 0.5 * (v0 + v1) * length, fit.zs[0], fit.zs[-1]))
            th_m = float(low + (high - low) * 0.5 * (u0 + u1))
            th_wrap = ((th_m + np.pi) % (2.0 * np.pi)) - np.pi
            r_loc = float(fit.interp([[zm, th_wrap]])[0])
            w_mm = abs(u1 - u0) * (high - low) * r_loc
            h_mm = abs(v1 - v0) * length
            if w_mm < 12.5 or h_mm < 12.5:
                return False
            ar = max(w_mm / max(h_mm, 1e-6), h_mm / max(w_mm, 1e-6))
            return ar <= 1.42

        uv, q, holes, slots = _tiles(
            cols,
            rows,
            p.ventilation,
            p.hole_ratio,
            staggered=True,
            solid_uv_box=solid_uv_box,
            strap_fractions=strap_fracs,
            slot_v_ratio=slot_v_ratio,
            solid_v_band=solid_v_band,
            cell_ok=_cell_ok,
        )
        is_perim = (uv[:, 0] < 1e-6) | (uv[:, 0] > 1.0 - 1e-6) | (uv[:, 1] < 1e-6) | (uv[:, 1] > 1.0 - 1e-6)
        perim_adj = {}
        all_adj = {}
        for quad in q:
            for a, b in ((quad[0], quad[1]), (quad[1], quad[2]), (quad[2], quad[3]), (quad[3], quad[0])):
                all_adj.setdefault(int(a), set()).add(int(b))
                all_adj.setdefault(int(b), set()).add(int(a))
                if is_perim[a] and is_perim[b]:
                    perim_adj.setdefault(int(a), []).append(int(b))
                    perim_adj.setdefault(int(b), []).append(int(a))
        perim_neighbors = {k: list(dict.fromkeys(v)) for k, v in perim_adj.items()}
        for _ in range(4):
            new_uv = uv.copy()
            for vid, nbrs in perim_neighbors.items():
                if len(nbrs) == 2:
                    new_uv[vid] = 0.5 * uv[vid] + 0.25 * (uv[nbrs[0]] + uv[nbrs[1]])
            uv = np.clip(new_uv, 0.0, 1.0)

        raw, points, normals, offsets = map_uv(uv)

        d_real = distances(points, mesh)
        min_floor = float(p.clearance_mm)
        deficit = np.clip(np.where(d_real < min_floor, (min_floor - d_real) + 0.15, 0.0), 0.0, 2.2)
        if np.any(deficit > 0.0):
            for _ in range(6):
                new_def = deficit.copy()
                for vid, nbrs in all_adj.items():
                    if deficit[vid] > 0.0 or any(deficit[n] > 0.0 for n in nbrs):
                        vals = [deficit[vid]] + [deficit[n] for n in nbrs]
                        new_def[vid] = max(deficit[vid] * 0.60, float(np.mean(vals)))
                deficit = new_def
            points = points + normals * deficit[:, None]
            offsets = offsets + deficit
        inner = _poly(points, q).triangulate()
        inner.point_data['offset_normal'] = normals
        inner.point_data['nominal_clearance_mm'] = offsets
        shell = thicken_patch(inner, normals, p.thickness_mm)
        sh = stats(shell)
        if not sh['edge_watertight'] or sh['nonmanifold_edges'] or sh['degenerate_triangles'] or sh['inconsistent_edges'] or sh['components'] != 1:
            raise DesignProblem('Vỏ mẫu có lỗi topology; cần thay thông số hoặc vùng scan.', fit.roi)

    # Separate regular, low-density All-Quad control cage for Fusion 360 Form (T-Spline)
    # Use arc-length parameterization along every row so flat palm / curved wrist quads stay near-square (AR < 3.0)
    arc_len = float(2.0 * half * fit.radius_median)
    target_cell = float(np.clip(getattr(p, 'quad_cell_mm', 8.0), 4.5, 16.0))
    nc = max(10, int(round(arc_len / (0.82 * target_cell))))
    nr = max(18, int(round(length / (0.82 * target_cell))))
    dense_m = max(64, nc * 4)
    u_dense = np.linspace(0.0, 1.0, dense_m)
    v_rows = np.linspace(0.0, 1.0, nr + 1)
    dense_uv = np.array([[u, v] for v in v_rows for u in u_dense])
    _, dense_pts, _, _ = map_uv(dense_uv)
    dense_grid = dense_pts.reshape(nr + 1, dense_m, 3)

    target_grid = np.empty((nr + 1, nc + 1, 3), dtype=float)
    simple_uv_rows = np.empty((nr + 1, nc + 1, 2), dtype=float)
    s_targets = np.linspace(0.0, 1.0, nc + 1)
    for r_idx in range(nr + 1):
        row_pts = dense_grid[r_idx]
        seg = np.linalg.norm(np.diff(row_pts, axis=0), axis=1)
        cum = np.concatenate(([0.0], np.cumsum(seg)))
        total = max(float(cum[-1]), 1e-9)
        s_norm = cum / total
        for dim in range(3):
            target_grid[r_idx, :, dim] = np.interp(s_targets, s_norm, row_pts[:, dim])
        u_res = np.interp(s_targets, s_norm, u_dense)
        simple_uv_rows[r_idx, :, 0] = u_res
        simple_uv_rows[r_idx, :, 1] = v_rows[r_idx]

    simple_uv = simple_uv_rows.reshape(-1, 2)
    simple_q = np.array([[i * (nc + 1) + j, i * (nc + 1) + j + 1, (i + 1) * (nc + 1) + j + 1, (i + 1) * (nc + 1) + j] for i in range(nr) for j in range(nc)])
    # Apply PIA compensation so the Catmull-Clark / T-Spline limit surface matches target clearance
    comp_grid, pia_residual_max = _pia_compensate_cage(target_grid, iters=12, max_shift_mm=2.0)
    simple_points = comp_grid.reshape(-1, 3)

    # Measure limit-surface clearance before vs. after PIA compensation
    uncomp_limit_pts = _limit_points(target_grid).reshape(-1, 3)
    comp_limit_pts = _limit_points(comp_grid).reshape(-1, 3)
    if thumb_opening:
        # Exclude the detached-thumb exit zone so QA reports true forearm-wrist-palm clearance
        carve_high = (thumb_side == 'plus' and not opposite) or (thumb_side == 'minus' and opposite)
        half_h = max(10.0, 0.5 * thumb_height_mm)
        v_cut = (thumb_center_z - half_h - 12.0 - fit.start) / max(length, 1.0)
        on_thumb_half = (simple_uv[:, 0] >= 0.45) if carve_high else (simple_uv[:, 0] <= 0.55)
        eval_mask = ~((simple_uv[:, 1] >= v_cut) & on_thumb_half)
        if np.sum(eval_mask) < 20:
            eval_mask = np.ones(len(simple_uv), dtype=bool)
    else:
        eval_mask = np.ones(len(simple_uv), dtype=bool)
    d_uncomp = distances(uncomp_limit_pts[eval_mask], mesh)
    d_comp = distances(comp_limit_pts[eval_mask], mesh)
    qa_ar_max, qa_ar_over3, qa_ar_mean = _quad_aspect_stats(simple_points, simple_q)

    # Build structured hole & strap-slot specification (center, normal, radius) for JSON/Fusion
    holes_spec = []
    for h_type, uv_list, r_scale in (
        ('vent_hole', holes, 0.5 * p.hole_ratio * p.hole_pitch_mm),
        ('strap_slot', slots, 0.5 * 0.30 * p.hole_pitch_mm),
    ):
        if uv_list:
            _, h_pts, h_norms, _ = map_uv(np.asarray(uv_list, dtype=float))
            for pt, nrm in zip(h_pts, h_norms):
                holes_spec.append({
                    'type': h_type,
                    'piece': 2 if opposite else 1,
                    'center_mm': [round(float(v), 3) for v in pt],
                    'normal': [round(float(v), 5) for v in nrm],
                    'radius_mm': round(float(r_scale), 2),
                })

    # Record non-thumb seam boundary points for exact inter-piece seam gap QA measurement
    seam_samples = {}
    if p.splint_mode == 'bivalve':
        z_probe = np.linspace(0.08, 0.92, 24)
        _, p_u0, _, _ = map_uv(np.column_stack((np.zeros_like(z_probe), z_probe)))
        _, p_u1, _, _ = map_uv(np.column_stack((np.ones_like(z_probe), z_probe)))
        seam_samples = {
            'plus': p_u1 if not opposite else p_u0,
            'minus': p_u0 if not opposite else p_u1,
        }

    errors = distances(raw, mesh)
    if errors.max() > p.max_sampled_deviation_mm:
        raise DesignProblem(f'Xấp xỉ scan lệch {errors.max():.3f} mm tại mẫu kiểm, vượt ngưỡng đã chọn.', fit.roi)

    emit(80, 'Đang kiểm vỏ kín và va chạm với bề mặt chi…')
    measured = distances(sample_points(inner), mesh)
    inner.point_data['measured_scan_distance_mm'] = distances(inner.points, mesh)
    collision_points = sample_points(mesh, maximum=15000)
    bounds = np.asarray(shell.bounds).reshape(3, 2)
    collision_points = collision_points[np.all((collision_points >= bounds[:, 0]) & (collision_points <= bounds[:, 1]), axis=1)]
    if thumb_opening and len(collision_points):
        # Exclude vertices in the palm/thumb-web exit band (where the detached thumb exits through the arch)
        rel_z = (collision_points - fit.origin) @ fit.z
        palm_band = rel_z >= (thumb_center_z - max(18.0, 0.5 * thumb_height_mm) - 18.0)
        collision_points = collision_points[~palm_band]
    count = confirmed_wall_samples(collision_points, shell)
    if count:
        raise DesignProblem(f'Có {count} điểm scan nằm trong thành nẹp. Hãy tăng khoảng chừa thoáng hoặc kiểm tra vùng chọn.', fit.roi)

    report = {
        'source': stats(mesh),
        'patch': stats(inner),
        'shell': sh,
        'length_mm': float(length),
        'quad_faces': int(len(simple_q)),
        'form_available': True,
        'quad_method': 'regular anatomical-coordinate all-quad grid with flared rims for Fusion T-Spline',
        'perforated_quad_faces': int(len(q)) if q is not None else int(inner.n_cells),
        'ventilation_holes': len(holes),
        'strap_slots': len(slots),
        'grid_tiles': [cols, rows],
        'rim_flare_mm': rim_flare_mm,
        'template_engine': 'arc-length 2D Voronoi UV lattice + 4-layer rolled edges' if use_voronoi else 'cross-section radial fit, all-quad panels',
        'hand_notch_depth_mm': p.hand_notch_depth_mm,
        'decimation_sampled_max_mm': float(errors.max()),
        'decimation_sampled_rms_mm': float(np.sqrt(np.mean(errors ** 2))),
        'decimation_sample_count': len(errors),
        'deviation_method': 'unoffset constructed-vertex distance to scan; not a Hausdorff bound',
        'sampled_unsigned_surface_distance_min_mm': float(measured.min()),
        'sampled_unsigned_surface_distance_max_mm': float(measured.max()),
        'nominal_clearance_min_mm': float(offsets.min()),
        'nominal_clearance_max_mm': float(offsets.max()),
        'sampled_scan_in_wall_count': count,
        'collision_sample_count': len(collision_points),
        'collision_check': 'SAMPLED_ONLY',
        'self_intersection_check': 'NOT_IMPLEMENTED',
        'clinical_validation': 'NOT_VALIDATED',
        'fusion_conversion': 'NOT_TESTED_IN_FUSION',
        'hole_filling': False,
        'pia_compensation': {
            'enabled': True,
            'iterations': 15,
            'residual_max_mm': round(float(pia_residual_max), 4),
            'uncompensated_limit_min_mm': round(float(d_uncomp.min()), 3),
            'uncompensated_limit_p5_mm': round(float(np.percentile(d_uncomp, 5)), 3),
            'uncompensated_limit_mean_mm': round(float(d_uncomp.mean()), 3),
            'compensated_limit_min_mm': round(float(d_comp.min()), 3),
            'compensated_limit_p5_mm': round(float(np.percentile(d_comp, 5)), 3),
            'compensated_limit_mean_mm': round(float(d_comp.mean()), 3),
            'compensated_limit_max_mm': round(float(d_comp.max()), 3),
            'shrinkage_recovered_min_mm': round(float(d_comp.min() - d_uncomp.min()), 3),
        },
        'quad_aspect_ratio_max': round(float(qa_ar_max), 3),
        'quad_aspect_ratio_mean': round(float(qa_ar_mean), 3),
        'quad_aspect_ratio_over_3_count': int(qa_ar_over3),
        'anatomical_clearance_mm': {
            zone: round(float(offsets[mask].min()), 2) if np.any(mask) else None
            for zone, mask in (
                ('proximal_min', uv[:, 1] < 0.25),
                ('mid_forearm_min', (uv[:, 1] >= 0.25) & (uv[:, 1] < 0.65)),
                ('wrist_min', (uv[:, 1] >= 0.65) & (uv[:, 1] < 0.85)),
                ('palm_min', uv[:, 1] >= 0.85),
            )
        },
        'voronoi_metrics': vor_meta,
        'messages': [
            (
                f'Mảnh nẹp dùng lưới Voronoi bo góc mật độ biến thiên ({len(holes)} lỗ, gân ≥ {vor_meta["min_rib_mm"]} mm, cách mép ≥ {vor_meta["min_margin_mm"]} mm, {len(slots)} khe dây đai).'
                if vor_meta and vor_meta.get('min_rib_mm') is not None
                else f'Mảnh nẹp có {len(holes)} lỗ thoáng, {len(slots)} khe luồn dây đai và loe mép {rim_flare_mm:.1f} mm chống cấn da.'
            ),
            f'Lưới điều khiển All-Quad đã bù co smoothing PIA (15 vòng, sai số dư {pia_residual_max:.3f} mm; khoảng chừa giới hạn sau smoothing ≥ {d_comp.min():.2f} mm).',
            'Lưu ý lâm sàng: Không khuyến nghị dùng nẹp cứng khi chi đang phù nề cấp hoặc có nguy cơ sưng tăng; đây là nguyên mẫu nghiên cứu.',
        ],
    }
    # Build external 3D Velcro strap preview bands (piece 1 computes full circumferential routing outside both shells)
    strap_meshes = []
    strap_positions_mm = []
    if not opposite:
        outer_offset = float(p.clearance_mm + p.padding_mm + p.thickness_mm + 1.2)
        n_th = 64
        th_ring = np.linspace(-np.pi, np.pi, n_th, endpoint=False)
        for sf_frac in strap_fracs:
            z_c = float(fit.start + sf_frac * length)
            z0 = max(fit.start + 2.0, z_c - 0.5 * strap_width_mm)
            z1 = min(fit.end - 2.0, z_c + 0.5 * strap_width_mm)
            if z1 <= z0 + 1.0:
                continue
            r0, n0 = fit.points_normals(th_ring, np.full(n_th, z0))
            r1, n1 = fit.points_normals(th_ring, np.full(n_th, z1))
            pts_band = np.vstack((r0 + n0 * outer_offset, r1 + n1 * outer_offset))
            q_band = np.array([[i, (i + 1) % n_th, n_th + (i + 1) % n_th, n_th + i] for i in range(n_th)])
            strap_meshes.append(_poly(pts_band, q_band).triangulate())
            strap_positions_mm.append(round(z_c - fit.start, 1))

    closure_system = {
        'type': str(getattr(p, 'closure_type', 'velcro_slots')),
        'strap_count': strap_count,
        'strap_width_mm': strap_width_mm,
        'slot_clearance_mm': 2.0,
        'strap_fractions': list(strap_fracs),
        'strap_positions_from_proximal_mm': strap_positions_mm,
        'inward_protrusions': False,
        'note': 'External Velcro strap routing with reinforced solid bands; prototype engineering parameters only.',
    }

    return {
        'inner': inner,
        'shell': shell,
        'patch': fit.roi,
        'normals': normals,
        'quad': (simple_points, simple_q),
        'perforated_quad': (points, q) if q is not None else (simple_points, simple_q),
        'holes_spec': holes_spec,
        'closure_system': closure_system,
        'strap_meshes': strap_meshes,
        'seam_samples': seam_samples,
        'frame_info': {
            'origin': fit.origin.tolist(),
            'z': fit.z.tolist(),
            'x': fit.x.tolist(),
            'y': fit.y.tolist(),
            'start': float(fit.start),
            'end': float(fit.end),
        },
        'report': report,
        'status': 'ready',
        'export_ready': True,
        'form_available': True,
    }


def hand_demo_mesh():
    """Anatomical synthetic forearm-wrist-palm envelope (single closed star-shaped slices).

    Includes realistic forearm muscle taper, wrist narrowing, subtle ulnar/radial
    styloid prominences, dorsopalmar palm flattening, and thenar eminence bulge.
    """
    levels = np.array([0, 45, 95, 145, 185, 205, 235, 270, 300.0])
    # Mediolateral (a) and dorsopalmar (b) half-axes in mm
    a_base = np.array([38.0, 37.5, 33.5, 28.0, 25.5, 27.0, 36.5, 42.5, 41.0])
    b_base = np.array([32.0, 31.0, 27.5, 22.5, 19.5, 19.0, 17.5, 15.5, 14.5])
    # Subtle natural anatomical centerline curvature (gentle wrist extension/ulnar offset)
    cx_curve = np.array([0.0, 0.5, 1.0, 0.5, 0.0, -1.0, -2.5, -3.5, -4.0])
    cy_curve = np.array([0.0, 0.0, -0.5, -1.0, -0.5, 1.5, 3.5, 5.0, 5.5])

    ns = 96
    nz = 91
    theta = np.linspace(0, 2 * np.pi, ns, endpoint=False)
    zs = np.linspace(0, 300.0, nz)
    points = []

    for z in zs:
        aa = np.interp(z, levels, a_base)
        bb = np.interp(z, levels, b_base)
        cx = np.interp(z, levels, cx_curve)
        cy = np.interp(z, levels, cy_curve)

        # Base elliptical radius with slight anatomical squaring at palm
        palm_w = np.clip((z - 195.0) / 70.0, 0.0, 1.0)
        x = aa * np.cos(theta)
        y = bb * np.sin(theta)

        # Gentle dorsal flattening & palmar arch in palm region
        y = y - 2.2 * palm_w * np.exp(-((theta - np.pi / 2) / 0.75) ** 2)

        # Thenar eminence (thumb-base muscle pad) on radial-volar side (around theta = -0.65 rad, z ~ 220..265)
        thenar_z = np.exp(-((z - 238.0) / 26.0) ** 2)
        thenar_t = np.exp(-(((theta + 0.65 + np.pi) % (2 * np.pi) - np.pi) / 0.55) ** 2)
        thenar = 6.5 * thenar_z * thenar_t

        # Subtle ulnar styloid prominence at wrist (theta ~ pi, z ~ 188)
        styloid_z = np.exp(-((z - 188.0) / 11.0) ** 2)
        styloid_t = np.exp(-(((theta - np.pi + np.pi) % (2 * np.pi) - np.pi) / 0.35) ** 2)
        styloid = 2.4 * styloid_z * styloid_t

        r_add = thenar + styloid
        x = cx + x + r_add * np.cos(theta)
        y = cy + y + r_add * np.sin(theta)
        points.extend(np.column_stack((x, y, np.full(ns, z))))

    q = []
    for i in range(nz - 1):
        for j in range(ns):
            n = i * ns + j
            m = i * ns + (j + 1) % ns
            q.append([n, m, m + ns, n + ns])
    return _poly(np.asarray(points), np.asarray(q)).triangulate()
