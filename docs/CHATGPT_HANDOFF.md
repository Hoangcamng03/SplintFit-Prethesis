# SplintFit Studio — Bản Tóm Tắt Dự Án (Handoff cho ChatGPT / Giảng viên)

- **Dự án:** Pre-thesis Kỹ thuật Y sinh — Hệ thống bán tự động thiết kế nẹp cổ tay–cẳng tay & cổ tay–bàn tay 3D cá thể hóa.
- **Kho mã nguồn (nhánh mới nhất):** `https://github.com/Hoangcamng03/SplintFit-Prethesis/tree/studio-v2` (tag `v4.3-prethesis`).
- **Kiến trúc ứng dụng:** Native Windows Desktop App (**PyQt6 + PyVistaQt**, chạy 100% cục bộ offline, khởi chạy từ icon Desktop).

## 1. Quy trình 5 bước hiện hành (`Desktop v4.3`)
1. **Bước 1 (Nạp Scan):** Nhận file `.stl / .obj / .ply` (KIRI Engine / Artec / Revopoint), tự kiểm tra lỗ hổng và tuyệt đối **không tự vá lỗ (No Hole Filling)** trên vùng tiếp xúc da.
2. **Bước 2 (Chọn Vùng — Tự động nhận diện tối ưu):**
   - Nếu scan có đầy đủ bàn tay & ngón cái → **tự động bật chế độ bọc lòng bàn tay có lỗ xỏ ngón cái (v4.0)**, tự dò vector tâm vòng ngón cái để xoay đường tách 2 mảnh đúng cạnh quay–trụ, đặt tâm vòm mở đúng gốc ngón cái (`t_z0 - 10 mm`) để thanh ôm lòng bàn tay khép kín sát gốc 4 ngón.
   - Nếu scan chỉ có cẳng tay–cổ tay → tự chạy chế độ v3.2 chuẩn.
   - Có nút 1-click **`Cỡ lỗ xỏ ngón cái: Nhỏ / Vừa / Rộng`** và **`⇄ Đổi bên lỗ ngón cái`**.
3. **Bước 3 (Thiết kế lâm sàng):** 5 nhóm thẻ trực quan cho bác sĩ (`2 mảnh / 1 mảnh`, `Tình trạng tay`, `Độ cứng vỏ`, `Lưới tổ ong`, `Đường mở đầu bàn tay`) + mục *Tinh chỉnh nâng cao* thu gọn cho kỹ thuật viên.
4. **Bước 4 (Kiểm tra 3D & QA Gate):**
   - Nút 1-click **`Siết ôm (1,3 mm) / Tiêu chuẩn (2,0 mm) / Nới rộng (3,5 mm)`** ngay đầu trang.
   - Bảng kiểm tra an toàn tiếng Việt dễ hiểu + thanh trượt *Tách 2 mảnh* + xem lớp *Lưới Quad*.
5. **Bước 5 (Xuất file — 2 con đường, mặc định chuẩn hóa trục `+Z`):**
   - **Cách 1 — In 3D trực tiếp:** `<MãCa>-1_print.stl` & `<MãCa>-2_print.stl` (vỏ kín watertight, có độ dày `3,2 mm`, lưới tổ ong so le, vành đặc quanh cửa ngón cái, loe mép `1,4 mm`).
   - **Cách 2 — Chỉnh dáng Fusion 360 Form (tùy chọn):** `<MãCa>-1.obj` & `<MãCa>-2.obj` (lưới nền 100% All-Quad không lỗ đã bù co smoothing **PIA**).
   - **Đi kèm:** `<MãCa>_scan.stl`, `qa_report.json` (báo cáo khoảng chừa sau smoothing, khe ghép 2 mảnh, quad AR), `holes_spec.json` (tâm, bán kính, pháp tuyến từng lỗ).

## 2. Số liệu kiểm chứng thực nghiệm mới nhất
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** `OK (5,07s)` — xác nhận đủ 7 file xuất, 100% All-Quad, `AR < 3.0`, `canonical_z_aligned = True`.
- **Chế độ cổ tay chuẩn (v3.2) trên `Artec3D_Eva_Arm_arm.stl` (144,086 mặt):**
  - **Bù co PIA:** Khoảng chừa min mặt giới hạn tăng từ **`0,616 mm` → `1,635 mm`** (**cứu `+1,02 mm`**, `p5 = 1,948 mm`, `mean = 2,109 mm`).
  - **Khe ghép 2 mảnh theo lát cắt `z`:** **`3,70–4,62 mm`** (`std = 0,224 mm`, mục tiêu `4,0 mm` — khắc phục mức dao động `5,7–13,7 mm` trước đây).
- **Chế độ bàn tay có cửa ngón cái (v4.0/v4.3):**
  - `Artec3D_Eva_Arm_arm.stl`: tự nhận diện ngón cái (`69°`, `-90°`), `257,0 mm`, `34 lỗ` (vành đặc quanh ngón cái), `1,248 ô Quad`, `p5 = 1,922 mm`, `mean = 2,121 mm`.
  - `Hand and Forearm - Full.stl` (158,894 mặt): tự nhận diện (`56°`, `-90°`), `286,0 mm`, `46 lỗ`, `1,408 ô Quad`, 100% All-Quad.
- **Stress Test 9 kịch bản (`docs/STRESS_TEST_REPORT.md`):** Bất biến 100% với xoay trục `10° / 20°`, đạt với giảm mật độ `~20k` mặt và phóng/thu `±15%`, từ chối an toàn lỗ giả `10 mm` trong `0,63s` (*No Hole Filling*); ghi nhận trung thực việc chặn khi nhiễu Gauss mạnh `0,5–1,0 mm`.

## 3. Hạn chế hiện tại & Việc cần làm tiếp (Vật lý)
- **Hạn chế phần mềm đã biết:**
  1. Ở chế độ v4.0 (có ngón cái), đỉnh gò cái mặt mu vẫn hơi nhọn do giới hạn lát phẳng vuông góc trục `Z` và 1 điểm cục bộ sát góc chuyển gò cái còn thấp (`0,76 mm` sau smoothing) — có thể in thẳng STL hoặc kéo nắn 1 phút trong Fusion 360.
  2. Chữ của ô tick ở Bước 5 hơi dài nên có thanh cuộn ngang nhỏ ở cột phải.
- **Việc vật lý chưa làm (ưu tiên số 1 cho Chương 4 Pre-thesis):**
  1. Quét 3–5 cánh tay thật bằng KIRI Engine kèm đo chu vi thước dây 3 vị trí (`docs/EXPERIMENTAL_PROTOCOL.md`).
  2. In 3D thử nghiệm thực tế ít nhất 1 đoạn 5 cm + 1 bộ nẹp hoàn chỉnh từ `-1_print.stl` / `-2_print.stl` và đeo thử.
  3. Đo độ lệch thực tế sau `Convert → T-Splines` trên Autodesk Fusion 360 thật để đối chiếu với số đo PIA trong `qa_report.json`.

## 4. Ảnh chụp giao diện & kết quả mới nhất (`v4.3`)
- Mặt mu bàn tay: `docs/images/v43_step2_dorsal.png`
- Mặt lòng bàn tay: `docs/images/v43_step2_palmar.png`
- Bước 4 (QA Gate & nút chỉnh nhanh 1-click): `docs/images/v43_step4_qa_1click.png`
- Bước 5 (Xuất 7 file In 3D + Fusion 360): `docs/images/v43_step5_export_2path.png`
