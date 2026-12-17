# Báo cáo Kiểm thử Độ bền Tổng hợp (Synthetic Stress-Test Report)

- **Ngày chạy:** 18/12/2026 00:40
- **Mẫu gốc:** `Artec3D_Eva_Arm_arm.stl` (144,086 tam giác)
- **Mục đích:** Đánh giá độ bền của pipeline SplintFit Studio v4.2 trước nhiễu quét, mật độ thấp, góc nghiêng trục, biến thiên kích thước chi và xác minh cơ chế từ chối lỗ quét (*No Hole Filling*).
- **Lưu ý khoa học:** Bảng này kiểm chứng độ ổn định phần mềm trên biến thể tổng hợp, **không thay thế** thử nghiệm trên nhiều cánh tay thật và kiểm chứng lâm sàng.

| Kịch bản | Số mặt | Chế độ | QA Tổng | STL / OBJ | Thời gian (s) | Hở min trước PIA (mm) | Hở min sau PIA (mm) | Khe 2 mảnh (mm) | Max Quad AR | Ghi chú |
| :--- | ---: | :--- | :--- | :---: | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Baseline (Artec Eva goc) | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 4.79 | 0.895 | 1.033 | 4.21-6.15 | 3.596 | len=256.7mm, holes=34 |
| 2. Nhieu Gauss sigma = 0.5 mm | 144,086 | - | **REJECTED** | - | 2.25 | - | - | - | - | Mặt cắt cách đầu vùng 217.7 mm: Vùng chọn đã đi vào 4 ngón tay rời. Hãy thu ngắn đầu bàn tay về |
| 3. Nhieu Gauss sigma = 1.0 mm | 144,086 | - | **REJECTED** | - | 2.27 | - | - | - | - | Có 13 điểm scan nằm trong thành nẹp. Hãy tăng khoảng chừa thoáng hoặc kiểm tra vùng chọn. |
| 4. Duc lo gia 10 mm trong ROI (No Hole Filling) | 143,501 | - | **PASS (Rejected safely)** | - | 0.24 | - | - | - | - | Vùng scan thiếu dữ liệu hoặc có cạnh lỗi; không tự vá lỗ trên vùng tiếp xúc da. |
| 5. Giam mat do luoi (~20k mat) | 19,998 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 1.4 | 0.776 | 1.138 | 3.97-8.81 | 4.322 | len=257.3mm, holes=34 |
| 6a. Xoay truc 10 deg | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 4.7 | 0.895 | 1.033 | 4.21-6.15 | 3.596 | len=256.7mm, holes=34 |
| 6b. Xoay truc 20 deg | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 4.61 | 0.895 | 1.033 | 4.21-6.15 | 3.596 | len=256.7mm, holes=34 |
| 7a. Thu nho chu vi -15% (0.85x) | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 4.43 | 0.81 | 0.803 | 4.26-6.15 | 8.112 | len=217.3mm, holes=24 |
| 7b. Phong to chu vi +15% (1.15x) | 144,086 | v4.0 Thumb | **PASS_WITH_WARNINGS** | FAIL / WARN | 4.88 | 0.041 | 0.251 | 4.14-6.37 | 4.089 | len=296.1mm, holes=42 |
