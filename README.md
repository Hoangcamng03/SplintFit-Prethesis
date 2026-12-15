# SplintFit Studio Desktop (v4.2)

Ứng dụng máy tính Windows độc lập (**PyQt6 + PyVistaQt**, chạy cục bộ offline) hỗ trợ thiết kế bán tự động từ **file scan 3D cánh tay** đến **nẹp 2 mảnh có độ dày in 3D trực tiếp** (kèm bù co smoothing PIA, khe ghép đều và báo cáo QA Gate), đồng thời xuất **lưới nền All-Quad không lỗ đã bù PIA** cho **Autodesk Fusion 360 (Form / T-Spline)**.

## Tính năng cốt lõi (v4.2)
- **Tự động nhận diện tối ưu khi nạp scan:** Tự phân biệt file tay đầy đủ (bật chế độ **v4.0 Cổ tay–bàn tay có cửa xỏ ngón cái** và tự xoay góc tách về đúng cạnh ngón cái–ngón út) vs. file cẳng tay–cổ tay (**v3.2**).
- **Bù co smoothing T-Spline (PIA — Progressive Iterative Approximation):** Bù trực tiếp trên lưới điều khiển All-Quad không lỗ để mặt giới hạn sau khi chuyển T-Spline giữ đúng khoảng chừa mục tiêu.
- **Khe ghép 2 mảnh đồng đều theo từng lát cắt `z`** & **Chuẩn hóa hệ tọa độ trục `+Z`** (gốc `(0,0,0)` tại tâm mặt cắt gần khuỷu).
- **QA Gate tự động (`qa_report.json`) & Danh sách lỗ (`holes_spec.json`):** Tự đo khoảng chừa trước/sau smoothing PIA, độ đồng đều khe 2 mảnh, tỉ lệ cạnh Quad, vỏ kín watertight và 0 điểm scan trong thành nẹp.
- **Nguyên tắc an toàn No Hole Filling:** Tuyệt đối không tự vá lỗ thiếu dữ liệu trên vùng tiếp xúc da.

## Cấu trúc thư mục
- `desktop/`: Giao diện Windows gốc (`main_window.py`, `theme.py`, `splintfit_3d.ico`).
- `engine/`: Lõi hình học 3D (`geometry.py`, `cast_template.py`, `measurements.py`, `FUSION_FORM.md`).
- `docs/`: Tài liệu thực nghiệm & báo cáo ([EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md), [PRETHESIS_REPORT_OUTLINE.md](docs/PRETHESIS_REPORT_OUTLINE.md), [STRESS_TEST_REPORT.md](docs/STRESS_TEST_REPORT.md)).
- `tests/`: Kiểm thử tự động end-to-end (`test_desktop_app.py`) và bộ test độ bền tổng hợp (`stress_benchmark.py`).
- `AGENTS.md`: Quy tắc kiểm chứng bắt buộc *Test-Before-Release*.

## Khởi chạy & Kiểm thử
```bash
# Chạy ứng dụng Desktop
python desktop/main_window.py

# Chạy bộ kiểm thử hồi quy tự động
python -m unittest discover -s tests -v

# Chạy bộ kiểm thử độ bền tổng hợp 7 kịch bản
python tests/stress_benchmark.py
```

## Tài liệu liên quan
- Hướng dẫn thao tác & giải thích thông số: [USER_GUIDE.md](USER_GUIDE.md)
- Nhật ký phát triển chuẩn Capstone: [LABNOTE.md](LABNOTE.md)
- Báo cáo kiểm thử độ bền tổng hợp: [docs/STRESS_TEST_REPORT.md](docs/STRESS_TEST_REPORT.md)
- Quy trình thực nghiệm KIRI & in 3D: [docs/EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md)
- Dàn ý báo cáo Pre-thesis: [docs/PRETHESIS_REPORT_OUTLINE.md](docs/PRETHESIS_REPORT_OUTLINE.md)
