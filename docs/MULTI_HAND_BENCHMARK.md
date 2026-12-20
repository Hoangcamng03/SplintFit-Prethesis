# Báo cáo Kiểm thử Đa hình dạng Tay (Multi-Hand Benchmark — v4.6)

- **Ngày chạy:** 20/12/2026 19:06
- **Mục đích:** Đánh giá độ ổn định của SplintFit Studio v4.6 (độ dày mặc định `3,5 mm`, bảo toàn khoảng hở da `>= 1,5 mm` + vùng giải áp cổ tay `+0,7 mm`) trên nhiều nguồn scan và hình dạng tay khác nhau.

| Mẫu quét | Số mặt | Bên tay | Chế độ tự chọn | QA Tổng | Dài (mm) | Hở STL min (mm) | Hở PIA min (mm) | Max Quad AR | Khe 2 mảnh (mm) | Thời gian (s) | Ghi chú |
| :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Artec Eva (Tay phải đầy đủ) | 144,086 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 248.0 | 0.01 | 0.846 | 3.326 | 3.9-7.22 | 29.07 | dày 3.5mm, 49 lỗ |
| 2. Hand & Forearm Full (Tay trái đầy đủ) | 158,894 | Tay trái | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 277.0 | 0.34 | 1.86 | 2.421 | 3.9-4.49 | 38.73 | dày 3.5mm, 67 lỗ |
| 3. Printables JustForearm (Chỉ cẳng tay) | 57,110 | Tay trái | Cẳng tay–cổ tay | **PASS** | 136.0 | 1.9 | 1.97 | 1.84 | 4.14-4.68 | 13.79 | dày 3.5mm, 28 lỗ |
| 4a. Revopoint MIRACO (Sai đơn vị mm -> Kiểm tra chặn) | 69,861 | Tay trái | - | **BLOCKED/REJECTED** | - | - | - | - | - | 4.25 | ⚠ Kích thước quét quá nhỏ (dài 15.8 mm, bán kính ~1.6 mm) — nghi sai đơn vị (m/cm tha |
| 4b. Revopoint MIRACO (Đúng đơn vị cm -> 158 mm) | 69,861 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 77.0 | 0.0 | 1.149 | 7.085 | 3.93-7.39 | 12.24 | dày 3.5mm, 0 lỗ |
| 5. Synthetic Hand Envelope (Mẫu giải phẫu) | 15,360 | Tay trái | Cẳng tay–cổ tay | **PASS** | 253.0 | 1.34 | 1.965 | 1.56 | 4.09-4.31 | 10.02 | dày 3.5mm, 44 lỗ |
| 6. Synthetic Forearm (Ống cẳng tay chuẩn) | 2,880 | Tay trái | Cẳng tay–cổ tay | **PASS** | 194.0 | 1.81 | 1.941 | 1.645 | 4.11-4.3 | 26.97 | dày 3.5mm, 30 lỗ |
