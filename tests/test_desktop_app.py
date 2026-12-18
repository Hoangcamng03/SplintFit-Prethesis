"""Automated end-to-end tests for SplintFit Studio Native Desktop App (PyQt6 + PyVista)."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PyQt6.QtWidgets import QApplication  # noqa: E402
from desktop.main_window import SplintFitStudioWindow  # noqa: E402


class TestSplintFitDesktopApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.tmp_root = Path(tempfile.mkdtemp(prefix="splintfit_desktop_test_"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp_root, ignore_errors=True)

    def test_full_5_step_desktop_workflow_and_fusion_export(self):
        win = SplintFitStudioWindow(offscreen=True)
        try:
            # Step 1: Load anatomical forearm-hand demo
            win.load_demo("hand_forearm")
            self.assertIsNotNone(win.active_mesh)
            self.assertIsNotNone(win.safe_frame)
            self.assertGreater(win.safe_frame["safe_span_mm"], 150.0)

            # Step 2: Safe-Zone sliders (shorten slightly + rotate seam 30 deg)
            win._go_to_step(1)
            win.sl_prox.setValue(10)
            win.sl_ang.setValue(30)
            self.assertEqual(win.lbl_ang_val.text(), "30°")

            # Step 3: Apply Clinical Presets & Build 2-piece honeycomb splint
            win._go_to_step(2)
            win._apply_preset("fit", "standard")
            win._apply_preset("rigidity", "medium")
            win._apply_preset("vent", "honeycomb")
            win._apply_preset("notch", "wide")
            ok = win.run_build()
            self.assertTrue(ok)
            self.assertEqual(win.current_step, 3)
            self.assertTrue(win.build_result["export_ready"])
            self.assertEqual(len(win.build_result["pieces"]), 2)
            self.assertGreater(win.build_result["report"]["ventilation_holes"], 0)
            self.assertGreater(win.build_result["report"]["quad_faces"], 200)

            # Step 5: Export v4.2 default bundle (direct-print STL + PIA All-Quad OBJ + QA Gate + holes_spec)
            win._go_to_step(4)
            win.case_id_input.setText("A")
            win.chk_export_full.setChecked(False)
            win.chk_canonical_z.setChecked(True)
            out_dir = win.run_export(override_dir=str(self.tmp_root))
            self.assertIsNotNone(out_dir)
            self.assertTrue(out_dir.exists())

            expected = {
                "A-1_print.stl",
                "A-2_print.stl",
                "A-1.obj",
                "A-2.obj",
                "A_scan.stl",
                "qa_report.json",
                "holes_spec.json",
            }
            actual = {p.name for p in out_dir.iterdir() if p.is_file()}
            self.assertEqual(actual, expected)

            # Verify strictly All-Quad OBJ faces (4 vertices per face) for Fusion 360 T-Spline
            for fname in ("A-1.obj", "A-2.obj"):
                lines = (out_dir / fname).read_text(encoding="utf-8").splitlines()
                faces = [ln.split()[1:] for ln in lines if ln.startswith("f ")]
                self.assertGreater(len(faces), 100)
                self.assertTrue(all(len(f) == 4 for f in faces), f"{fname} must be strictly all-quad!")

            # Verify QA Gate report (PIA compensation, uniform seam gap, aspect ratio < 3.0, canonical Z)
            import json
            qa = json.loads((out_dir / "qa_report.json").read_text(encoding="utf-8"))
            self.assertTrue(qa["canonical_z_aligned"])
            self.assertTrue(qa["pia_compensation"]["enabled"])
            self.assertLess(qa["pia_compensation"]["residual_max_mm"], 0.6)
            self.assertGreaterEqual(qa["pia_compensation"]["compensated_limit_min_mm"], 1.4)
            self.assertLess(qa["quad_aspect_ratio"]["max"], 3.0)
            sg = qa["seam_gap_measured"]
            self.assertLessEqual(sg["max_mm"] - sg["min_mm"], 1.5)

            holes_doc = json.loads((out_dir / "holes_spec.json").read_text(encoding="utf-8"))
            self.assertTrue(holes_doc["canonical_z_aligned"])
            self.assertGreater(len(holes_doc["holes"]), 10)
            self.assertIsNotNone(holes_doc.get("closure_system"))
            self.assertEqual(holes_doc["closure_system"]["strap_count"], 3)
            self.assertEqual(holes_doc["closure_system"]["strap_width_mm"], 20.0)
            self.assertFalse(holes_doc["closure_system"]["inward_protrusions"])
            self.assertEqual(len(win.build_result.get("strap_meshes") or []), 3)

            # Verify 4-strap / 25 mm closure preset changes strap count & width cleanly
            win._apply_preset("straps", "4")
            win._apply_preset("strap_w", "25")
            self.assertTrue(win.run_build(stay_on_step=True))
            self.assertEqual(len(win.build_result.get("strap_meshes") or []), 4)
            self.assertEqual(win.build_result["closure_system"]["strap_width_mm"], 25.0)
            win._apply_preset("straps", "3")
            win._apply_preset("strap_w", "20")

            # Optional full export regression check
            win.chk_export_full.setChecked(True)
            full_dir = win.run_export(override_dir=str(self.tmp_root / "full_out"))
            self.assertIsNotNone(full_dir)
            self.assertTrue((full_dir / "shell_piece_1_prototype.stl").is_file())
            self.assertTrue((full_dir / "fusion_user_parameters.json").is_file())
            self.assertTrue((full_dir / "qa_report.json").is_file())
            self.assertTrue((full_dir / "holes_spec.json").is_file())

            # v4.0 Wrist-Hand + Thumb Opening mode + 1-click fit/thumb controls test
            win.chk_thumb_mode.setChecked(True)
            win.cmb_thumb_side.setCurrentIndex(0)
            win._quick_thumb_size(36.0, 28.0)
            self.assertTrue(win.build_result["export_ready"])
            win._quick_adjust_fit("snug")
            self.assertTrue(win.build_result["export_ready"])
            self.assertAlmostEqual(win.sp_clearance.value(), 1.3, places=2)
            self.assertEqual(len(win.build_result["pieces"]), 2)
            win.chk_export_full.setChecked(False)
            win.case_id_input.setText("THUMB")
            v4_dir = win.run_export(override_dir=str(self.tmp_root / "v4_out"))
            self.assertIsNotNone(v4_dir)
            self.assertTrue((v4_dir / "THUMB-1.obj").is_file())
            self.assertTrue((v4_dir / "THUMB-2.obj").is_file())
            self.assertTrue((v4_dir / "THUMB-1_print.stl").is_file())
            self.assertTrue((v4_dir / "qa_report.json").is_file())
            # Verify v4 Thumb-Opening OBJ is strictly All-Quad (4 vertices per face)
            lines = (v4_dir / "THUMB-1.obj").read_text(encoding="utf-8").splitlines()
            faces = [ln.split()[1:] for ln in lines if ln.startswith("f ")]
            self.assertGreater(len(faces), 100)
            self.assertTrue(all(len(f) == 4 for f in faces))
        finally:
            win.close()

    def test_qa_blocking_wrong_unit_and_repeatability(self):
        """Regression tests for T07 (wrong unit), T16 (QA export block), and T17 (repeatability)."""
        from cast_template import hand_demo_mesh
        from geometry import Parameters, build, clean_surface, suggested_points

        # T07: Wrong unit (meters instead of mm) must be flagged as LIKELY_WRONG_UNIT_SMALL
        tiny = clean_surface(hand_demo_mesh(), scale=0.001)
        sugg_tiny = suggested_points(tiny)
        self.assertEqual(sugg_tiny["scale_status"], "LIKELY_WRONG_UNIT_SMALL")

        # T16: Blocking QA failure (circumference mismatch) must set export_ready=False & block run_export()
        win = SplintFitStudioWindow(offscreen=True)
        try:
            win.load_demo("hand_forearm")
            p_bad = win.current_parameters()
            p_bad.circumference_mid_mm = 999.0  # deliberate huge mismatch
            res_bad = build(win.active_mesh, p_bad)
            self.assertFalse(res_bad["export_ready"])
            self.assertEqual(res_bad["report"]["qa_gate"]["qa_status"], "BLOCKED")
            win.build_result = res_bad
            win.last_params = p_bad
            blocked_out = win.run_export(override_dir=str(self.tmp_root / "blocked_out"))
            self.assertIsNone(blocked_out)

            # T17: Repeatability — two runs with identical parameters yield identical geometry metrics
            p_ok = win.current_parameters()
            r1 = build(win.active_mesh, p_ok)["report"]
            r2 = build(win.active_mesh, p_ok)["report"]
            self.assertEqual(r1["length_mm"], r2["length_mm"])
            self.assertEqual(r1["ventilation_holes"], r2["ventilation_holes"])
            self.assertEqual(r1["quad_faces"], r2["quad_faces"])
            self.assertEqual(
                r1["pia_compensation"]["compensated_limit_min_mm"],
                r2["pia_compensation"]["compensated_limit_min_mm"],
            )
        finally:
            win.close()


if __name__ == "__main__":
    unittest.main()
