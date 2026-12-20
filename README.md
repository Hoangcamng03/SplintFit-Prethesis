# SplintFit Studio (`v5.0`)

Ứng dụng máy tính Windows độc lập (**PyQt6 + PyVistaQt**, chạy 100% cục bộ offline) hỗ trợ quy trình bán tự động từ **file quét 3D cánh tay** đến **nẹp 2 mảnh lưới Voronoi mật độ biến thiên bo góc (kiểu ActivArmor, độ dày `3,0–4,0 mm`, mặc định `3,5 mm`, gân `≥ 4,2 mm`, cách mép `≥ 6,5 mm`, bo vát tròn 3D 4 lớp) in 3D trực tiếp**, với **đường viền mặt mu/mặt lòng độc lập chuẩn AO Foundation**, đồng thời xuất **lưới nền All-Quad (`.obj`) đã bù co smoothing PIA** cho **Autodesk Fusion 360 (Form / T-Spline)**.

> **Lưu ý lâm sàng:** Nguyên mẫu nghiên cứu — **chống chỉ định sử dụng cho chi đang phù nề cấp** hoặc có nguy cơ sưng tăng; chưa kiểm chứng lâm sàng.

## Kết quả trực quan (`v5.0` — Lưới Voronoi mật độ biến thiên trên `Artec3D_Eva_Arm_arm.stl`)

| Mặt mu bàn tay (Vành lỗ ngón cái đặc chắc) | Mặt lòng bàn tay (Thanh ôm lòng kín khít) |
| :---: | :---: |
| ![Mặt mu bàn tay](docs/images/v43_step2_dorsal.png) | ![Mặt lòng bàn tay](docs/images/v43_step2_palmar.png) |

| Bước 4: Kiểm tra QA & Nút chỉnh nhanh 1-click | Bước 5: Xuất 7 file (In 3D ngay + Fusion 360) |
| :---: | :---: |
| ![Bước 4 QA](docs/images/v43_step4_qa_1click.png) | ![Bước 5 Export](docs/images/v43_step5_export_2path.png) |

## Tính năng cốt lõi
- **Tự động nhận diện tối ưu khi nạp scan:** Tự phân biệt tay đầy đủ (bật chế độ bọc lòng bàn tay có lỗ xỏ ngón cái, tự xoay đúng cạnh quay–trụ và đặt tâm vòm đúng gốc ngón cái `t_z0 - 10 mm`) vs. cẳng tay–cổ tay chuẩn.
- **Thao tác 1-click cho người không chuyên:** Nút chỉnh nhanh cỡ lỗ ngón cái (`Nhỏ / Vừa / Rộng`), `Đổi bên lỗ ngón cái`, và chỉnh độ ôm khít (`Siết ôm 1,3 mm` / `Tiêu chuẩn 2,0 mm` / `Nới rộng 3,5 mm`) ngay tại Bước 4.
- **Bù co smoothing T-Spline (PIA) & Khe ghép đồng đều:** Giữ khoảng chừa mặt giới hạn sau smoothing (`0,616 → 1,635 mm`, cứu `+1,02 mm` trên mẫu cổ tay chuẩn) và giữ khe ghép 2 mảnh đồng đều theo từng lát cắt `z` (`3,70–4,62 mm`, `std = 0,224 mm`).
- **2 đầu ra mặc định (chuẩn hóa trục `+Z`):**
  1. **In 3D trực tiếp:** `<MãCa>-1_print.stl`, `<MãCa>-2_print.stl` (vỏ kín, độ dày mặc định `3,5 mm`, lưới tổ ong, vành đặc quanh ngón cái, đệm thoải mái vùng cổ tay & loe mép `1,6 mm`).
  2. **Chỉnh dáng Fusion 360 Form (tùy chọn):** `<MãCa>-1.obj`, `<MãCa>-2.obj` (100% All-Quad không lỗ đã bù PIA) + `<MãCa>_scan.stl`, `qa_report.json`, `holes_spec.json`.
- **Nguyên tắc an toàn *No Hole Filling*:** Tuyệt đối không tự vá lỗ thiếu dữ liệu trên vùng tiếp xúc da (đã kiểm chứng từ chối lỗ giả `10 mm` trong `0,63s`).

## Cấu trúc thư mục
```text
SplintFit-Prethesis/
├── README.md                  # Trang chủ & tổng quan dự án
├── LABNOTE.md                 # Nhật ký phát triển (Mốc 1 → Mốc 24)
├── AGENTS.md                  # Quy tắc kiểm thử & giữ kho gọn sạch
├── START_STUDIO.bat           # Khởi chạy nhanh trên Windows
├── desktop/                   # Giao diện Windows gốc (PyQt6 + PyVistaQt)
├── engine/                    # Lõi xử lý hình học 3D, PIA, QA Gate & xuất file
├── docs/                      # Toàn bộ tài liệu & ảnh kết quả
│   ├── DESIGN_RATIONALE.md    # Bảng truy vết căn cứ khoa học & lâm sàng 1–1
│   ├── USER_GUIDE.md          # Hướng dẫn thao tác, thông số & Fusion 360
│   ├── EXPERIMENTAL_PROTOCOL.md  # Quy trình thực nghiệm KIRI & in 3D
│   ├── MULTI_HAND_BENCHMARK.md   # Báo cáo kiểm thử đa dáng tay (6 mẫu / 7 ca)
│   ├── STRESS_TEST_REPORT.md  # Báo cáo kiểm thử độ bền 9 kịch bản
│   ├── PRETHESIS_REPORT_OUTLINE.md # Dàn ý báo cáo Pre-thesis
│   └── images/                # Ảnh chụp kiểm chứng bản mới nhất (v5.0)
├── sample_data/               # File quét mẫu thử nghiệm
└── tests/                     # Unit test hồi quy & benchmark độ bền
```

## Khởi chạy & Kiểm thử
```bash
# Chạy ứng dụng Desktop
python desktop/main_window.py

# Chạy unit test hồi quy (đã đạt OK)
python -m unittest discover -s tests -v

# Chạy benchmark độ bền 9 kịch bản & đa dáng tay (6 mẫu)
python tests/stress_benchmark.py
python tests/multi_hand_benchmark.py
```

## Liên kết tài liệu nhanh
- [Bảng truy vết căn cứ khoa học & lâm sàng (Design Rationale)](docs/DESIGN_RATIONALE.md)
- [Hướng dẫn sử dụng & giải thích thông số](docs/USER_GUIDE.md)
- [Nhật ký phát triển dự án (LABNOTE)](LABNOTE.md)
- [Báo cáo kiểm thử đa dáng tay (6 mẫu / 7 ca)](docs/MULTI_HAND_BENCHMARK.md)
- [Báo cáo kiểm thử độ bền tổng hợp](docs/STRESS_TEST_REPORT.md)
- [Quy trình thực nghiệm KIRI & in 3D](docs/EXPERIMENTAL_PROTOCOL.md)
- [Dàn ý báo cáo Pre-thesis](docs/PRETHESIS_REPORT_OUTLINE.md)
