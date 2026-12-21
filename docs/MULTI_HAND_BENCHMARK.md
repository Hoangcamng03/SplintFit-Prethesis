# Báo cáo Kiểm thử Đa hình dạng Tay (Multi-Hand Benchmark — v6.0)

- **Ngày chạy:** 21/12/2026 15:15
- **Mục đích:** Đánh giá độ ổn định của SplintFit Studio v6.0 (Direct 3D Surface-Offset Organic + đường ghép lượn sóng chống trượt + lưới All-Quad cho Fusion 360) trên tập mẫu thật đa hình thái.

| Mẫu quét | Số mặt | Bên tay | Chế độ tự chọn | QA Tổng | Dài (mm) | Hở STL min (mm) | Hở PIA min (mm) | Max Quad AR | Khe 2 mảnh (mm) | Thời gian (s) | Ghi chú |
| :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Artec Eva (Tay phải đầy đủ) | 144,086 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 248.0 | 1.46 | 0.878 | 6.993 | 3.9-7.22 | 26.89 | dày 3.5mm, 186 lỗ |
| 2. Mesh_Tay_Khoi (Khuỷu gập 90°) | 219,161 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 253.0 | 1.53 | 1.177 | 9.246 | 3.75-7.05 | 32.14 | dày 3.5mm, 194 lỗ |
| 3. Hand & Forearm Full (Tay trái đầy đủ) | 158,894 | Tay trái | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 277.0 | 1.59 | 1.883 | 15.423 | 3.9-4.49 | 16.77 | dày 3.5mm, 242 lỗ |
| 4. tay2 (Bàn tay khép cong) | 149,783 | Tay phải | Bàn tay (Lỗ ngón cái) | **PASS_WITH_WARNINGS** | 270.0 | 1.55 | 0.035 | 7.862 | 3.83-8.87 | 12.7 | dày 3.5mm, 187 lỗ |
| 5. tay3 (Cẳng tay–cổ tay) | 165,473 | Tay trái | Cẳng tay–cổ tay | **PASS** | 149.0 | 1.58 | 1.955 | 1.41 | 4.09-4.41 | 9.93 | dày 3.5mm, 99 lỗ |
| 6. tay4 (Cẳng tay–cổ tay) | 163,713 | Tay trái | Cẳng tay–cổ tay | **PASS** | 149.0 | 1.6 | 1.955 | 1.531 | 4.18-4.43 | 9.45 | dày 3.5mm, 100 lỗ |
| 7. tay5 (Scan thiếu nửa bề mặt -> Chặn) | 140,193 | Tay trái | - | **BLOCKED/REJECTED** | - | - | - | - | - | 2.31 | Vùng scan thiếu dữ liệu hoặc có cạnh lỗi; không tự vá lỗ trên vùng tiếp xúc da. |
| 8. Synthetic Hand Envelope (Mẫu giải phẫu) | 15,360 | Tay trái | Cẳng tay–cổ tay | **PASS** | 253.0 | 1.54 | 1.951 | 1.488 | 4.09-4.31 | 2.8 | dày 3.5mm, 70 lỗ |
| 9. Synthetic Forearm (Ống cẳng tay chuẩn) | 2,880 | Tay trái | Cẳng tay–cổ tay | **PASS** | 194.0 | 1.32 | 1.97 | 1.452 | 4.11-4.3 | 6.64 | dày 3.5mm, 13 lỗ |
