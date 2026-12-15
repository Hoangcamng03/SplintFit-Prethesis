# Báo cáo Kiểm thử Độ bền Tổng hợp (Synthetic Stress-Test Report)

- **Ngày chạy:** 15/12/2026 22:59
- **Mẫu gốc:** `Artec3D_Eva_Arm_arm.stl` (144,086 tam giác)
- **Mục đích:** Đánh giá độ bền của pipeline SplintFit Studio v4.2 trước nhiễu quét, mật độ thấp, góc nghiêng trục, biến thiên kích thước chi và xác minh cơ chế từ chối lỗ quét (*No Hole Filling*).
- **Lưu ý khoa học:** Bảng này kiểm chứng độ ổn định phần mềm trên biến thể tổng hợp, **không thay thế** thử nghiệm trên nhiều cánh tay thật và kiểm chứng lâm sàng.

| Kịch bản | Số mặt | Chế độ | Kết quả | Thời gian (s) | Hở min trước PIA (mm) | Hở min sau PIA (mm) | Khe 2 mảnh (mm) | Max Quad AR | Ghi chú |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | :---: | ---: | :--- |
| 1. Baseline (Artec Eva goc) | 144,086 | v4.0 Thumb | **PASS** | 9.84 | 0.195 | 0.223 | 4.21-6.15 | 78.848 | len=256.7mm, holes=36 |
| 2. Nhieu Gauss sigma = 0.5 mm | 144,086 | - | **REJECTED** | 5.5 | - | - | - | - | Mặt cắt cách đầu vùng 217.7 mm: Vùng chọn đã đi vào 4 ngón tay rời. Hãy thu ngắn đầu bàn tay về |
| 3. Nhieu Gauss sigma = 1.0 mm | 144,086 | - | **REJECTED** | 6.93 | - | - | - | - | Có 14 điểm scan nằm trong thành nẹp. Hãy tăng khoảng chừa thoáng hoặc kiểm tra vùng chọn. |
| 4. Duc lo gia 10 mm trong ROI (No Hole Filling) | 143,501 | - | **PASS (Rejected safely)** | 0.63 | - | - | - | - | Vùng scan thiếu dữ liệu hoặc có cạnh lỗi; không tự vá lỗ trên vùng tiếp xúc da. |
| 5. Giam mat do luoi (~20k mat) | 19,998 | v4.0 Thumb | **PASS** | 4.21 | 0.145 | 0.176 | 3.97-8.81 | 30.659 | len=257.3mm, holes=36 |
| 6a. Xoay truc 10 deg | 144,086 | v4.0 Thumb | **PASS** | 23.86 | 0.195 | 0.223 | 4.21-6.15 | 78.884 | len=256.7mm, holes=36 |
| 6b. Xoay truc 20 deg | 144,086 | v4.0 Thumb | **PASS** | 10.37 | 0.195 | 0.223 | 4.21-6.15 | 78.852 | len=256.7mm, holes=36 |
| 7a. Thu nho chu vi -15% (0.85x) | 144,086 | v4.0 Thumb | **PASS** | 9.46 | 0.028 | 0.148 | 4.26-6.15 | 79.331 | len=217.3mm, holes=26 |
| 7b. Phong to chu vi +15% (1.15x) | 144,086 | v4.0 Thumb | **PASS** | 10.27 | 0.059 | 0.102 | 4.14-6.37 | 39.821 | len=296.1mm, holes=46 |
