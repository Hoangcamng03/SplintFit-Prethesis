# Báo cáo Kiểm thử Đa hình dạng Tay (Multi-Hand Benchmark — v4.6)

- **Ngày chạy:** 18/12/2026 22:31
- **Mục đích:** Đánh giá độ ổn định của SplintFit Studio v4.6 (độ dày mặc định `3,5 mm`, bảo toàn khoảng hở da `>= 1,5 mm` + vùng giải áp cổ tay `+0,7 mm`) trên nhiều nguồn scan và hình dạng tay khác nhau.

| Mẫu quét | Số mặt | Bên tay | Chế độ tự chọn | QA Tổng | Dài (mm) | Hở STL min (mm) | Hở PIA min (mm) | Max Quad AR | Khe 2 mảnh (mm) | Thời gian (s) | Ghi chú |
| :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Artec Eva (Tay phải đầy đủ) | 144,086 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 248.0 | 0.01 | 1.384 | 3.437 | 3.96-7.39 | 15.21 | dày 3.5mm, 34 lỗ |
| 2. Hand & Forearm Full (Tay trái đầy đủ) | 158,894 | Tay trái | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 277.0 | 0.03 | 1.928 | 3.546 | 3.97-4.49 | 16.46 | dày 3.5mm, 40 lỗ |
| 3. Printables JustForearm (Chỉ cẳng tay) | 57,110 | Tay trái | Cẳng tay–cổ tay | **PASS** | 136.0 | 1.75 | 1.967 | 2.001 | 4.14-4.83 | 5.35 | dày 3.5mm, 8 lỗ |
| 4a. Revopoint MIRACO (Sai đơn vị mm -> Kiểm tra chặn) | 69,861 | Tay trái | - | **BLOCKED/REJECTED** | - | - | - | - | - | 2.22 | ⚠ Kích thước quét quá nhỏ (dài 15.8 mm, bán kính ~1.6 mm) — nghi sai đơn vị (m/cm tha |
| 4b. Revopoint MIRACO (Đúng đơn vị cm -> 158 mm) | 69,861 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 77.0 | 0.09 | 1.302 | 11.448 | 3.99-7.54 | 8.08 | dày 3.5mm, 8 lỗ |
| 5. Synthetic Hand Envelope (Mẫu giải phẫu) | 15,360 | Tay trái | Cẳng tay–cổ tay | **PASS** | 253.0 | 1.78 | 1.947 | 1.531 | 4.1-4.31 | 2.85 | dày 3.5mm, 36 lỗ |
| 6. Synthetic Forearm (Ống cẳng tay chuẩn) | 2,880 | Tay trái | Cẳng tay–cổ tay | **PASS** | 194.0 | 1.77 | 1.943 | 1.419 | 4.11-4.3 | 13.79 | dày 3.5mm, 22 lỗ |
