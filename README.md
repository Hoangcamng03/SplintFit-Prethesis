# SplintFit Studio Desktop (v4.0)

Ứng dụng máy tính Windows độc lập (**PyQt6 + PyVistaQt**, không cần trình duyệt) hỗ trợ thiết kế bán tự động **nẹp cổ tay–cẳng tay** và **nẹp cổ tay–bàn tay có cửa mở ngón cái (v4.0)** từ file scan 3D (KIRI Engine / Artec / Revopoint), tối ưu cho **Bác sĩ & Kỹ thuật viên** và kết hợp trực tiếp với **Autodesk Fusion 360 (chế độ Form / T-Spline)**.

## Cấu trúc thư mục gọn sạch
- `desktop/`: Giao diện ứng dụng Windows gốc (`main_window.py`, `theme.py`, `splintfit_3d.ico`) với quy trình 5 bước, khóa vùng an toàn 3D, chế độ v4.0 có cửa ngón cái, 5 nhóm thẻ lâm sàng và hộp thoại chọn thư mục Windows gốc.
- `engine/`: Lõi xử lý hình học 3D (`geometry.py`, `cast_template.py`, `measurements.py`, `FUSION_FORM.md`, `fusion/SplintFitImport/`).
- `docs/`: Tài liệu thực nghiệm (`EXPERIMENTAL_PROTOCOL.md`) và dàn ý báo cáo (`PRETHESIS_REPORT_OUTLINE.md`).
- `sample_data/`: Mẫu quét thử nghiệm.
- `tests/`: Kiểm thử tự động end-to-end (`test_desktop_app.py`).
- `START_STUDIO.bat`: File khởi động ứng dụng máy tính bằng 1 lần nhấp đúp.

## Khởi chạy nhanh (Windows)
1. Nhấp đúp biểu tượng **`SplintFit Studio`** trên Desktop hoặc `START_STUDIO.bat` (dùng Python 3.12 với `PyQt6`, `pyvista`, `pyvistaqt`, `numpy`, `scipy`).
2. Hoặc chạy lệnh:
```bash
python desktop/main_window.py
```

## Kiểm thử tự động
```bash
python -m unittest discover -s tests -v
```

- Hướng dẫn thao tác & giải thích thông số: [USER_GUIDE.md](USER_GUIDE.md)
- Nhật ký phát triển chuẩn Capstone: [LABNOTE.md](LABNOTE.md)
- Quy trình thực nghiệm KIRI & in 3D: [docs/EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md)
- Dàn ý báo cáo Pre-thesis: [docs/PRETHESIS_REPORT_OUTLINE.md](docs/PRETHESIS_REPORT_OUTLINE.md)
