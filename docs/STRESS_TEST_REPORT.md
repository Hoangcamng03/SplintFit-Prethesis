# Báo cáo Kiểm thử Độ bền Tổng hợp (Synthetic Stress-Test Report)

- **Ngày chạy:** 21/12/2026 15:14
- **Mẫu gốc:** `Artec3D_Eva_Arm_arm.stl` (144,086 tam giác)
- **Mục đích:** Đánh giá độ bền của pipeline SplintFit Studio v4.2 trước nhiễu quét, mật độ thấp, góc nghiêng trục, biến thiên kích thước chi và xác minh cơ chế từ chối lỗ quét (*No Hole Filling*).
- **Lưu ý khoa học:** Bảng này kiểm chứng độ ổn định phần mềm trên biến thể tổng hợp, **không thay thế** thử nghiệm trên nhiều cánh tay thật và kiểm chứng lâm sàng.

| Kịch bản | Số mặt | Chế độ | QA Tổng | STL / OBJ | Thời gian (s) | Hở min trước PIA (mm) | Hở min sau PIA (mm) | Khe 2 mảnh (mm) | Max Quad AR | Ghi chú |
| :--- | ---: | :--- | :--- | :---: | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Baseline (Artec Eva goc) | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | PASS / WARN | 29.88 | 0.374 | 0.9 | 3.91-7.18 | 8.789 | len=247.7mm, holes=188 |
| 2. Nhieu Gauss sigma = 0.5 mm | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 23.37 | 0.1 | 0.462 | 3.12-5.94 | 9.461 | len=215.7mm, holes=50 |
| 3. Nhieu Gauss sigma = 1.0 mm | 144,086 | - | **REJECTED** | - | 3.6 | - | - | - | - | Mặt cắt cách đầu vùng 2.1 mm: Có nhiều vòng mặt cắt (ví dụ ngón tay rời). Thu vùng dưới các ngó |
| 4. Duc lo gia 10 mm trong ROI (No Hole Filling) | 143,501 | - | **PASS (Rejected safely)** | - | 0.75 | - | - | - | - | Vùng scan thiếu dữ liệu hoặc có cạnh lỗi; không tự vá lỗ trên vùng tiếp xúc da. |
| 5. Giam mat do luoi (~20k mat) | 19,998 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 7.15 | 0.495 | 1.255 | 3.87-5.7 | 18.911 | len=248.3mm, holes=72 |
| 6a. Xoay truc 10 deg | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | PASS / WARN | 23.62 | 0.374 | 0.9 | 3.91-7.18 | 8.789 | len=247.7mm, holes=173 |
| 6b. Xoay truc 20 deg | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | PASS / WARN | 24.92 | 0.374 | 0.9 | 3.91-7.18 | 8.789 | len=247.7mm, holes=181 |
| 7a. Thu nho chu vi -15% (0.85x) | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | PASS / WARN | 16.88 | 0.645 | 1.17 | 4.01-6.82 | 8.79 | len=208.3mm, holes=119 |
| 7b. Phong to chu vi +15% (1.15x) | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | PASS / WARN | 12.17 | 0.199 | 0.506 | 3.92-7.6 | 9.828 | len=287.1mm, holes=247 |
