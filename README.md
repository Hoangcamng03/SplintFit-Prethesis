# SplintFit Studio (`v6.0`)

Ứng dụng máy tính Windows độc lập (**PyQt6 + PyVistaQt**, chạy 100% cục bộ offline) hỗ trợ quy trình bán tự động từ **file quét 3D cánh tay** đến **nẹp 2 mảnh vỏ hữu cơ 3D trực tiếp (`Direct 3D Surface-Offset Organic`, độ dày `3,0–4,0 mm`, mặc định `3,5 mm`, gân bo tròn Taubin, đường ghép lượn sóng chống trượt trục, đáy gần khuỷu cắt phẳng in đứng FDM)** theo nguyên tắc **AO Foundation**, đồng thời xuất **lưới nền All-Quad (`.obj`) cắt trực tiếp trên bề mặt 3D đã bù co smoothing PIA** cho **Autodesk Fusion 360 (Form / T-Spline)**.

> **Lưu ý lâm sàng:** Nguyên mẫu nghiên cứu — **chống chỉ định sử dụng cho chi đang phù nề cấp** hoặc có nguy cơ sưng tăng; **100% Zero-Touch No Hole Filling** (không sửa mesh bệnh nhân, chặn lâm sàng khi bản quét bị thủng vùng cổ tay–bàn tay); chưa kiểm chứng lâm sàng.

## Kết quả trực quan (`v6.0` — Động cơ vỏ hữu cơ 3D & Lưới All-Quad trên `Artec3D_Eva_Arm_arm.stl`)

| Vỏ hữu cơ 3D & Đường ghép lượn sóng chống trượt (4 góc nhìn) |
| :---: |
| ![Vỏ hữu cơ v6.0](docs/images/v60_live_app_4views.png) |

| Lưới All-Quad cắt trên bề mặt 3D (`8 mm` vs `12 mm` — xuất Fusion 360 Form) |
| :---: |
| ![Lưới All-Quad v6.0](docs/images/v60_surface_quad_verified.png) |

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
├── LABNOTE.md                 # Nhật ký phát triển (Mốc 1 → Mốc 25)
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
│   ├── PRETHESIS_FINAL_SUMMARY.md # Báo cáo tổng hợp tiến độ & số liệu chốt Pre-thesis (v6.0)
│   ├── PRETHESIS_REPORT_OUTLINE.md # Dàn ý báo cáo Pre-thesis
│   ├── SplintFit_Studio_v60_Manual.docx # Manual Word có ảnh minh họa từng bước
│   ├── SplintFit_v60_Demo.mp4 # Video thao tác thật 1 phút 51 giây (H.264)
│   └── images/                # Ảnh chụp kiểm chứng bản mới nhất (v6.0)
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
