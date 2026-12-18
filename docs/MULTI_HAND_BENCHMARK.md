# Báo cáo Kiểm thử Đa hình dạng Tay (Multi-Hand Benchmark — v4.6)

- **Ngày chạy:** 18/12/2026 23:38
- **Mục đích:** Đánh giá độ ổn định của SplintFit Studio v4.6 (độ dày mặc định `3,5 mm`, bảo toàn khoảng hở da `>= 1,5 mm` + vùng giải áp cổ tay `+0,7 mm`) trên nhiều nguồn scan và hình dạng tay khác nhau.

| Mẫu quét | Số mặt | Bên tay | Chế độ tự chọn | QA Tổng | Dài (mm) | Hở STL min (mm) | Hở PIA min (mm) | Max Quad AR | Khe 2 mảnh (mm) | Thời gian (s) | Ghi chú |
| :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Artec Eva (Tay phải đầy đủ) | 144,086 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 248.0 | 0.02 | 1.075 | 4.532 | 3.96-7.39 | 20.34 | dày 3.5mm, 84 lỗ |
| 2. Hand & Forearm Full (Tay trái đầy đủ) | 158,894 | Tay trái | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 277.0 | 0.01 | 1.885 | 4.05 | 3.97-4.49 | 20.5 | dày 3.5mm, 126 lỗ |
| 3. Printables JustForearm (Chỉ cẳng tay) | 57,110 | Tay trái | Cẳng tay–cổ tay | **PASS** | 136.0 | 1.9 | 1.97 | 1.864 | 4.14-4.83 | 6.64 | dày 3.5mm, 64 lỗ |
| 4a. Revopoint MIRACO (Sai đơn vị mm -> Kiểm tra chặn) | 69,861 | Tay trái | - | **BLOCKED/REJECTED** | - | - | - | - | - | 3.77 | ⚠ Kích thước quét quá nhỏ (dài 15.8 mm, bán kính ~1.6 mm) — nghi sai đơn vị (m/cm tha |
| 4b. Revopoint MIRACO (Đúng đơn vị cm -> 158 mm) | 69,861 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 77.0 | 0.07 | 1.431 | 11.374 | 3.99-7.54 | 9.05 | dày 3.5mm, 14 lỗ |
| 5. Synthetic Hand Envelope (Mẫu giải phẫu) | 15,360 | Tay trái | Cẳng tay–cổ tay | **PASS** | 253.0 | 1.84 | 1.965 | 1.626 | 4.1-4.31 | 4.43 | dày 3.5mm, 98 lỗ |
| 6. Synthetic Forearm (Ống cẳng tay chuẩn) | 2,880 | Tay trái | Cẳng tay–cổ tay | **PASS** | 194.0 | 1.85 | 1.943 | 1.644 | 4.11-4.3 | 18.71 | dày 3.5mm, 70 lỗ |
