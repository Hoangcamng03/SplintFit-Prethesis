"""SplintFit Studio Desktop v3.0 — Native Windows Application (PyQt6 + PyVistaQt).

Features:
- 5-step clinical Wizard with 1 consistent primary CTA per step
- Auto Safe-Zone detection + 3 live 3D sliders (zero placement errors)
- 4 clinical preset card groups for doctors + collapsible advanced panel for technicians
- 2-piece staggered honeycomb splint with flared rims + live Explode & Quad wireframe view
- Clean 5-file Fusion 360 Form (All-Quad OBJ + mm scan reference) export with native Windows folder picker
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("QT_API", "pyqt6")

ROOT_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT_DIR / "engine"
EXPORTS_DIR = ROOT_DIR / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402
from PyQt6.QtCore import QSettings, Qt  # noqa: E402
from PyQt6.QtGui import QIcon  # noqa: E402
from PyQt6.QtWidgets import (  # noqa: E402
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSplitter,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)
from pyvistaqt import QtInteractor  # noqa: E402

from cast_template import hand_demo_mesh  # noqa: E402
from desktop.theme import STUDIO_QSS  # noqa: E402
from geometry import (  # noqa: E402
    DesignProblem,
    Parameters,
    apply_canonical_holes,
    apply_canonical_mesh,
    apply_canonical_points,
    build as engine_build,
    canonical_frame_transform,
    demo_mesh,
    display_mesh,
    export_bundle,
    prepare_scan,
    read_mesh,
    stats as mesh_stats,
    suggested_points,
    write_obj,
)

CLINICAL_PRESETS = {
    "fit": {
        "swollen": {"clearance": 2.5, "padding": 1.0},
        "standard": {"clearance": 1.5, "padding": 0.5},
        "snug": {"clearance": 1.3, "padding": 0.0},
    },
    "rigidity": {
        "light": {"thickness": 3.0},
        "medium": {"thickness": 3.5},
        "rigid": {"thickness": 4.0},
    },
    "vent": {
        "open": {"ventilation": True, "hole_pitch": 31.0, "hole_ratio": 0.54},
        "honeycomb": {"ventilation": True, "hole_pitch": 25.0, "hole_ratio": 0.48},
        "moderate": {"ventilation": True, "hole_pitch": 20.0, "hole_ratio": 0.38},
        "solid": {"ventilation": False, "hole_pitch": 25.0, "hole_ratio": 0.48},
    },
    "notch": {
        "wide": {"depth": 22.0},
        "mild": {"depth": 14.0},
        "straight": {"depth": 0.0},
    },
}

PRIMARY_BTN_LABELS = {
    0: "Tiếp tục chọn vùng →",
    1: "Tiếp tục thiết kế →",
    2: "Tạo mô hình nẹp 3D",
    3: "Sang bước xuất file →",
    4: "Xuất file in 3D && Fusion 360",
}


def _sanitize_name(value: str, default: str = "CASE-001") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", (value or "").strip()).strip("_")
    return cleaned[:48] or default


def _quad_polydata(points: np.ndarray, quads: np.ndarray) -> pv.PolyData:
    faces = np.column_stack((np.full(len(quads), 4, dtype=np.int64), quads)).ravel()
    return pv.PolyData(np.array(points, dtype=float, copy=True), faces)


def _ring_polydata(center: np.ndarray, axis_z: np.ndarray, radius: float, n: int = 48) -> pv.PolyData:
    z = axis_z / np.linalg.norm(axis_z)
    helper = np.array([1.0, 0.0, 0.0]) if abs(z[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
    u = np.cross(z, helper)
    u /= np.linalg.norm(u)
    v = np.cross(z, u)
    angles = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    pts = center[None, :] + radius * (np.cos(angles)[:, None] * u[None, :] + np.sin(angles)[:, None] * v[None, :])
    lines = np.hstack(([n + 1], np.arange(n), [0]))
    return pv.PolyData(pts, lines=lines)


def _make_card(title: str | None = None) -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setProperty("class", "card")
    lay = QVBoxLayout(frame)
    lay.setContentsMargins(13, 12, 13, 12)
    lay.setSpacing(8)
    if title:
        lbl = QLabel(title)
        lbl.setProperty("class", "cardTitle")
        lbl.setWordWrap(True)
        lay.addWidget(lbl)
    return frame, lay


def _make_stat_box(label_text: str, value_text: str = "—") -> tuple[QFrame, QLabel]:
    box = QFrame()
    box.setProperty("class", "statBox")
    lay = QVBoxLayout(box)
    lay.setContentsMargins(9, 7, 9, 7)
    lay.setSpacing(2)
    k = QLabel(label_text)
    k.setProperty("class", "muted")
    v = QLabel(value_text)
    v.setStyleSheet("font-size: 14px; font-weight: 700; background: transparent;")
    lay.addWidget(k)
    lay.addWidget(v)
    return box, v


class SplintFitStudioWindow(QMainWindow):
    def __init__(self, offscreen: bool = False):
        super().__init__()
        self.offscreen = offscreen
        self.settings = QSettings("SplintFit", "SplintFitStudioDesktop")
        self.setWindowTitle("SplintFit Studio — Nguyên mẫu thiết kế nẹp 3D cá thể hóa (Desktop v6.0)")
        icon_path = Path(__file__).resolve().parent / "splintfit_3d.ico"
        if icon_path.is_file():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1380, 860)
        self.setMinimumSize(1060, 680)

        # Core state
        self.scan_data: dict | None = None
        self.active_mesh: pv.PolyData | None = None
        self.active_display: pv.PolyData | None = None
        self.active_boundaries: pv.PolyData | None = None
        self.source_name: str = ""
        self.safe_frame: dict | None = None
        self.landmarks: dict[str, list[float] | None] = {"proximal": None, "distal": None, "side": None}
        self.build_result: dict | None = None
        self.last_params: Parameters | None = None
        self.last_export_dir: Path | None = None
        self.current_step: int = 0
        self._syncing_sliders = False

        # Build UI
        self._build_ui()
        self.setStyleSheet(STUDIO_QSS)
        self._go_to_step(0)

    # ==================== UI Construction ====================
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_lay = QVBoxLayout(root)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        main_lay.addWidget(self._build_topbar())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_viewport_panel())
        splitter.addWidget(self._build_wizard_panel())
        splitter.setSizes([880, 460])
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        main_lay.addWidget(splitter, 1)

    def _build_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("topbar")
        bar.setFixedHeight(60)
        h = QHBoxLayout(bar)
        h.setContentsMargins(16, 8, 16, 8)
        h.setSpacing(10)

        logo = QLabel("SF")
        logo.setObjectName("brandLogo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h.addWidget(logo)

        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        row1 = QHBoxLayout()
        row1.setSpacing(6)
        t = QLabel("SplintFit Studio")
        t.setObjectName("brandTitle")
        b = QLabel("Desktop v6.0 • Organic Surface Engine")
        b.setObjectName("badgePill")
        row1.addWidget(t)
        row1.addWidget(b)
        row1.addStretch()
        sub = QLabel("Nguyên mẫu nghiên cứu nẹp 3D cá thể hóa (Chống chỉ định phù nề cấp • Chưa kiểm chứng lâm sàng)")
        sub.setObjectName("brandSub")
        title_col.addLayout(row1)
        title_col.addWidget(sub)
        h.addLayout(title_col)

        h.addStretch(1)

        self.step_buttons: list[QPushButton] = []
        step_titles = ["1. Nạp Scan", "2. Chọn Vùng", "3. Thiết Kế", "4. Kiểm Tra", "5. Xuất Fusion 360"]
        for idx, text in enumerate(step_titles):
            btn = QPushButton(text)
            btn.setProperty("class", "stepPill")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked=False, i=idx: self._go_to_step(i))
            self.step_buttons.append(btn)
            h.addWidget(btn)

        h.addStretch(1)

        self.case_id_input = QLineEdit("CASE-001")
        self.case_id_input.setFixedWidth(100)
        self.case_id_input.setToolTip("Mã ca thiết kế")
        self.hand_side_combo = QComboBox()
        self.hand_side_combo.addItems(["Tay trái", "Tay phải"])
        self.hand_side_combo.setFixedWidth(96)
        h.addWidget(self.case_id_input)
        h.addWidget(self.hand_side_combo)
        return bar

    def _build_viewport_panel(self) -> QWidget:
        wrap = QWidget()
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(12, 10, 8, 10)
        lay.setSpacing(8)

        # Top viewport toolbar
        top_bar = QFrame()
        top_bar.setObjectName("viewportToolbar")
        th = QHBoxLayout(top_bar)
        th.setContentsMargins(10, 6, 10, 6)
        self.scene_badge = QLabel("Chưa nạp dữ liệu quét — Mở mẫu thử hoặc chọn file STL/OBJ/PLY ở Bước 1")
        self.scene_badge.setStyleSheet("font-weight: 600; font-size: 12px; background: transparent;")
        th.addWidget(self.scene_badge, 1)
        for text, view in [("Vừa khung", "fit"), ("Mặt trước", "front"), ("Mặt bên", "side"), ("Dọc trục", "top")]:
            b = QPushButton(text)
            b.setStyleSheet("padding: 4px 10px; font-size: 12px;")
            b.clicked.connect(lambda _c=False, v=view: self._set_camera(v))
            th.addWidget(b)
        lay.addWidget(top_bar)

        # 3D Plotter
        if self.offscreen:
            self.plotter = pv.Plotter(off_screen=True)
            placeholder = QLabel("3D Viewport (Offscreen Test Mode)")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("background-color: #EEF2F6; border: 1px solid #CBD5E1; border-radius: 10px; color: #64748B;")
            lay.addWidget(placeholder, 1)
        else:
            self.plotter = QtInteractor(wrap)
            self.plotter.set_background("#E8EEF5", top="#F8FAFC")
            try:
                self.plotter.enable_depth_peeling(4)
            except Exception:
                pass
            self.plotter.add_axes()
            lay.addWidget(self.plotter.interactor, 1)

        # Bottom layer & explode toolbar
        layer_bar = QFrame()
        layer_bar.setObjectName("layerBar")
        lh = QHBoxLayout(layer_bar)
        lh.setContentsMargins(10, 7, 10, 7)
        lh.setSpacing(9)

        self.chk_scan = QCheckBox("Chi quét")
        self.chk_scan.setChecked(True)
        self.chk_boundaries = QCheckBox("Biên hở")
        self.chk_boundaries.setChecked(True)
        self.chk_shell = QCheckBox("Vỏ nẹp")
        self.chk_shell.setChecked(True)
        self.chk_xray = QCheckBox("Vỏ mờ")
        self.chk_xray.setChecked(False)
        self.chk_xray.setToolTip("Làm mờ vỏ nẹp (X-Ray) để soi trực tiếp khoảng hở với da tay bên trong.")
        self.chk_straps = QCheckBox("Dây đai")
        self.chk_straps.setChecked(False)
        self.chk_quad = QCheckBox("Lưới Quad")
        self.chk_heatmap = QCheckBox("Mặt trong")

        for chk in (self.chk_scan, self.chk_boundaries, self.chk_shell, self.chk_xray, self.chk_straps, self.chk_quad, self.chk_heatmap):
            chk.toggled.connect(self._render_scene)
            lh.addWidget(chk)

        lh.addWidget(QLabel("Mờ chi:"))
        self.sl_opacity = QSlider(Qt.Orientation.Horizontal)
        self.sl_opacity.setRange(15, 100)
        self.sl_opacity.setValue(100)
        self.sl_opacity.setToolTip("Mặc định 100% đặc (Z-buffer chính xác): nếu nẹp phạm vào thịt tay sẽ thấy mảng da lồi thẳng qua vỏ nẹp.")
        self.sl_opacity.setFixedWidth(70)
        self.sl_opacity.valueChanged.connect(self._render_scene)
        lh.addWidget(self.sl_opacity)

        lh.addWidget(QLabel("Tách:"))
        self.sl_explode = QSlider(Qt.Orientation.Horizontal)
        self.sl_explode.setRange(0, 45)
        self.sl_explode.setValue(0)
        self.sl_explode.setFixedWidth(78)
        self.sl_explode.valueChanged.connect(self._render_scene)
        lh.addWidget(self.sl_explode)
        lh.addStretch()

        lay.addWidget(layer_bar)
        return wrap

    def _build_wizard_panel(self) -> QWidget:
        panel = QWidget()
        panel.setObjectName("wizardPanel")
        panel.setMinimumWidth(400)
        panel.setMaximumWidth(480)
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Inline status banner (never overlaps headings)
        self.status_banner = QLabel("")
        self.status_banner.setProperty("class", "statusBanner")
        self.status_banner.setWordWrap(True)
        self.status_banner.hide()
        banner_wrap = QWidget()
        banner_wrap.setStyleSheet("background: #FFFFFF;")
        bw = QVBoxLayout(banner_wrap)
        bw.setContentsMargins(16, 10, 16, 0)
        bw.addWidget(self.status_banner)
        lay.addWidget(banner_wrap)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(4)
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.hide()
        lay.addWidget(self.progress)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._scroll_wrap(self._build_step1()))
        self.stack.addWidget(self._scroll_wrap(self._build_step2()))
        self.stack.addWidget(self._scroll_wrap(self._build_step3()))
        self.stack.addWidget(self._scroll_wrap(self._build_step4()))
        self.stack.addWidget(self._scroll_wrap(self._build_step5()))
        lay.addWidget(self.stack, 1)

        # Consistent single-primary-action footer
        footer = QWidget()
        footer.setObjectName("drawerFooter")
        fh = QHBoxLayout(footer)
        fh.setContentsMargins(16, 10, 16, 10)
        self.btn_prev = QPushButton("← Quay lại")
        self.btn_prev.clicked.connect(lambda: self._go_to_step(self.current_step - 1))
        self.btn_primary = QPushButton(PRIMARY_BTN_LABELS[0])
        self.btn_primary.setObjectName("primaryBtn")
        self.btn_primary.clicked.connect(self._on_primary_action)
        fh.addWidget(self.btn_prev)
        fh.addStretch()
        fh.addWidget(self.btn_primary)
        lay.addWidget(footer)
        return panel

    def _scroll_wrap(self, widget: QWidget) -> QScrollArea:
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        widget.setMinimumWidth(0)
        sc.setWidget(widget)
        return sc

    def _step_header(self, lay: QVBoxLayout, tag: str, title: str, desc: str):
        t1 = QLabel(tag)
        t1.setProperty("class", "stepTag")
        t2 = QLabel(title)
        t2.setProperty("class", "stepTitle")
        t2.setWordWrap(True)
        t3 = QLabel(desc)
        t3.setProperty("class", "muted")
        t3.setWordWrap(True)
        lay.addWidget(t1)
        lay.addWidget(t2)
        lay.addWidget(t3)

    # ---------- Step 1: Load Scan ----------
    def _build_step1(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: #FFFFFF;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(16, 14, 16, 20)
        lay.setSpacing(10)
        self._step_header(
            lay,
            "BƯỚC 1 / 5",
            "Nạp file quét 3D cánh tay",
            "Hệ thống giữ nguyên bề mặt da thực tế, không tự vá lỗ (No Hole Filling) để đảm bảo an toàn giải phẫu.",
        )

        c1, l1 = _make_card("Mở file quét từ máy tính (KIRI Engine)")
        u_row = QHBoxLayout()
        u_row.addWidget(QLabel("Đơn vị file:"))
        self.unit_combo = QComboBox()
        self.unit_combo.addItem("Milimét (mm) — Mặc định", 1.0)
        self.unit_combo.addItem("Xentimét (cm) — Tự đổi ×10", 10.0)
        self.unit_combo.addItem("Mét (m) — Tự đổi ×1000", 1000.0)
        u_row.addWidget(self.unit_combo, 1)
        l1.addLayout(u_row)

        btn_open = QPushButton("📂 Chọn file .STL / .OBJ / .PLY trên máy…")
        btn_open.setProperty("class", "secondaryBtn")
        btn_open.clicked.connect(self._browse_scan_file)
        l1.addWidget(btn_open)

        self.chk_auto_build = QCheckBox("Tự động xác định 3 mốc & dựng sẵn nẹp 2 mảnh ngay khi nạp file")
        self.chk_auto_build.setChecked(True)
        l1.addWidget(self.chk_auto_build)
        lay.addWidget(c1)

        c2, l2 = _make_card("Hoặc dùng mẫu giải phẫu có sẵn (Thử nhanh)")
        hint = QLabel("Mô hình cẳng tay–cổ tay–bàn tay chuẩn (có thắt cổ tay, gò cái và mỏm trâm trụ).")
        hint.setProperty("class", "muted")
        hint.setWordWrap(True)
        l2.addWidget(hint)
        b_row = QHBoxLayout()
        b_hand = QPushButton("Mẫu cẳng tay – bàn tay")
        b_hand.setProperty("class", "secondaryBtn")
        b_hand.clicked.connect(lambda: self.load_demo("hand_forearm"))
        b_arm = QPushButton("Mẫu cẳng tay cơ bản")
        b_arm.clicked.connect(lambda: self.load_demo("simple_forearm"))
        b_row.addWidget(b_hand)
        b_row.addWidget(b_arm)
        l2.addLayout(b_row)
        lay.addWidget(c2)

        self.scan_summary_card, l3 = _make_card("Trạng thái bề mặt quét")
        grid = QGridLayout()
        grid.setSpacing(8)
        b1, self.st_tris = _make_stat_box("Độ chi tiết lưới")
        b2, self.st_span = _make_stat_box("Chiều dài mẫu")
        b3, self.st_bounds = _make_stat_box("Cạnh biên hở")
        b4, self.st_pieces = _make_stat_box("Số khối bề mặt")
        grid.addWidget(b1, 0, 0)
        grid.addWidget(b2, 0, 1)
        grid.addWidget(b3, 1, 0)
        grid.addWidget(b4, 1, 1)
        l3.addLayout(grid)

        self.piece_combo_label = QLabel("Chọn phần cánh tay chính (bỏ mảnh rác):")
        self.piece_combo_label.setProperty("class", "muted")
        self.piece_combo = QComboBox()
        self.piece_combo.currentIndexChanged.connect(self._on_piece_selected)
        self.piece_combo_label.hide()
        self.piece_combo.hide()
        l3.addWidget(self.piece_combo_label)
        l3.addWidget(self.piece_combo)

        self.scan_summary_card.hide()
        lay.addWidget(self.scan_summary_card)
        lay.addStretch()
        return page

    # ---------- Step 2: Safe-Zone Auto-Detection + 3 Live Sliders ----------
    def _build_step2(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: #FFFFFF;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(16, 14, 16, 20)
        lay.setSpacing(10)
        self._step_header(
            lay,
            "BƯỚC 2 / 5",
            "Xác nhận vùng thiết kế đề xuất",
            "Hệ thống đề xuất mốc đầu gần (khuỷu), mốc cổ tay và đầu xa (bàn tay). Bạn có thể kéo 3 thanh trượt để chỉnh trực tiếp trên 3D.",
        )

        c1, l1 = _make_card("Chỉnh trực tiếp trên mô hình 3D")
        self.safe_zone_pill = QLabel("✓ Vùng thiết kế đề xuất: —")
        self.safe_zone_pill.setProperty("class", "metricPill")
        l1.addWidget(self.safe_zone_pill)

        # v4.0 Wrist-Hand + Thumb Opening toggle
        self.chk_thumb_mode = QCheckBox("Bọc qua lòng bàn tay (tự mở lỗ xỏ ngón cái)")
        self.chk_thumb_mode.toggled.connect(self._on_thumb_mode_toggled)
        l1.addWidget(self.chk_thumb_mode)

        self.thumb_side_wrap = QWidget()
        self.thumb_side_wrap.setStyleSheet("background: transparent;")
        ts_col = QVBoxLayout(self.thumb_side_wrap)
        ts_col.setContentsMargins(0, 0, 0, 4)
        ts_col.setSpacing(6)

        # Keep cmb_thumb_side synced for tests/advanced users, plus intuitive 1-click flip button
        self.cmb_thumb_side = QComboBox()
        self.cmb_thumb_side.addItem("Cạnh phải (+90°)", "plus")
        self.cmb_thumb_side.addItem("Cạnh trái (-90°)", "minus")
        self.cmb_thumb_side.hide()

        ts_row0 = QHBoxLayout()
        ts_row0.addWidget(QLabel("Hình thái lâm sàng:"))
        self.cmb_morphology = QComboBox()
        self.cmb_morphology.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_morphology.setMinimumContentsLength(16)
        self.cmb_morphology.addItem("1. Vòng mở ngón cái (Open-Thumb Loop)", "open_thumb_loop")
        self.cmb_morphology.addItem("2. Khoét chữ U tự do (Thumb-Free U)", "thumb_free_u")
        self.cmb_morphology.addItem("3. Ôm cố định ngón cái (Thumb Spica)", "thumb_spica")
        self.cmb_morphology.addItem("4. Cẳng tay – cổ tay (Forearm Cuff)", "forearm_cuff")
        self.cmb_morphology.currentIndexChanged.connect(self._on_morphology_changed)
        ts_row0.addWidget(self.cmb_morphology, 1)
        ts_col.addLayout(ts_row0)

        ts_row1 = QHBoxLayout()
        ts_row1.addWidget(QLabel("Cỡ lỗ xỏ ngón cái:"))
        for label, h_val, deg_val in [("Nhỏ", 26.0, 14.0), ("Vừa", 30.0, 18.0), ("Rộng", 36.0, 24.0)]:
            b_sz = QPushButton(label)
            b_sz.setStyleSheet("padding: 3px 10px; font-size: 11.5px;")
            b_sz.clicked.connect(lambda _c=False, hv=h_val, dv=deg_val: self._quick_thumb_size(hv, dv))
            ts_row1.addWidget(b_sz)
        ts_row1.addStretch()
        ts_col.addLayout(ts_row1)

        ts_row2 = QHBoxLayout()
        ts_row2.addWidget(QLabel("Dịch lỗ ngón cái (từ đầu bàn tay):"))
        self.sp_thumb_dist_quick = self._dspin(12.0, 75.0, 36.0, 2.0, " mm")
        self.sp_thumb_dist_quick.setToolTip("Khoảng cách từ mép đầu bàn tay đến tâm lỗ xỏ ngón cái (tăng để dịch về phía cổ tay).")
        self.sp_thumb_dist_quick.valueChanged.connect(self._sync_thumb_dist_quick)
        ts_row2.addWidget(self.sp_thumb_dist_quick)
        ts_col.addLayout(ts_row2)

        btn_flip_thumb = QPushButton("⇄ Đổi bên lỗ ngón cái (bấm nếu bị ngược phía)")
        btn_flip_thumb.setStyleSheet("padding: 4px 10px; font-size: 11.5px;")
        btn_flip_thumb.clicked.connect(self._flip_thumb_side)
        ts_col.addWidget(btn_flip_thumb)

        self.thumb_side_wrap.hide()
        l1.addWidget(self.thumb_side_wrap)

        # Slider 1: Proximal
        h1 = QHBoxLayout()
        h1.addWidget(QLabel("1. Đầu phía khuỷu tay (Vòng xanh)"))
        self.lbl_prox_val = QLabel("+0 mm")
        self.lbl_prox_val.setStyleSheet("color: #0F766E; font-weight: 700; background: transparent;")
        h1.addStretch()
        h1.addWidget(self.lbl_prox_val)
        l1.addLayout(h1)
        self.sl_prox = QSlider(Qt.Orientation.Horizontal)
        self.sl_prox.setRange(0, 100)
        self.sl_prox.valueChanged.connect(lambda: self._sync_landmarks_from_sliders("prox"))
        l1.addWidget(self.sl_prox)

        # Slider 2: Distal
        h2 = QHBoxLayout()
        h2.addWidget(QLabel("2. Đầu phía bàn tay (Vòng cam)"))
        self.lbl_dist_val = QLabel("100 mm")
        self.lbl_dist_val.setStyleSheet("color: #0F766E; font-weight: 700; background: transparent;")
        h2.addStretch()
        h2.addWidget(self.lbl_dist_val)
        l1.addLayout(h2)
        self.sl_dist = QSlider(Qt.Orientation.Horizontal)
        self.sl_dist.setRange(30, 200)
        self.sl_dist.valueChanged.connect(lambda: self._sync_landmarks_from_sliders("dist"))
        l1.addWidget(self.sl_dist)

        # Slider 3: Seam angle
        h3 = QHBoxLayout()
        h3.addWidget(QLabel("3. Xoay hướng tách 2 mảnh (Chấm tím)"))
        self.lbl_ang_val = QLabel("0°")
        self.lbl_ang_val.setStyleSheet("color: #0F766E; font-weight: 700; background: transparent;")
        h3.addStretch()
        h3.addWidget(self.lbl_ang_val)
        l1.addLayout(h3)
        self.sl_ang = QSlider(Qt.Orientation.Horizontal)
        self.sl_ang.setRange(0, 180)
        self.sl_ang.setSingleStep(5)
        self.sl_ang.valueChanged.connect(lambda: self._sync_landmarks_from_sliders("ang"))
        l1.addWidget(self.sl_ang)

        self.span_live_pill = QLabel("Chiều dài nẹp đang chọn: —")
        self.span_live_pill.setProperty("class", "metricPill")
        l1.addWidget(self.span_live_pill)

        btn_reset = QPushButton("↺ Đặt lại hình dáng mặc định tối ưu")
        btn_reset.clicked.connect(lambda: (self._reset_safe_sliders(), self.run_build(stay_on_step=True)))
        btn_rebuild_here = QPushButton("Cập nhật lại nẹp 3D theo vị trí vừa chỉnh")
        btn_rebuild_here.setProperty("class", "secondaryBtn")
        btn_rebuild_here.clicked.connect(lambda: self.run_build(stay_on_step=True))
        l1.addWidget(btn_rebuild_here)
        l1.addWidget(btn_reset)
        lay.addWidget(c1)
        lay.addStretch()
        return page

    # ---------- Step 3: Clinical Presets + Advanced Accordion ----------
    def _build_step3(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: #FFFFFF;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(16, 14, 16, 20)
        lay.setSpacing(10)
        self._step_header(
            lay,
            "BƯỚC 3 / 5",
            "Thiết lập thông số hình học (Nghiên cứu)",
            "Các mức cài sẵn là thông số hình học thử nghiệm (chưa phải chỉ định điều trị lâm sàng).",
        )

        self.preset_groups: dict[str, QButtonGroup] = {}
        self._add_preset_card(
            lay,
            "0. Kiểu nẹp (1 mảnh hay 2 mảnh)",
            "mode",
            [("bivalve", "Nẹp 2 mảnh úp vào nhau\nDễ đeo tháo bằng dây dán"), ("single", "Nẹp 1 mảnh máng hở\nĐặt tay vào 1 máng")],
            "bivalve",
            subtitle="Nẹp 2 mảnh dễ tháo lắp và ôm đều hai mặt; nẹp 1 mảnh nhẹ hơn.",
        )
        c_seam, l_seam = _make_card("Kiểu đường ghép 2 mảnh (Chống trượt dọc trục)")
        self.cmb_seam_style = QComboBox()
        self.cmb_seam_style.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_seam_style.setMinimumContentsLength(16)
        self.cmb_seam_style.addItem("Đường ghép lượn sóng chống trượt (Sinusoidal Anti-Shear)", "wavy")
        self.cmb_seam_style.addItem("Đường ghép thẳng truyền thống (Straight Seam)", "straight")
        l_seam.addWidget(self.cmb_seam_style)
        s_hint = QLabel("Đường ghép lượn sóng giúp 2 mảnh khớp chống trượt dọc khi buộc dây, kết hợp đáy khuỷu phẳng in đứng FDM.")
        s_hint.setProperty("class", "muted")
        s_hint.setWordWrap(True)
        l_seam.addWidget(s_hint)
        lay.addWidget(c_seam)
        self._add_preset_card(
            lay,
            "1. Độ rộng bên trong nẹp (khe hở với da)",
            "fit",
            [("swollen", "Rộng (3,5 mm)\nLót mút dày"), ("standard", "Vừa (2,0 mm)\nLót vải mỏng"), ("snug", "Ôm sát (1,3 mm)\nKhông lót mút")],
            "standard",
            subtitle="Khoảng trống giữa da tay và mặt trong vỏ nhựa (càng lớn đeo càng rộng).",
        )
        self._add_preset_card(
            lay,
            "2. Độ dày vỏ nhựa (theo chuẩn in 3D nẹp cổ tay 3,0–4,0 mm)",
            "rigidity",
            [("light", "Nhẹ (tối thiểu)\nDày 3,0 mm"), ("medium", "Tiêu chuẩn\nDày 3,5 mm"), ("rigid", "Tăng cứng\nDày 4,0 mm")],
            "medium",
            subtitle="Khuyến nghị in FDM (PLA/PETG) từ 3,0–4,0 mm để đủ cứng cố định và không vỡ lớp quanh lỗ thoáng.",
        )
        self._add_preset_card(
            lay,
            "3. Độ thưa/khít của lưới thoáng khí (vỏ in 3D)",
            "vent",
            [
                ("open", "Thưa / Lỗ lớn\nThoáng nhất (31 mm)"),
                ("honeycomb", "Tiêu chuẩn\nCân bằng (25 mm)"),
                ("moderate", "Khít / Lỗ nhỏ\nChắc hơn (20 mm)"),
                ("solid", "Vỏ kín\nKhông đục lỗ"),
            ],
            "honeycomb",
            subtitle="Chọn độ thưa/rộng của lưới lỗ oval hữu cơ trên vỏ in 3D (có thể tinh chỉnh số mm trong phần Nâng cao).",
        )
        c_quad, l_quad = _make_card("Độ thưa/mịn lưới Quad cho Fusion 360 (.obj)")
        self.cmb_quad_density = QComboBox()
        self.cmb_quad_density.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cmb_quad_density.setMinimumContentsLength(16)
        self.cmb_quad_density.addItem("Lưới thưa (ô ~12 mm) — Ít ô nhất, kéo Edit Form rất mượt", 12.0)
        self.cmb_quad_density.addItem("Lưới vừa (ô ~8 mm) — Tiêu chuẩn cân bằng", 8.0)
        self.cmb_quad_density.addItem("Lưới mịn (ô ~5,5 mm) — Nhiều ô, bám sát đường cong nhỏ", 5.5)
        self.cmb_quad_density.setCurrentIndex(1)
        l_quad.addWidget(self.cmb_quad_density)
        q_hint = QLabel("Chỉ ảnh hưởng số ô tứ giác trong file .obj xuất sang Fusion 360 Form (không làm đổi độ dày vỏ in 3D).")
        q_hint.setProperty("class", "muted")
        q_hint.setWordWrap(True)
        l_quad.addWidget(q_hint)
        lay.addWidget(c_quad)
        self._add_preset_card(
            lay,
            "4. Kiểu mép đầu cổ tay (chỉ dùng khi không bọc bàn tay)",
            "notch",
            [("wide", "Khoét cong sâu\nDễ gập cổ tay"), ("mild", "Khoét cong nhẹ\nVừa phải"), ("straight", "Cắt thẳng\nGọn mép, dễ sửa CAD")],
            "wide",
            subtitle="Quyết định đường cắt ở đầu phía bàn tay khi tắt chế độ bọc lòng bàn tay.",
        )
        self._add_preset_card(
            lay,
            "5. Hệ thống dây đai cố định (Velcro ngoài vỏ)",
            "straps",
            [("2", "2 dây đai\nNhẹ, ít thao tác"), ("3", "3 dây đai (Chuẩn)\nKhuyên dùng"), ("4", "4 dây đai\nTăng giữ 2 mảnh")],
            "3",
            subtitle="Số dải nhựa đặc + khe luồn dây Velcro (mặc định 3 dây rộng 20 mm, không nhô vào da).",
        )
        self._add_preset_card(
            lay,
            "6. Chiều rộng dây Velcro",
            "strap_w",
            [("15", "15 mm\nDây mảnh"), ("20", "20 mm\nTiêu chuẩn"), ("25", "25 mm\nDây bản lớn")],
            "20",
            subtitle="Tự động điều chỉnh khe luồn dây (cộng dung sai 2 mm để luồn dây dễ sau khi in 3D).",
        )

        self.clinical_summary = QLabel("")
        self.clinical_summary.setProperty("class", "metricPill")
        self.clinical_summary.setWordWrap(True)
        lay.addWidget(self.clinical_summary)

        # Collapsible Advanced Technician Section
        adv_toggle = QToolButton()
        adv_toggle.setText("▶  ⚙️ Tinh chỉnh nâng cao (Dành cho Kỹ thuật viên)")
        adv_toggle.setProperty("class", "accordionBtn")
        adv_toggle.setCheckable(True)
        adv_toggle.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        lay.addWidget(adv_toggle)

        adv_frame, adv_v = _make_card("Tinh chỉnh chi tiết bằng số (có giải thích kèm theo)")

        def _add_explained(label_txt: str, widget: QWidget, hint_txt: str):
            row = QHBoxLayout()
            row.setContentsMargins(0, 2, 0, 0)
            lbl = QLabel(label_txt)
            lbl.setStyleSheet("font-weight: 600; font-size: 12px; background: transparent;")
            row.addWidget(lbl, 1)
            row.addWidget(widget)
            adv_v.addLayout(row)
            if hint_txt:
                h_lbl = QLabel(hint_txt)
                h_lbl.setProperty("class", "muted")
                h_lbl.setStyleSheet("font-size: 11px; color: #64748B; margin-bottom: 4px; background: transparent;")
                h_lbl.setWordWrap(True)
                adv_v.addWidget(h_lbl)

        self.sp_mode = QComboBox()
        self.sp_mode.addItem("Nẹp 2 mảnh tháo lắp", "bivalve")
        self.sp_mode.addItem("Nẹp 1 mảnh máng hở", "single")
        self.sp_mode.currentIndexChanged.connect(self._update_clinical_summary)
        _add_explained("Kiểu nẹp:", self.sp_mode, "Chọn 2 mảnh úp vào nhau hoặc 1 mảnh máng hở.")

        self.sp_clearance = self._dspin(0.5, 6.0, 1.5, 0.25, " mm")
        self.sp_clearance.setToolTip("Căn cứ y văn: nẹp cổ tay in 3D thường dùng khoảng chừa 1,0–3,0 mm để tránh thiếu máu mô do ép chặt mà vẫn giữ bất động.")
        self.sp_padding = self._dspin(0.0, 5.0, 0.5, 0.25, " mm")
        self.sp_padding.setToolTip("Cộng thêm không gian cho lớp lót vải/mút (AO Foundation khuyến nghị đệm bảo vệ vùng xương nhô).")
        self.sp_thickness = self._dspin(3.0, 5.5, 3.5, 0.1, " mm")
        self.sp_thickness.setToolTip("Căn cứ in 3D FDM: vỏ có đục lỗ thoáng cần 3,0–4,0 mm (mặc định 3,5 mm) để bù độ rỗng và dị hướng lớp in.")
        self.sp_flare = self._dspin(0.0, 3.5, 1.6, 0.2, " mm")
        self.sp_flare.setToolTip("Nguyên tắc AO Foundation: loe mép đầu gần/xa ra ngoài giúp tránh mép nhựa cứa da khi gập khuỷu hoặc ngón tay (1,6 mm là giá trị nguyên mẫu).")
        self.sp_seam = self._dspin(2.0, 12.0, 4.0, 0.5, " mm")
        self.sp_seam.setToolTip("Khe ghép 2 mảnh (ActivArmor / Servi et al. 2024): đủ rộng để tháo lắp và siết/nới theo mức sưng mô mềm.")
        self.sp_vent = QCheckBox("Bật đục lỗ thoáng khí tổ ong (giữ đặc ngang khớp cổ tay)")
        self.sp_vent.setChecked(True)
        self.sp_vent.setToolTip("Lỗ 16 đỉnh bo góc so le giúp thoát mồ hôi, tránh tập trung ứng suất và giữ dải nhựa đặc gia cường ngang khớp cổ tay.")
        self.sp_pitch = self._dspin(14.0, 38.0, 16.5, 0.5, " mm")
        self.sp_pitch.setToolTip("Khoảng cách tâm ô lưới (mặc định 16,5 mm kiểu ActivArmor): tự động chặn nếu thanh giằng < 4,0 mm để an toàn khi in FDM.")
        self.sp_ratio = self._dspin(0.25, 0.74, 0.68, 0.02, "")
        self.sp_ratio.setToolTip("Tỷ lệ mở lỗ trong mỗi ô (0,68 tạo lưới mở thoáng ~50% với thanh giằng ~5,3 mm).")
        self.sp_notch_depth = self._dspin(0.0, 45.0, 22.0, 1.0, " mm")
        self.sp_notch_angle = self._dspin(-180.0, 180.0, 0.0, 15.0, "°")
        self.sp_thumb_h = self._dspin(20.0, 60.0, 30.0, 2.0, " mm")
        self.sp_thumb_deg = self._dspin(8.0, 40.0, 18.0, 2.0, "°")
        self.sp_thumb_dist = self._dspin(10.0, 75.0, 28.0, 2.0, " mm")
        self.sp_strap_count = QComboBox()
        self.sp_strap_count.addItem("2 dây đai", 2)
        self.sp_strap_count.addItem("3 dây đai (Mặc định)", 3)
        self.sp_strap_count.addItem("4 dây đai", 4)
        self.sp_strap_count.setCurrentIndex(1)
        self.sp_strap_count.setToolTip("Tham chiếu Servi et al. (2024, Annals of 3D Printed Medicine): nẹp 2 mảnh dùng 3 dây đai Velcro cố định dọc cẳng tay–cổ tay.")
        self.sp_strap_count.currentIndexChanged.connect(self._update_clinical_summary)
        self.sp_strap_width = self._dspin(12.0, 30.0, 20.0, 1.0, " mm")
        self.sp_strap_width.setToolTip("Bề rộng dây Velcro danh định; khe luồn dây tự cộng dung sai +2 mm để dễ luồn sau in 3D.")

        _add_explained("Khoảng hở trực tiếp với da:", self.sp_clearance, "Y văn nẹp in 3D dùng 1,0–3,0 mm để tránh chèn ép da mà vẫn giữ bất động.")
        _add_explained("Cộng thêm cho lớp lót mút:", self.sp_padding, "Đặt 0 mm nếu đeo trực tiếp; tăng 0,5–1,5 mm nếu có lót vải/mút bảo vệ xương nhô.")
        _add_explained("Độ dày vỏ nhựa (khi in 3D):", self.sp_thickness, "Chuẩn in FDM có lỗ thoáng: 3,0–4,0 mm (mặc định 3,5 mm; chặn < 3,0 mm khi đục lỗ).")
        _add_explained("Độ loe mép 2 đầu:", self.sp_flare, "Uốn loe nhẹ mép trên & dưới ra ngoài giúp mép nhựa không cấn vào da.")
        _add_explained("Khe hở giữa 2 mảnh:", self.sp_seam, "Khoảng hở dọc hai bên giữa mảnh trên và mảnh dưới để siết dây đai.")
        adv_v.addWidget(self.sp_vent)
        _add_explained("Khoảng cách giữa các lỗ:", self.sp_pitch, "Số càng nhỏ → càng nhiều lỗ; số càng lớn → lỗ càng thưa.")
        _add_explained("Độ lớn của lỗ (0,25–0,65):", self.sp_ratio, "Tỉ lệ đường kính lỗ trong mỗi ô (0,58 là thoáng đẹp; nhỏ hơn thì đặc hơn).")
        _add_explained("Độ sâu vết khoét cổ tay:", self.sp_notch_depth, "Chỉ áp dụng cho nẹp cổ tay (không bọc bàn tay); 0 mm là cắt thẳng.")
        _add_explained("Góc xoay vết khoét cổ tay:", self.sp_notch_angle, "Xoay vị trí vết khoét quanh cổ tay (mặc định 0°).")
        _add_explained("Chiều cao lỗ xỏ ngón cái:", self.sp_thumb_h, "Độ dài dọc theo tay của lỗ ngón cái (tăng nếu bị cấn gốc ngón cái).")
        _add_explained("Độ mở rộng lỗ ngón cái:", self.sp_thumb_deg, "Góc mở sang 2 mảnh — tăng lên nếu lỗ xỏ ngón cái bị chật.")
        _add_explained("Vị trí lỗ ngón cái (từ đầu tay):", self.sp_thumb_dist, "Khoảng cách từ mép đầu bàn tay lùi xuống cổ tay (tăng để dịch xuống cổ tay).")
        # Keep strap backing widgets hidden (already exposed as clean preset cards 5 & 6 above — no duplicate rows!)
        self.sp_strap_count.hide()
        self.sp_strap_width.hide()

        adv_frame.hide()
        lay.addWidget(adv_frame)

        def _toggle_adv(checked: bool):
            adv_frame.setVisible(checked)
            adv_toggle.setText(("▼  " if checked else "▶  ") + "⚙️ Tinh chỉnh nâng cao (Dành cho Kỹ thuật viên)")

        adv_toggle.toggled.connect(_toggle_adv)
        self._update_clinical_summary()
        lay.addStretch()
        return page

    def _dspin(self, lo: float, hi: float, val: float, step: float, suffix: str) -> QDoubleSpinBox:
        w = QDoubleSpinBox()
        w.setRange(lo, hi)
        w.setSingleStep(step)
        w.setDecimals(2 if step < 0.5 else 1)
        w.setValue(val)
        if suffix:
            w.setSuffix(suffix)
        w.valueChanged.connect(self._update_clinical_summary)
        return w

    def _add_preset_card(self, parent_lay: QVBoxLayout, title: str, group_key: str, items: list[tuple[str, str]], default_val: str, subtitle: str = ""):
        card, cl = _make_card(title)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setProperty("class", "muted")
            sub.setStyleSheet("font-size: 11px; color: #64748B; background: transparent;")
            sub.setWordWrap(True)
            cl.addWidget(sub)
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        if len(items) >= 4:
            grid = QGridLayout()
            grid.setSpacing(6)
            for idx, (val, label) in enumerate(items):
                btn = QPushButton(label)
                btn.setCheckable(True)
                btn.setProperty("class", "presetCard")
                btn.setProperty("preset_val", val)
                btn.setMinimumWidth(0)
                if val == default_val:
                    btn.setChecked(True)
                btn.clicked.connect(lambda _c=False, gk=group_key, v=val: self._apply_preset(gk, v))
                grp.addButton(btn)
                grid.addWidget(btn, idx // 2, idx % 2)
            cl.addLayout(grid)
        else:
            row = QHBoxLayout()
            row.setSpacing(6)
            for val, label in items:
                btn = QPushButton(label)
                btn.setCheckable(True)
                btn.setProperty("class", "presetCard")
                btn.setProperty("preset_val", val)
                btn.setMinimumWidth(0)
                if val == default_val:
                    btn.setChecked(True)
                btn.clicked.connect(lambda _c=False, gk=group_key, v=val: self._apply_preset(gk, v))
                grp.addButton(btn)
                row.addWidget(btn)
            cl.addLayout(row)
        self.preset_groups[group_key] = grp
        parent_lay.addWidget(card)

    # ---------- Step 4: Inspect ----------
    def _build_step4(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: #FFFFFF;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(16, 14, 16, 20)
        lay.setSpacing(10)
        self._step_header(
            lay,
            "BƯỚC 4 / 5",
            "Kiểm tra mô hình 3D & Lưới Form",
            "Dùng thanh phía dưới khung 3D để kéo Tách 2 mảnh xem mặt trong và bật Lưới Quad (Fusion Form).",
        )

        grid = QGridLayout()
        grid.setSpacing(8)
        b1, self.res_len = _make_stat_box("Chiều dài nẹp")
        b2, self.res_thick = _make_stat_box("Độ dày thành nẹp")
        b3, self.res_holes = _make_stat_box("Lỗ thoáng / Dây đai")
        b4, self.res_clear = _make_stat_box("Độ hở mặt trong")
        grid.addWidget(b1, 0, 0)
        grid.addWidget(b2, 0, 1)
        grid.addWidget(b3, 1, 0)
        grid.addWidget(b4, 1, 1)
        lay.addLayout(grid)

        c_fit, l_fit = _make_card("Chỉnh nhanh độ ôm khít (1 lần bấm)")
        quick_row = QHBoxLayout()
        quick_row.setSpacing(6)
        for q_label, q_key in [("Siết ôm (1,3 mm)", "snug"), ("Tiêu chuẩn (2,0 mm)", "standard"), ("Nới rộng (3,5 mm)", "swollen")]:
            qb = QPushButton(q_label)
            qb.setStyleSheet("padding: 5px 6px; font-size: 11.5px; font-weight: 600;")
            qb.clicked.connect(lambda _c=False, k=q_key: self._quick_adjust_fit(k))
            quick_row.addWidget(qb, 1)
        l_fit.addLayout(quick_row)

        fit_guide = QLabel(
            "• <b>Chỉnh cỡ / vị trí lỗ ngón cái:</b> Quay lại <b>Bước 2</b> bấm <i>Nhỏ / Vừa / Rộng</i> hoặc <i>Đổi bên lỗ ngón cái</i>.<br>"
            "• <b>Chỉnh sâu thông số mm:</b> Vào <b>Bước 3 → Tinh chỉnh nâng cao</b>."
        )
        fit_guide.setProperty("class", "muted")
        fit_guide.setTextFormat(Qt.TextFormat.RichText)
        fit_guide.setWordWrap(True)
        l_fit.addWidget(fit_guide)
        lay.addWidget(c_fit)

        c_chk, self.checks_layout = _make_card("Kiểm tra an toàn hình học")
        lay.addWidget(c_chk)

        c_msg, l_msg = _make_card("Ghi chú cho Autodesk Fusion 360 Form")
        self.lbl_notes = QLabel("Chưa tạo mô hình nẹp.")
        self.lbl_notes.setProperty("class", "muted")
        self.lbl_notes.setWordWrap(True)
        l_msg.addWidget(self.lbl_notes)
        lay.addWidget(c_msg)
        lay.addStretch()
        return page

    # ---------- Step 5: Export to Fusion 360 Form ----------
    def _build_step5(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet("background: #FFFFFF;")
        lay = QVBoxLayout(page)
        lay.setContentsMargins(16, 14, 16, 20)
        lay.setSpacing(10)
        self._step_header(
            lay,
            "BƯỚC 5 / 5",
            "Xuất lưới sang Autodesk Fusion 360 Form",
            "Chọn thư mục lưu trực tiếp trên Windows rồi nhấn nút xuất ở góc dưới để tạo đúng 5 file mesh chuẩn cho Fusion 360.",
        )

        c_dir, l_dir = _make_card("Chọn nơi lưu file xuất")
        saved_dir = str(self.settings.value("output_dir", str(Path.home() / "Desktop")))
        row_dir = QHBoxLayout()
        self.export_dir_input = QLineEdit(saved_dir)
        self.export_dir_input.setMinimumWidth(120)
        btn_browse = QPushButton("📁 Chọn…")
        btn_browse.setProperty("class", "secondaryBtn")
        btn_browse.clicked.connect(self._browse_export_dir)
        row_dir.addWidget(self.export_dir_input, 1)
        row_dir.addWidget(btn_browse)
        l_dir.addLayout(row_dir)

        q_row = QHBoxLayout()
        for label, path in [
            ("Desktop", Path.home() / "Desktop"),
            ("Downloads", Path.home() / "Downloads"),
            ("Documents", Path.home() / "Documents"),
        ]:
            b = QPushButton(label)
            b.setStyleSheet("padding: 4px 10px; font-size: 12px;")
            b.clicked.connect(lambda _c=False, p=str(path): self._set_export_dir(p))
            q_row.addWidget(b)
        q_row.addStretch()
        l_dir.addLayout(q_row)
        lay.addWidget(c_dir)

        c_files, l_files = _make_card("2 đường xuất (khác nhau về cấu trúc)")
        info = QLabel(
            "• <b>STL in thử (A-1_print.stl, A-2_print.stl):</b> Lưới tam giác đã có độ dày thành, lỗ thoáng, vùng đặc cổ tay & loe mép — nạp thẳng vào slicer (<i>không</i> convert sang Form).<br>"
            "• <b>OBJ Fusion (A-1.obj, A-2.obj):</b> <b>Chỉ file .obj 100% All-Quad</b> mới dùng được lệnh <i>Convert → Quad Mesh to T-Splines</i> trong Fusion 360 Form (mặt trong trơn không lỗ, đã bù PIA).<br>"
            "• <b>Kiểm định:</b> <b>A_scan.stl</b>, <b>qa_report.json</b> & <b>holes_spec.json</b>."
        )
        info.setProperty("class", "muted")
        info.setTextFormat(Qt.TextFormat.RichText)
        info.setWordWrap(True)
        l_files.addWidget(info)

        self.lbl_fusion_quads = QLabel("Lưới Quad (.obj cho Fusion Form): chưa tạo")
        self.lbl_fusion_quads.setProperty("class", "metricPill")
        l_files.addWidget(self.lbl_fusion_quads)

        self.chk_canonical_z = QCheckBox("Chuẩn hóa trục +Z (gốc 0,0,0 gần khuỷu)")
        self.chk_canonical_z.setChecked(True)
        l_files.addWidget(self.chk_canonical_z)

        self.chk_export_full = QCheckBox("Kèm gói nghiên cứu đầy đủ (CSV, viewer 3D)")
        l_files.addWidget(self.chk_export_full)

        self.export_result_lbl = QLabel("")
        self.export_result_lbl.setProperty("class", "metricPill")
        self.export_result_lbl.setWordWrap(True)
        self.export_result_lbl.hide()
        l_files.addWidget(self.export_result_lbl)

        self.btn_open_exported = QPushButton("📂 Mở thư mục vừa xuất trong Windows Explorer")
        self.btn_open_exported.setProperty("class", "secondaryBtn")
        self.btn_open_exported.clicked.connect(self._open_exported_folder)
        self.btn_open_exported.hide()
        l_files.addWidget(self.btn_open_exported)
        lay.addWidget(c_files)

        c_guide, l_guide = _make_card("Hướng dẫn nhanh 6 bước trong Autodesk Fusion 360")
        steps_txt = (
            "1. Ở màn hình thường (tab SOLID): kiểm tra cột Browser bên trái → Document Settings → Units đang là mm.\n"
            "2. Bấm INSERT → Insert Mesh → chọn <MãCa>-1.obj (Unit: Millimeter, KHÔNG bấm Center/Move to Ground) → OK.\n"
            "3. (Tùy chọn) Insert Mesh thêm <MãCa>_scan.stl để đối chiếu, rồi bấm hình con mắt trong Bodies để tạm ẩn cho dễ chọn.\n"
            "4. Bấm Create Form (khối màu tím ở tab SOLID) → vào UTILITIES → Convert → chọn Quad Mesh to T-Splines → nhấp vào <MãCa>-1 → OK.\n"
            "5. Kéo nắn dáng bằng MODIFY → Edit Form (Alt + 1) → chỉnh xong bấm FINISH FORM (dấu tích xanh lá).\n"
            "6. Sang tab SURFACE → CREATE → Thicken đẩy RA NGOÀI (3.2 mm hoặc -3.2 mm) → tab SOLID → Fillet bo mép 1 mm → Lưu .f3d / xuất .stl."
        )
        guide_lbl = QLabel(steps_txt)
        guide_lbl.setProperty("class", "muted")
        guide_lbl.setWordWrap(True)
        l_guide.addWidget(guide_lbl)
        lay.addWidget(c_guide)
        lay.addStretch()
        return page

    # ==================== Actions & State Logic ====================
    def _set_status(self, msg: str, kind: str = "info"):
        if not msg:
            self.status_banner.hide()
            return
        self.status_banner.setText(msg)
        self.status_banner.setProperty("kind", kind)
        self.status_banner.style().unpolish(self.status_banner)
        self.status_banner.style().polish(self.status_banner)
        self.status_banner.show()

    def _go_to_step(self, step_idx: int):
        if step_idx > 0 and self.active_mesh is None:
            self._set_status("Hãy nạp file quét 3D hoặc mở mẫu thử ở Bước 1 trước.", "info")
            return
        self.current_step = max(0, min(4, step_idx))
        self.stack.setCurrentIndex(self.current_step)
        self.btn_prev.setVisible(self.current_step > 0)
        self.btn_primary.setText(PRIMARY_BTN_LABELS[self.current_step])
        for i, btn in enumerate(self.step_buttons):
            btn.setProperty("active", i == self.current_step)
            btn.setProperty("done", i < self.current_step)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if self.active_mesh is not None:
            self._render_scene()

    def _on_primary_action(self):
        if self.current_step == 0:
            self._go_to_step(1)
        elif self.current_step == 1:
            self._go_to_step(2)
        elif self.current_step == 2:
            self.run_build()
        elif self.current_step == 3:
            self._go_to_step(4)
        elif self.current_step == 4:
            self.run_export()

    def _apply_preset(self, group_key: str, val: str):
        if group_key == "mode":
            idx = self.sp_mode.findData(val)
            if idx >= 0:
                self.sp_mode.setCurrentIndex(idx)
            self._update_clinical_summary()
            return
        if group_key == "straps":
            idx = self.sp_strap_count.findData(int(val))
            if idx >= 0:
                self.sp_strap_count.setCurrentIndex(idx)
            self._update_clinical_summary()
            return
        if group_key == "strap_w":
            self.sp_strap_width.setValue(float(val))
            self._update_clinical_summary()
            return
        cfg = CLINICAL_PRESETS.get(group_key, {}).get(val)
        if not cfg:
            return
        if group_key == "fit":
            self.sp_clearance.setValue(cfg["clearance"])
            self.sp_padding.setValue(cfg["padding"])
        elif group_key == "rigidity":
            self.sp_thickness.setValue(cfg["thickness"])
        elif group_key == "vent":
            self.sp_vent.setChecked(cfg["ventilation"])
            self.sp_pitch.setValue(cfg["hole_pitch"])
            self.sp_ratio.setValue(cfg["hole_ratio"])
        elif group_key == "notch":
            self.sp_notch_depth.setValue(cfg["depth"])
        self._update_clinical_summary()

    def _update_clinical_summary(self):
        mode = "Nẹp 2 mảnh" if self.sp_mode.currentData() == "bivalve" else "Nẹp 1 mảnh"
        self.clinical_summary.setText(
            f"{mode} • Hở da {self.sp_clearance.value():.1f} mm • Lót {self.sp_padding.value():.1f} mm • "
            f"Dày {self.sp_thickness.value():.1f} mm • Loe mép {self.sp_flare.value():.1f} mm"
        )

    def _browse_scan_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn file quét 3D từ KIRI Engine",
            str(Path.home() / "Downloads"),
            "3D Mesh (*.stl *.obj *.ply);;All Files (*)",
        )
        if path:
            self.load_scan_file(path, float(self.unit_combo.currentData()))

    def load_demo(self, kind: str = "hand_forearm"):
        mesh = demo_mesh() if kind == "simple_forearm" else hand_demo_mesh()
        name = "Mau_thu_cang_tay_co_ban.stl" if kind == "simple_forearm" else "Mau_thu_cang_tay_co_tay_ban_tay.stl"
        self._activate_scan(mesh, name)
        self._set_status("Đã nạp mẫu thử & tự khóa vùng an toàn cổ tay. Nhấn 'Tiếp tục chọn vùng →'.", "success")

    def load_scan_file(self, path: str, scale_mm: float = 1.0):
        try:
            self.progress.show()
            self.progress.setValue(25)
            QApplication.processEvents()
            mesh = read_mesh(path, scale=scale_mm)
            self._activate_scan(mesh, Path(path).name)
            if not self.chk_auto_build.isChecked():
                self._set_status(f"Đã nạp {Path(path).name} & tự động nhận diện vùng đặt nẹp tối ưu.", "success")
        except Exception as exc:
            self._set_status(str(exc), "error")
        finally:
            self.progress.hide()

    def _activate_scan(self, mesh: pv.PolyData, name: str):
        self.source_name = name
        self.scan_data = prepare_scan(mesh)
        self.piece_combo.blockSignals(True)
        self.piece_combo.clear()
        pieces = self.scan_data["pieces"]
        for i, p in enumerate(pieces):
            self.piece_combo.addItem(f"Khối #{i + 1} ({p['triangles']:,} mặt)", p["id"])
        if len(pieces) > 1:
            self.piece_combo.addItem("Giữ tất cả các khối", "all")
            self.piece_combo_label.show()
            self.piece_combo.show()
        else:
            self.piece_combo_label.hide()
            self.piece_combo.hide()
        self.piece_combo.blockSignals(False)

        active = pieces[0]["mesh"] if pieces else mesh
        self._set_active_mesh(active)

    def _on_piece_selected(self):
        if not self.scan_data:
            return
        pid = self.piece_combo.currentData()
        if pid == "all":
            self._set_active_mesh(self.scan_data["source"])
        else:
            found = next((p for p in self.scan_data["pieces"] if p["id"] == pid), None)
            if found:
                self._set_active_mesh(found["mesh"])

    def _set_active_mesh(self, mesh: pv.PolyData):
        self.active_mesh = mesh
        self.active_display = display_mesh(mesh, target=45000)
        self.active_boundaries = mesh.extract_feature_edges(
            boundary_edges=True, non_manifold_edges=True, feature_edges=False, manifold_edges=False
        )
        self.build_result = None
        self.sl_explode.setValue(0)

        st = mesh_stats(mesh)
        sugg = suggested_points(mesh)
        self.safe_frame = sugg.get("safe_frame")
        self.landmarks = {"proximal": sugg["proximal"], "distal": sugg["distal"], "side": sugg["side"]}

        self.st_tris.setText(f"{st['triangles']:,} mặt")
        self.st_span.setText(f"{sugg['span_mm']:.1f} mm")
        self.st_bounds.setText(str(st["boundary_edges"]))
        self.st_pieces.setText(str(self.scan_data["total_pieces"] if self.scan_data else 1))
        self.scan_summary_card.show()
        self.scene_badge.setText(f"{self.source_name} • {st['triangles']:,} mặt")

        # Auto-set Left/Right hand chirality if detected from 3D thumb+finger anatomy
        det_side = self.safe_frame.get("detected_hand_side") if self.safe_frame else None
        if det_side in ("Tay trái", "Tay phải"):
            self.hand_side_combo.setCurrentText(det_side)

        # Auto-detect optimal splint mode from scan anatomy (full hand + thumb -> v4.0; forearm only -> v3.2)
        auto_thumb = bool(
            self.safe_frame
            and self.safe_frame.get("thumb_detected")
            and (self.safe_frame.get("palm_span_mm", 0.0) > self.safe_frame.get("safe_span_mm", 0.0) + 12.0)
        )
        self.chk_thumb_mode.blockSignals(True)
        self.chk_thumb_mode.setChecked(auto_thumb)
        self.chk_thumb_mode.blockSignals(False)
        self.thumb_side_wrap.setVisible(auto_thumb)
        if auto_thumb:
            self.sp_notch_depth.setValue(0.0)

        self._reset_safe_sliders()
        self._render_scene(reset_cam=True)
        # Check physical scale plausibility before auto-building (catches m/cm unit mistakes!)
        if sugg.get("scale_status", "OK") != "OK":
            self._set_status(
                f"⚠ {sugg.get('scale_warning', 'Kích thước scan bất thường.')} Hãy kiểm tra lại đơn vị (mm/cm/m) ở Bước 1 trước khi dựng nẹp.",
                "error",
            )
            return
        # AO Foundation Clinical Gate: refuse to silently build a below-wrist sleeve when scan has holes at the wrist/palm!
        if self.safe_frame and self.safe_frame.get("wrist_data_incomplete"):
            uncov = float(self.safe_frame.get("distal_uncovered_mm", 0.0))
            self.chk_boundaries.setChecked(True)
            self._go_to_step(1)
            self._render_scene(reset_cam=True)
            self._set_status(
                f"CHẶN LÂM SÀNG (AO Foundation): Bản quét có lỗ thủng/cạnh hở (đường màu đỏ) ngay vùng cổ tay–bàn tay "
                f"(còn {uncov:.0f} mm cổ tay–bàn tay phía trên không khép kín) → không thể dựng nẹp băng qua khớp cổ tay. "
                "Hệ thống không tự vá lỗ; vui lòng quét bổ sung vùng cổ tay–bàn tay.",
                "error",
            )
            return
        if self.chk_auto_build.isChecked():
            ok = self.run_build(stay_on_step=True)
            if not ok and auto_thumb:
                # Safe automatic fallback to v3.2 forearm-wrist mode if palm topology cannot be wrapped cleanly
                self.chk_thumb_mode.blockSignals(True)
                self.chk_thumb_mode.setChecked(False)
                self.chk_thumb_mode.blockSignals(False)
                self.thumb_side_wrap.setVisible(False)
                self._reset_safe_sliders()
                ok = self.run_build(stay_on_step=True)
                auto_thumb = False
            if ok:
                self._go_to_step(1)
                if auto_thumb:
                    side_note = f" ({det_side})" if det_side else ""
                    self._set_status(
                        f"Đã tự nhận diện{side_note} có bàn tay & ngón cái → dựng sẵn nẹp có lỗ xỏ ngón cái! "
                        "Bạn có thể xác nhận lại bên tay ở góc trên phải hoặc chỉnh cỡ/vị trí lỗ ngón cái bên dưới.",
                        "success",
                    )
                else:
                    self._set_status(
                        "Đã tự động khóa vùng cẳng tay–cổ tay và dựng sẵn nẹp 2 mảnh! "
                        "Muốn nẹp ôm khít hơn hoặc rộng hơn, sang Bước 3 hoặc Bước 4 bấm nút chỉnh nhanh.",
                        "success",
                    )

    def _on_thumb_mode_toggled(self, checked: bool):
        self.thumb_side_wrap.setVisible(checked)
        if checked:
            # Clean straight palmar edge works best with the radial thumb-arch cutout
            self.sp_notch_depth.setValue(0.0)
        self._reset_safe_sliders()

    def _on_morphology_changed(self):
        if self.active_mesh is not None and self.chk_thumb_mode.isChecked():
            self.run_build(stay_on_step=True)

    def _sync_thumb_dist_quick(self, val: float):
        if abs(self.sp_thumb_dist.value() - val) > 1e-4:
            self.sp_thumb_dist.setValue(val)

    def _quick_thumb_size(self, height_mm: float, depth_deg: float):
        self.sp_thumb_h.setValue(height_mm)
        self.sp_thumb_deg.setValue(depth_deg)
        if self.active_mesh is not None and self.chk_thumb_mode.isChecked():
            self.run_build(stay_on_step=True)

    def _flip_thumb_side(self):
        new_idx = 1 if self.cmb_thumb_side.currentIndex() == 0 else 0
        self.cmb_thumb_side.setCurrentIndex(new_idx)
        if self.active_mesh is not None and self.chk_thumb_mode.isChecked():
            self.run_build(stay_on_step=True)

    def _quick_adjust_fit(self, fit_key: str):
        self._apply_preset("fit", fit_key)
        grp = self.preset_groups.get("fit")
        if grp:
            for btn in grp.buttons():
                if btn.property("preset_val") == fit_key:
                    btn.setChecked(True)
                    break
        if self.active_mesh is not None:
            self.run_build(stay_on_step=True)

    def _reset_safe_sliders(self):
        sf = self.safe_frame
        if not sf:
            return
        use_palm = self.chk_thumb_mode.isChecked()
        max_z = sf.get("palm_max_mm", sf["safe_max_mm"]) if use_palm else sf["safe_max_mm"]
        span = max(30, int(round(max_z - sf["safe_min_mm"])))
        self._syncing_sliders = True
        self.sl_prox.setRange(0, max(0, span - 30))
        self.sl_prox.setValue(0)
        self.sl_dist.setRange(30, span)
        self.sl_dist.setValue(span)
        if use_palm and sf.get("thumb_detected"):
            self.sl_ang.setValue(int(round(sf.get("thumb_seam_angle_deg", 0.0))))
            t_idx = self.cmb_thumb_side.findData(sf.get("thumb_side", "plus"))
            if t_idx >= 0:
                self.cmb_thumb_side.setCurrentIndex(t_idx)
            t_dist = float(sf.get("thumb_center_from_distal_mm", 22.0))
            self._thumb_anchor_z = float(max_z) - t_dist
            self.sp_thumb_dist.setValue(t_dist)
            self.sp_thumb_dist_quick.blockSignals(True)
            self.sp_thumb_dist_quick.setValue(t_dist)
            self.sp_thumb_dist_quick.blockSignals(False)
            self.sp_thumb_h.setValue(30.0)
            self.sp_thumb_deg.setValue(18.0)
        else:
            self._thumb_anchor_z = None
            self.sl_ang.setValue(0)
        self._syncing_sliders = False
        if use_palm and sf.get("thumb_detected"):
            self.safe_zone_pill.setText(f"✓ Vị trí cửa mở đề xuất (vùng dài {span} mm)")
        else:
            mode_txt = "cổ tay–bàn tay" if use_palm else "cẳng tay–cổ tay"
            self.safe_zone_pill.setText(f"✓ Vùng thiết kế đề xuất ({mode_txt}): dài tối đa {span} mm")
        self._sync_landmarks_from_sliders()

    def _sync_landmarks_from_sliders(self, changed: str | None = None):
        if self._syncing_sliders or not self.safe_frame:
            return
        sf = self.safe_frame
        p_rel = self.sl_prox.value()
        d_rel = self.sl_dist.value()
        if d_rel - p_rel < 30:
            self._syncing_sliders = True
            if changed == "prox":
                p_rel = max(0, d_rel - 30)
                self.sl_prox.setValue(p_rel)
            else:
                d_rel = min(self.sl_dist.maximum(), p_rel + 30)
                self.sl_dist.setValue(d_rel)
            self._syncing_sliders = False

        z_start = sf["safe_min_mm"] + p_rel
        z_end = sf["safe_min_mm"] + d_rel
        # Keep the thumb opening locked to the real anatomical thumb z when the user adjusts distal length!
        if changed == "dist" and self.chk_thumb_mode.isChecked() and getattr(self, "_thumb_anchor_z", None) is not None:
            new_t_dist = float(np.clip(z_end - self._thumb_anchor_z, 10.0, 75.0))
            self.sp_thumb_dist.setValue(new_t_dist)
            self.sp_thumb_dist_quick.blockSignals(True)
            self.sp_thumb_dist_quick.setValue(new_t_dist)
            self.sp_thumb_dist_quick.blockSignals(False)
        z_mid = 0.5 * (z_start + z_end)
        ang = math.radians(self.sl_ang.value())
        r_side = (sf.get("radius_est_mm") or 30.0) + 12.0

        o = np.asarray(sf["origin"], dtype=float)
        z = np.asarray(sf["axis_z"], dtype=float)
        x = np.asarray(sf["axis_x"], dtype=float)
        y = np.asarray(sf["axis_y"], dtype=float)

        self.landmarks["proximal"] = (o + z * z_start).tolist()
        self.landmarks["distal"] = (o + z * z_end).tolist()
        self.landmarks["side"] = (o + z * z_mid + (math.cos(ang) * x + math.sin(ang) * y) * r_side).tolist()

        self.lbl_prox_val.setText(f"+{p_rel} mm")
        self.lbl_dist_val.setText(f"{d_rel} mm")
        self.lbl_ang_val.setText(f"{self.sl_ang.value()}°")
        scan_span = self.st_span.text() or "—"
        self.span_live_pill.setText(f"Chiều dài nẹp: {d_rel - p_rel:.0f} mm  (Scan gốc: {scan_span})")
        self._render_scene()

    def current_parameters(self) -> Parameters:
        use_thumb = bool(self.chk_thumb_mode.isChecked())
        return Parameters(
            axis="AUTO",
            proximal_point=self.landmarks["proximal"],
            distal_point=self.landmarks["distal"],
            side_point=self.landmarks["side"],
            splint_mode=str(self.sp_mode.currentData()),
            cast_template=True,
            clearance_mm=float(self.sp_clearance.value()),
            padding_mm=float(self.sp_padding.value()),
            thickness_mm=float(self.sp_thickness.value()),
            rim_flare_mm=float(self.sp_flare.value()),
            seam_gap_mm=float(self.sp_seam.value()),
            ventilation=bool(self.sp_vent.isChecked()),
            hole_pitch_mm=float(self.sp_pitch.value()),
            hole_ratio=float(self.sp_ratio.value()),
            hand_notch_depth_mm=0.0 if use_thumb else float(self.sp_notch_depth.value()),
            hand_notch_angle_deg=float(self.sp_notch_angle.value()),
            thumb_opening=use_thumb,
            thumb_side=str(self.cmb_thumb_side.currentData() or "plus"),
            thumb_height_mm=float(self.sp_thumb_h.value()),
            thumb_depth_deg=float(self.sp_thumb_deg.value()),
            thumb_center_from_distal_mm=float(self.sp_thumb_dist.value()),
            strap_count=int(self.sp_strap_count.currentData() or 3),
            strap_width_mm=float(self.sp_strap_width.value()),
            surface_organic=True,
            morphology=str(self.cmb_morphology.currentData() or "open_thumb_loop") if use_thumb else "forearm_cuff",
            seam_style=str(self.cmb_seam_style.currentData() or "wavy"),
            quad_cell_mm=float(self.cmb_quad_density.currentData() or 8.0),
            max_sampled_deviation_mm=14.0 if use_thumb else 1.5,
            auto_orient_open_normals=True,
        )

    def run_build(self, stay_on_step: bool = False) -> bool:
        if self.active_mesh is None:
            self._set_status("Chưa nạp dữ liệu quét.", "error")
            return False
        self.progress.show()
        self.progress.setValue(10)
        self._set_status("Đang dựng nẹp 2 mảnh lưới tổ ong, loe mép & lưới Quad cho Fusion Form…", "info")
        QApplication.processEvents()
        try:
            params = self.current_parameters()

            def _prog(pct: int, _msg: str):
                self.progress.setValue(int(pct))
                QApplication.processEvents()

            res = engine_build(self.active_mesh, params, progress=_prog)
            self.build_result = res
            self.last_params = params
            self._populate_inspect(res["report"])
            self._render_scene()
            if not stay_on_step:
                self._go_to_step(3)
            n_pieces = len(res.get("pieces") or [res])
            self._set_status(f"Đã tạo xong nẹp {n_pieces} mảnh và lưới Quad sẵn sàng cho Fusion 360 Form!", "success")
            return True
        except (DesignProblem, ValueError) as exc:
            self._set_status(str(exc), "error")
            return False
        except Exception as exc:
            self._set_status(f"Lỗi xử lý hình học: {exc}", "error")
            return False
        finally:
            self.progress.hide()

    def _populate_inspect(self, r: dict):
        self.res_len.setText(f"{r.get('length_mm', 0):.1f} mm")
        thick_mm = float(self.last_params.thickness_mm) if self.last_params else 3.5
        self.res_thick.setText(f"{thick_mm:.1f} mm")
        sc = int(getattr(self.last_params, "strap_count", 3)) if self.last_params else 3
        sw = float(getattr(self.last_params, "strap_width_mm", 20.0)) if self.last_params else 20.0
        self.res_holes.setText(f"{r.get('ventilation_holes', 0)} lỗ • {sc} dây {sw:.0f} mm")
        self.res_clear.setText(f"{r.get('nominal_clearance_min_mm', 0):.1f}–{r.get('nominal_clearance_max_mm', 0):.1f} mm")
        if hasattr(self, "lbl_fusion_quads"):
            self.lbl_fusion_quads.setText(f"Lưới Quad (.obj cho Fusion Form): {r.get('quad_faces', 0):,} ô tứ giác")

        # Clear old check rows (keep cardTitle at index 0)
        while self.checks_layout.count() > 1:
            item = self.checks_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        badge_map = {
            "PASSED": ("Đạt", "#DCFCE7", "#166534"),
            "PASSED_SAMPLED": ("Đạt", "#DCFCE7", "#166534"),
            "WARNING": ("Cảnh báo", "#FEF3C7", "#92400E"),
            "FAILED": ("Chặn xuất", "#FEE2E2", "#991B1B"),
            "NOT_ENTERED": ("Chưa đo", "#E2E8F0", "#475569"),
            "NOT_VALIDATED": ("Chưa thử lâm sàng", "#FEF3C7", "#92400E"),
        }
        for chk in r.get("technical_checks", []):
            row_w = QWidget()
            row_w.setStyleSheet("background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 7px;")
            rh = QHBoxLayout(row_w)
            rh.setContentsMargins(8, 5, 8, 5)
            lbl = QLabel(chk["name"])
            lbl.setStyleSheet("border: none; font-size: 11.5px;")
            lbl.setWordWrap(True)
            txt, bg, fg = badge_map.get(chk["status"], (chk["status"], "#E2E8F0", "#334155"))
            pill = QLabel(txt)
            pill.setStyleSheet(f"border: none; background: {bg}; color: {fg}; border-radius: 8px; padding: 2px 7px; font-size: 10.5px; font-weight: 700;")
            rh.addWidget(lbl, 1)
            rh.addWidget(pill)
            self.checks_layout.addWidget(row_w)

        msgs = list(dict.fromkeys(r.get("messages", [])))
        self.lbl_notes.setText("\n• ".join([""] + msgs).strip())

    def _browse_export_dir(self):
        current = self.export_dir_input.text().strip() or str(Path.home() / "Desktop")
        chosen = QFileDialog.getExistingDirectory(self, "Chọn thư mục lưu file xuất Fusion 360", current)
        if chosen:
            self._set_export_dir(chosen)

    def _set_export_dir(self, path_str: str):
        self.export_dir_input.setText(path_str)
        self.settings.setValue("output_dir", path_str)

    def run_export(self, override_dir: str | None = None) -> Path | None:
        if not self.build_result or not self.last_params or self.active_mesh is None:
            self._set_status("Hãy tạo mô hình nẹp 3D ở Bước 3 trước khi xuất.", "error")
            self._go_to_step(2)
            return None
        if not self.build_result.get("export_ready", False):
            qa = (self.build_result.get("report") or {}).get("qa_gate") or {}
            errs = "; ".join(qa.get("blocking_errors") or ["Còn lỗi chặn xuất trong QA Gate."])
            self._set_status(f"Bị chặn xuất bởi QA Gate: {errs}", "error")
            self._go_to_step(3)
            return None

        base_str = (override_dir if override_dir is not None else self.export_dir_input.text()).strip()
        base_dir = Path(base_str).expanduser() if base_str else EXPORTS_DIR
        base_dir.mkdir(parents=True, exist_ok=True)
        self.settings.setValue("output_dir", str(base_dir))

        case_id = _sanitize_name(self.case_id_input.text())
        folder_name = f"{case_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        target_dir = base_dir / folder_name

        try:
            if self.chk_export_full.isChecked():
                metadata = {
                    "case_id": case_id,
                    "side": self.hand_side_combo.currentText(),
                    "source_name": self.source_name,
                    "exported_at": datetime.now().isoformat(timespec="seconds"),
                    "app": "SplintFit Studio Desktop v5.0",
                }
                exported = export_bundle(target_dir, self.active_mesh, self.build_result, self.last_params, metadata)
            else:
                target_dir.mkdir(parents=True, exist_ok=False)
                pieces = self.build_result.get("pieces") or [self.build_result]
                use_z = self.chk_canonical_z.isChecked()
                R, origin_prox = canonical_frame_transform(self.build_result.get("frame_info")) if use_z else (np.eye(3), np.zeros(3))
                for idx, piece in enumerate(pieces):
                    suffix = "" if len(pieces) == 1 else f"-{idx + 1}"
                    if piece.get("shell") is not None:
                        sh_mesh = apply_canonical_mesh(piece["shell"], R, origin_prox) if use_z else piece["shell"]
                        sh_mesh.save(target_dir / f"{case_id}{suffix}_print.stl")
                    if piece.get("quad") is not None:
                        q_pts, q_faces = piece["quad"]
                        if use_z:
                            q_pts = apply_canonical_points(q_pts, R, origin_prox)
                        write_obj(target_dir / f"{case_id}{suffix}.obj", q_pts, q_faces)
                scan_out = apply_canonical_mesh(self.active_mesh, R, origin_prox) if use_z else self.active_mesh
                scan_out.save(target_dir / f"{case_id}_scan.stl")

                qa_payload = dict(self.build_result["report"].get("qa_gate") or {})
                qa_payload["case_id"] = case_id
                qa_payload["canonical_z_aligned"] = bool(use_z)
                qa_payload["exported_at"] = datetime.now().isoformat(timespec="seconds")
                (target_dir / "qa_report.json").write_text(
                    json.dumps(qa_payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8"
                )
                holes_list = self.build_result.get("holes_spec") or []
                if use_z:
                    holes_list = apply_canonical_holes(holes_list, R, origin_prox)
                (target_dir / "holes_spec.json").write_text(
                    json.dumps(
                        {
                            "schema": "splintfit.holes-spec.v2",
                            "units": "mm",
                            "canonical_z_aligned": bool(use_z),
                            "closure_system": self.build_result.get("closure_system"),
                            "holes": holes_list,
                        },
                        ensure_ascii=False,
                        indent=2,
                        allow_nan=False,
                    ),
                    encoding="utf-8",
                )
                exported = target_dir

            self.last_export_dir = exported
            files = sorted([p.name for p in exported.iterdir() if p.is_file()])
            self.export_result_lbl.setText(f"✓ Đã xuất {len(files)} file tại:\n{exported}")
            self.export_result_lbl.show()
            self.btn_open_exported.show()
            self._set_status("Đã xuất lưới Fusion 360 Form thành công!", "success")
            return exported
        except Exception as exc:
            self._set_status(f"Lỗi xuất file: {exc}", "error")
            return None

    def _open_exported_folder(self):
        if self.last_export_dir and self.last_export_dir.exists() and sys.platform == "win32":
            subprocess.Popen(["explorer.exe", str(self.last_export_dir.resolve())])

    # ==================== 3D Rendering ====================
    def _render_scene(self, reset_cam: bool = False):
        if self.offscreen:
            return
        self.plotter.clear()
        self.plotter.set_background("#E8EEF5", top="#F8FAFC")

        # Render solid 2-piece splint FIRST, translucent skin LAST so alpha sorting never hides the splint!
        if self.build_result:
            pieces = self.build_result.get("pieces") or [self.build_result]
            explode = float(self.sl_explode.value())
            sep_dir = np.array([1.0, 0.0, 0.0])
            z_axis = None
            if self.landmarks["proximal"] and self.landmarks["distal"]:
                a = np.asarray(self.landmarks["proximal"], dtype=float)
                b = np.asarray(self.landmarks["distal"], dtype=float)
                zn = float(np.linalg.norm(b - a))
                if zn > 1e-6:
                    z_axis = (b - a) / zn
            if len(pieces) > 1 and pieces[0].get("shell") is not None and pieces[1].get("shell") is not None:
                c0 = np.asarray(pieces[0]["shell"].center, dtype=float)
                c1 = np.asarray(pieces[1]["shell"].center, dtype=float)
                v = c0 - c1
                if z_axis is not None:
                    v = v - z_axis * float(v @ z_axis)
                if np.linalg.norm(v) > 1e-4:
                    sep_dir = v / np.linalg.norm(v)
            elif z_axis is not None and self.landmarks["side"]:
                a = np.asarray(self.landmarks["proximal"], dtype=float)
                b = np.asarray(self.landmarks["distal"], dtype=float)
                s = np.asarray(self.landmarks["side"], dtype=float)
                x = s - 0.5 * (a + b)
                x -= z_axis * (x @ z_axis)
                if np.linalg.norm(x) > 1e-4:
                    sep_dir = x / np.linalg.norm(x)

            # Commercial medical-orthosis palette (ActivArmor-style Matte Carbon Charcoal & Matte Titanium Slate)
            colors = ["#1E293B", "#64748B"]
            quad_colors = ["#F59E0B", "#0EA5E9"]
            # Auto-ghost the solid shell whenever Lưới Quad is toggled on so the inner All-Quad cage is 100% visible
            shell_opacity = 0.22 if self.chk_quad.isChecked() else (0.44 if self.chk_xray.isChecked() else 1.0)
            for idx, piece in enumerate(pieces):
                shift = sep_dir * (explode if idx == 0 else -explode) if len(pieces) > 1 else np.zeros(3)
                if self.chk_shell.isChecked() and piece.get("shell") is not None:
                    sh = piece["shell"].copy()
                    if explode > 0:
                        sh.translate(shift, inplace=True)
                    self.plotter.add_mesh(
                        sh,
                        color=colors[idx % 2],
                        opacity=shell_opacity,
                        smooth_shading=True,
                        ambient=0.22,
                        diffuse=0.78,
                        specular=0.35,
                        specular_power=24,
                    )
                if self.chk_quad.isChecked() and piece.get("quad") is not None:
                    qm = _quad_polydata(*piece["quad"])
                    if explode > 0:
                        qm.translate(shift, inplace=True)
                    self.plotter.add_mesh(qm, style="wireframe", color=quad_colors[idx % 2], line_width=2.0)
                if self.chk_heatmap.isChecked() and piece.get("inner") is not None:
                    inn = piece["inner"].copy()
                    if explode > 0:
                        inn.translate(shift, inplace=True)
                    self.plotter.add_mesh(inn, scalars="nominal_clearance_mm", cmap="turbo", show_scalar_bar=False)

            # Render external 3D Velcro straps when enabled (hidden while exploded so inner face is unobstructed)
            if self.chk_straps.isChecked() and explode == 0:
                for sm in self.build_result.get("strap_meshes") or []:
                    self.plotter.add_mesh(sm, color="#334155", opacity=0.88, smooth_shading=True)

        if self.active_display is not None and self.chk_scan.isChecked():
            self.plotter.add_mesh(
                self.active_display,
                color="#F5D0B5",
                opacity=self.sl_opacity.value() / 100.0,
                smooth_shading=True,
                ambient=0.30,
                diffuse=0.70,
                specular=0.10,
            )

        if self.active_boundaries is not None and self.active_boundaries.n_cells > 0 and self.chk_boundaries.isChecked():
            self.plotter.add_mesh(self.active_boundaries, color="#DC2626", line_width=2)

        # Render Safe-Zone markers, rings & floating 3D labels
        label_pts = []
        label_txts = []
        if self.landmarks["proximal"] and self.landmarks["distal"]:
            a = np.asarray(self.landmarks["proximal"], dtype=float)
            b = np.asarray(self.landmarks["distal"], dtype=float)
            axis_v = b - a
            if np.linalg.norm(axis_v) > 5:
                r_ring = (self.safe_frame.get("radius_est_mm", 32.0) * 1.32) if self.safe_frame else 38.0
                self.plotter.add_mesh(pv.Line(a, b), color="#0F766E", line_width=2.5)
                self.plotter.add_mesh(_ring_polydata(a, axis_v, r_ring), color="#2563EB", line_width=3.5)
                self.plotter.add_mesh(_ring_polydata(b, axis_v, r_ring), color="#EA580C", line_width=3.5)
                self.plotter.add_mesh(pv.Sphere(radius=5.2, center=a), color="#2563EB")
                self.plotter.add_mesh(pv.Sphere(radius=5.2, center=b), color="#EA580C")
                label_pts.extend([a.tolist(), b.tolist()])
                label_txts.extend(["1. Proximal", "2. Distal"])
                # In Wrist-Hand mode, also display the anatomical Wrist landmark separately from Distal palm rim
                if self.chk_thumb_mode.isChecked() and self.safe_frame:
                    o_sf = np.asarray(self.safe_frame["origin"], dtype=float)
                    z_sf = np.asarray(self.safe_frame["axis_z"], dtype=float)
                    w_pt = o_sf + z_sf * float(self.safe_frame["safe_max_mm"])
                    self.plotter.add_mesh(_ring_polydata(w_pt, z_sf, r_ring * 0.96), color="#8B5CF6", line_width=2.5)
                    label_pts.append(w_pt.tolist())
                    label_txts.append("Wrist")
        if self.landmarks["side"] and self.current_step == 1:
            s_pt = np.asarray(self.landmarks["side"], dtype=float)
            self.plotter.add_mesh(pv.Sphere(radius=5.0, center=s_pt), color="#9333EA")
            label_pts.append(s_pt.tolist())
            label_txts.append("Split Axis")
        if label_pts:
            self.plotter.add_point_labels(
                np.asarray(label_pts, dtype=float),
                label_txts,
                font_size=11,
                bold=True,
                text_color="#0F172A",
                shape_color="#FFFFFF",
                shape_opacity=0.88,
                point_size=0,
                always_visible=True,
            )

        if reset_cam:
            self._set_camera("fit")
            return
        self.plotter.render()

    def _set_camera(self, view: str):
        if self.offscreen:
            return
        if self.safe_frame is not None and self.active_display is not None:
            z = np.asarray(self.safe_frame["axis_z"], dtype=float)
            z = z / max(float(np.linalg.norm(z)), 1e-9)
            x = np.asarray(self.safe_frame["axis_x"], dtype=float)
            if self.landmarks["proximal"] and self.landmarks["distal"] and self.landmarks["side"]:
                mid = 0.5 * (np.asarray(self.landmarks["proximal"], dtype=float) + np.asarray(self.landmarks["distal"], dtype=float))
                v_f = np.asarray(self.landmarks["side"], dtype=float) - mid
                v_f = v_f - z * float(v_f @ z)
                if np.linalg.norm(v_f) > 1e-4:
                    x = v_f / float(np.linalg.norm(v_f))
            x = x - z * float(x @ z)
            x = x / max(float(np.linalg.norm(x)), 1e-9)
            y = np.cross(z, x)
            center = np.asarray(self.active_display.center, dtype=float)
            dist = max(320.0, float(self.active_display.length) * 1.95)
            if view in ("fit", "front"):
                self.plotter.camera.focal_point = tuple(center)
                self.plotter.camera.position = tuple(center + x * dist)
                self.plotter.camera.up = tuple(z)
                self.plotter.reset_camera_clipping_range()
            elif view == "side":
                self.plotter.camera.focal_point = tuple(center)
                self.plotter.camera.position = tuple(center + y * dist)
                self.plotter.camera.up = tuple(z)
                self.plotter.reset_camera_clipping_range()
            elif view == "top":
                self.plotter.camera.focal_point = tuple(center)
                self.plotter.camera.position = tuple(center + z * dist)
                self.plotter.camera.up = tuple(x)
                self.plotter.reset_camera_clipping_range()
            self.plotter.render()
            return
        if view == "fit":
            self.plotter.reset_camera()
        elif view == "front":
            self.plotter.view_xz()
        elif view == "side":
            self.plotter.view_yz()
        elif view == "top":
            self.plotter.view_xy()
        self.plotter.render()


def main():
    app = QApplication(sys.argv)
    win = SplintFitStudioWindow(offscreen=False)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
