# SplintFit Studio Desktop (v4.2)

Ứng dụng máy tính Windows độc lập (**PyQt6 + PyVistaQt**, chạy 100% cục bộ offline) hỗ trợ quy trình bán tự động từ **file scan 3D cánh tay** đến **nẹp 2 mảnh có độ dày in 3D được ngay** (kèm kiểm soát khoảng chừa sau smoothing và báo cáo QA), đồng thời xuất **lưới nền All-Quad đã bù co PIA** cho **Autodesk Fusion 360 (Form / T-Spline)** như đường tinh chỉnh tùy chọn.

> **CẢNH BÁO NGHIÊN CỨU & QUYỀN RIÊNG TƯ (Research Disclaimer & Data Privacy)**
> - Phần mềm là **nguyên mẫu nghiên cứu học thuật (Pre-thesis / Thesis Kỹ thuật Y sinh)**, **KHÔNG phải thiết bị y tế được cấp phép** và **KHÔNG dùng để điều trị bệnh nhân thật**. Mọi thông số khoảng chừa, độ dày, khe ghép đều là **giá trị thử nghiệm nghiên cứu**.
> - **Bảo mật dữ liệu:** 100% xử lý cục bộ trên máy cá nhân, không tải dữ liệu lên máy chủ ngoài. Luôn sử dụng mã ca ẩn danh (`CASE-001`, `VOL-01`...) và không đưa họ tên/thông tin định danh vào tên file.

## Tính năng cốt lõi (v4.2)
- **Tự động nhận diện tối ưu khi nạp scan:** Tự phân biệt file tay đầy đủ (bật chế độ **v4.0 Cổ tay–bàn tay có cửa xỏ ngón cái** và tự xoay góc tách về đúng cạnh ngón cái–ngón út) vs. file cẳng tay–cổ tay (**v3.2**).
- **Bù co smoothing T-Spline (PIA — Progressive Iterative Approximation):** Bù trực tiếp trên lưới điều khiển All-Quad không lỗ để mặt giới hạn sau khi chuyển T-Spline giữ đúng khoảng chừa mục tiêu.
- **Khe ghép 2 mảnh đồng đều theo từng lát cắt `z`** & **Chuẩn hóa hệ tọa độ trục `+Z`** (gốc `(0,0,0)` tại tâm mặt cắt gần khuỷu).
- **QA Gate tự động (`qa_report.json`) & Danh sách lỗ (`holes_spec.json`):** Tự đo khoảng chừa trước/sau smoothing PIA, độ đồng đều khe 2 mảnh, tỉ lệ cạnh Quad, vỏ kín watertight và 0 điểm scan trong thành nẹp.
- **Nguyên tắc an toàn No Hole Filling:** Tuyệt đối không tự vá lỗ thiếu dữ liệu trên vùng tiếp xúc da.

## Cấu trúc thư mục
- `desktop/`: Giao diện Windows gốc (`main_window.py`, `theme.py`, `splintfit_3d.ico`).
- `engine/`: Lõi hình học 3D (`geometry.py`, `cast_template.py`, `measurements.py`, `FUSION_FORM.md`).
- `docs/`: Hồ sơ Pre-thesis ([EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md), [PRETHESIS_REPORT_OUTLINE.md](docs/PRETHESIS_REPORT_OUTLINE.md), [FMEA_RISK_ANALYSIS.md](docs/FMEA_RISK_ANALYSIS.md), [STRESS_TEST_REPORT.md](docs/STRESS_TEST_REPORT.md)).
- `tests/`: Kiểm thử tự động end-to-end (`test_desktop_app.py`) và bộ test độ bền tổng hợp (`stress_benchmark.py`).
- `AGENTS.md`: Quy tắc kiểm chứng bắt buộc *Test-Before-Release*.
- `LICENSE`: Giấy phép MIT kèm tuyên bố miễn trừ y khoa.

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
- Phân tích rủi ro FMEA 1 trang: [docs/FMEA_RISK_ANALYSIS.md](docs/FMEA_RISK_ANALYSIS.md)
- Báo cáo kiểm thử độ bền tổng hợp: [docs/STRESS_TEST_REPORT.md](docs/STRESS_TEST_REPORT.md)
- Quy trình thực nghiệm KIRI & in 3D: [docs/EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md)
- Dàn ý báo cáo Pre-thesis: [docs/PRETHESIS_REPORT_OUTLINE.md](docs/PRETHESIS_REPORT_OUTLINE.md)
- Giấy phép sử dụng: [LICENSE](LICENSE)
