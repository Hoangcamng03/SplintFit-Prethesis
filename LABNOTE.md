# NHẬT KÝ PHÁT TRIỂN DỰ ÁN (CAPSTONE LAB NOTEBOOK)
## Đề tài: SplintFit Studio — Hệ thống bán tự động thiết kế nẹp cổ tay–cẳng tay 3D cá thể hóa kết hợp Autodesk Fusion 360 (Form / T-Spline)

- **Lĩnh vực:** Kỹ thuật Y sinh (Biomedical Engineering) — Pre-thesis / Hướng tới Capstone Thesis
- **Mục tiêu tổng quát:** Xây dựng phần mềm trực quan, dễ thao tác cho cả **bác sĩ và kỹ thuật viên không chuyên CAD 3D**, giúp chuyển đổi trực tiếp mô hình quét 3D cánh tay (từ KIRI Engine) thành mẫu nẹp 2 mảnh cá thể hóa an toàn và xuất lưới tứ giác chuẩn (**All-Quad Mesh**) để hiệu chỉnh thủ công trong **Autodesk Fusion 360 (chế độ Form / T-Spline)** trước khi in 3D.
- **Chuỗi quy trình kỹ thuật (End-to-End Pipeline):**
  `Quét 3D tay (KIRI Engine) → SplintFit Studio (Xử lý & Tạo hình nẹp) → Autodesk Fusion 360 (Chỉnh Form & Bo mép) → In 3D kiểm thử`
- **Nguyên tắc an toàn cốt lõi:** **Không tự động vá lỗ quét (No Hole Filling)** trên vùng tiếp xúc da để tránh tạo ra bề mặt giả có thể gây cấn hoặc loét tỳ đè.

---

## Mốc 25 — 21/12/2026: Động cơ vỏ hữu cơ 3D trực tiếp (`engine/surface_splint.py`), Đường ghép sóng sin chống trượt, Lưới All-Quad cắt trên bề mặt 3D & Cổng chặn lâm sàng AO Foundation (`Desktop v6.0`)

### 1. Quyết định đã chốt & Việc đã xong
- **Thay thế động cơ đùn vỏ in 3D `.stl` bằng Direct 3D Surface-Offset Organic (`engine/surface_splint.py`):**
  - Đẩy trực tiếp bề mặt giải phẫu 3D ra ngoài (`+clearance + padding + 0,35 mm` bù trước Taubin) kết hợp bo mép 4 lớp, làm mượt bảo toàn thể tích **Taubin Smoothing**, đáy gần khuỷu cắt phẳng chuẩn trục Z (dựng đứng in FDM không cần support), và vùng giữ đặc (`keep-out`) quanh cổ tay, mép viền & cửa ngón cái.
  - Hỗ trợ **4 hình thái lâm sàng** ở Bước 2 (`Open-Thumb Loop`, `Thumb-Free U`, `Thumb Spica`, `Forearm Cuff`), cắt gọn thân ngón cái (`pr > 18 mm`) tránh nhựa leo lên đốt ngón cái (đã kiểm chứng trên `tay2.stl`), mép đầu xa cắt ngang đều dưới khớp MCP.
  - Bổ sung **Đường ghép lượn sóng chống trượt trục (`Sinusoidal Anti-Shear Seam`)** vs. đường thẳng ở Bước 3, và tự động căn hướng tách theo trục lớn giải phẫu quay–trụ.
- **Lưới All-Quad cắt lát trực tiếp trên bề mặt 3D hữu cơ (`_build_surface_quad_cage`):**
  - Khớp 100% với dáng vỏ nẹp (hết hoàn toàn xoắn/hụt ở cổ tay–bàn tay), kèm bộ chọn **Độ thưa/mịn lưới Quad Fusion (`.obj`)** (`12 / 8 / 5,5 mm`) và **Độ thưa/khít lỗ thoáng** (`31 / 25 / 20 mm / Vỏ kín`).
  - Sửa triệt để lỗi dịch chuyển tách mảnh (`Explode`) đẩy ngược vào trong và lỗi tích lũy tọa độ trên `_quad_polydata`; tự động làm mờ vỏ (`22%`) khi bật `Lưới Quad`; sửa lỗi nền đen menu xổ xuống trên Windows 11 Dark Mode, xóa thanh cuộn ngang Bước 3 và bỏ 2 mục dây đai trùng lặp.
- **Cổng chặn lâm sàng AO Foundation (`Clinical Wrist-Crossing Gate`):**
  - Giữ nghiêm nguyên tắc **100% Zero-Touch No Hole Filling** (tuyệt đối không sửa mesh bệnh nhân). Khi bản quét có lỗ thủng/rách vùng cổ tay–bàn tay (`wrist_data_incomplete`), hệ thống **chặn xuất (`BLOCKED`)** và tô đỏ trực tiếp vị trí vết hở trên 3D thay vì tự hạ cấp thành ống bó dưới cổ tay vô nghĩa.

### 2. Trạng thái hiện tại & Kết quả kiểm chứng thực nghiệm
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **PASS 2/2 (`60,34s — OK`)**.
- **Kiểm thử 7 mẫu cánh tay thật (`D:\SplintFit3D\Demo`):**
  - **3/7 mẫu kín cổ tay–bàn tay (`Artec3D_Eva`, `Mesh_Tay_Khoi` khuỷu gập 90°, `tay2`)**: **PASS** (`watertight = True`, `0` điểm chạm da, `P5 = 2,03–2,07 mm`, `.obj` đạt **100% All-Quad**).
  - **4/7 mẫu thủng/rách vùng cổ tay–bàn tay (`tay1`, `tay3`, `tay4`, `tay5`)**: **CHẶN LÂM SÀNG ĐÚNG AN TOÀN** (`7,8–9,0s`), hiển thị viền đỏ đúng lỗ thủng.
- **Benchmark tải nặng & đa hình thái:** Đã chạy thật và lưu tại `docs/STRESS_TEST_REPORT.md` (9 kịch bản nhiễu/lỗ/xoay/tỉ lệ) và `docs/MULTI_HAND_BENCHMARK.md` (9 mẫu thật + tổng hợp).

### 3. Nghi vấn / Rủi ro đang mở
- Trên các ca có cửa ngón cái (`Artec Eva`, `Mesh_Tay_Khoi`, `tay2`), 1 hàng chuyển tiếp ngay cửa ngón cái có `Quad AR max > 3,0` (QA Gate hiện đúng `PASS_WITH_WARNINGS`); `AR trung bình = 1,33–1,37`.
- Chưa có dữ liệu in thử vật lý (PLA/PETG), kiểm thử cơ tính và kiểm chứng Convert `.obj` trực tiếp trên Autodesk Fusion 360.

### 4. Bước tiếp theo (Giai đoạn Thesis)
- Nghiên cứu kỹ thuật **Non-Contact Relief Window / Outward Bridge** (xử lý lỗ quét nhỏ `≤ 20 mm` ở tầng vỏ nẹp mà không sửa mesh bệnh nhân).
- In thử mẫu vật lý `v6.0`, đo sai số bản in, đánh giá biên độ vận động (gập MCP 90°, đối chiếu ngón cái, gập khuỷu) và thử nghiệm cơ học.

---

## Mốc 24 — 20/12/2026: Thử nghiệm A/B lưới Voronoi UV (`engine/voronoi_uv.py`) vs. Lưới tổ ong bo tròn đều & Bổ sung cảnh báo chống chỉ định phù nề cấp (`Desktop v5.0`)

### 1. Bối cảnh & Quyết định kỹ thuật
Phát triển thử nghiệm module lưới **Voronoi mật độ biến thiên trên không gian UV độ dài cung thực (`engine/voronoi_uv.py`)** từ file tham khảo `holes_uv.py` (Shapely 2.1 Constrained Delaunay, `rib ≥ 4,2 mm`, `margin ≥ 6,5 mm`) và tiến hành so sánh đối chứng A/B trực tiếp với **lưới lục giác bo tròn so le đều (`v4.9`)**:
- **Kết quả đối chứng A/B:**
  - *Voronoi ngẫu nhiên:* Chạy chậm hơn ~2,2× (`92s` vs `42s` trên unit test), các ô 4–6 cạnh không đều nhau gây cảm giác lộn xộn về thẩm mỹ và làm giảm chỉ số khoảng chừa tối thiểu trên tay thật (`PIA min`: `0,846` vs `1,473 mm` trên `Artec Eva`).
  - *Lưới lục giác bo tròn so le đều (có lọc `_cell_ok()`):* Cân xứng thẩm mỹ rõ rệt, chạy nhanh gấp đôi, ôm sát đều (`95%` mặt trong ở `2,02–2,28 mm`), đạt **`PASS` toàn diện** trên tay trái thật `Hand & Forearm Full`.
- **Quyết định kỹ thuật:** Giữ **lưới lục giác bo tròn so le đều** làm mặc định sản xuất cho `Desktop v5.0`, lưu `engine/voronoi_uv.py` như nhánh thử nghiệm nghiên cứu (kích hoạt qua `hole_style='voronoi'` khi cần so sánh cơ học trong Thesis), đồng thời tích hợp **cảnh báo chống chỉ định phù nề cấp** lên giao diện, báo cáo QA và `docs/DESIGN_RATIONALE.md`.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** Đạt `OK` toàn bộ (vỏ kín 100% `watertight`, `0` cạnh non-manifold, `0` điểm chạm da, xuất đủ 7 file STL + OBJ All-Quad + JSON).
- **Kiểm chứng trực quan 2 mặt (`docs/images/v43_step2_dorsal.png`, `v43_step2_palmar.png`):** Lưới lục giác đều gọn gàng trên cả 2 mảnh Carbon & Titan, đường viền mặt mu/mặt lòng độc lập chuẩn AO Foundation, ôm sát giải phẫu cổ tay–bàn tay.

### 3. Nghi vấn / Rủi ro đang mở
- Lưới Voronoi bo góc (`rib ≥ 4,2 mm`, dày `3,5 mm`) đã được kiểm chứng hình học và topo kín 100% trên 6 dáng tay, nhưng vẫn cần **in thử vật lý (PLA/PETG)** để kiểm tra độ bền uốn thực tế, độ vừa khi gập MCP 90° / đối chiếu ngón cái / gập khuỷu, và kiểm thử Convert `.obj` trong Autodesk Fusion 360.

### 4. Bước tiếp theo cần làm ngay
- In mẫu thử STL `v5.0` để đo kiểm vật lý và kiểm tra đeo thử trên người khỏe mạnh (gập MCP 90°, đối chiếu ngón cái, gập khuỷu, không cấn mỏm trâm).
- Nạp `.obj` All-Quad vào Fusion 360 Form để đo độ lệch sau Convert T-Spline cho bảng kết quả báo cáo Pre-thesis.

---

## Mốc 23 — 20/12/2026: Hoàn thiện trọn bộ hạng mục hình học P0 (`GEO-01 → GEO-07`) — Đường viền Mặt mu/Mặt lòng độc lập chuẩn AO Foundation, Cửa ngón cái cong giải phẫu & Lọc lỗ biến dạng (`Desktop v4.9`)

### 1. Bối cảnh & Quyết định kỹ thuật
Tiếp thu đầy đủ đánh giá chi tiết về chất lượng lâm sàng vùng bàn tay–cửa ngón cái và triển khai đồng bộ toàn bộ 7 hạng mục ưu tiên **P0 (`GEO-01 → GEO-07`)** trên lõi hình học hiện hành ([cast_template.py](file:///D:/SplintFit3D/App/engine/cast_template.py), [geometry.py](file:///D:/SplintFit3D/App/engine/geometry.py)):
1. **`GEO-01` & `GEO-02` — Cửa mở ngón cái cong giải phẫu mượt & xóa phần nhô bất thường:**
   - Thay thế cầu nhựa mảnh dễ sinh mỏm nhọn/mỏm đen kẽ ngón cái bằng **đường mở cong bậc C² liên tục** từ nếp cổ tay vòng qua gốc ngón cái và nối mượt lên biên bàn tay; kết hợp **3× độ phân giải dọc (`nv = 12`)** và **bo vát tròn 3D 4 lớp (`3D Rolled Edges`)** ở cả mép trong tiếp xúc da lẫn mép ngoài.
   - Siết chặt độ ôm giải phẫu vùng cổ tay–bàn tay (bỏ cộng dồn offset phồng `wrist_relief 0,7 + thumb_flare 1,4` và giảm `gaussian sigma 1,4 → 0,55`): **95% toàn bộ mặt trong nẹp ôm đều sát da trong khoảng `2,02–2,28 mm`** (`real_min = 1,29–1,39 mm`, xóa sạch tai nhựa loe ở cạnh ngón út).
2. **`GEO-03` — Đường viền đầu xa độc lập Mặt mu (`Dorsal`) vs. Mặt lòng (`Volar`) theo AO Foundation:**
   - **Mặt mu (`Dorsal trimline`):** Dừng gọn ngay dưới các khớp bàn–ngón tay (MCP), vát nhẹ `10 mm` về phía trụ (ngón út).
   - **Mặt lòng (`Volar trimline`):** Hạ thấp hơn mặt mu (`7 mm` giữa lòng bàn tay — dưới nếp gấp lòng bàn tay xa để người đeo nắm tay tự do) và bo cong hạ `14 mm` quanh gò ngón cái (*thenar eminence*), gặp khớp tuyệt đối với mặt mu tại cạnh ngón út (`10 mm`) để xóa sạch tai nhựa thừa.
3. **`GEO-04` & `GEO-05` — Khe ghép đồng đều & Lọc tự động lỗ thông khí biến dạng:**
   - Bổ sung bộ lọc hình học `_cell_ok()` trong `_tiles()` kiểm tra kích thước thực tế từng ô lỗ tại bán kính địa phương `r(z)`: tự động giữ đặc nhựa bất kỳ ô nào `< 11,5 mm` hoặc có tỷ lệ biến dạng `> 1,55` tại vùng cổ tay/cận biên.
4. **`GEO-06` & `GEO-07` — Khe neo dây đai chuyên dụng & Kiểm tra khoảng chừa theo 4 vùng giải phẫu:**
   - Giữ hệ thống 3 rãnh neo dây Velcro chuyên dụng trên thanh viền bên (không dùng lỗ thoáng làm khe dây) và bổ sung bảng `anatomical_clearance_mm` (`proximal_min`, `mid_forearm_min`, `wrist_min`, `palm_min`) vào báo cáo kỹ thuật.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 2 tests in 43.119s — OK`** (100% kín vỏ `watertight`, `0` cạnh non-manifold, `0` tam giác suy biến, `0` điểm chạm thành).
- **Kiểm chứng trực quan 4 góc (`docs/images/v43_step2_dorsal.png`, `v43_step2_palmar.png`, cận cảnh kẽ ngón cái & cạnh quay):** Xác nhận mặt lòng hạ thấp đúng trước nếp gấp bàn tay và ôm cong quanh gò ngón cái, hết sạch mỏm đen kẽ ngón cái, hết mép gợn sóng và hết lỗ nhỏ bị kéo dẹt gần cổ tay.
- **Multi-Hand Benchmark (`docs/MULTI_HAND_BENCHMARK.md`):** Cập nhật đầy đủ số liệu cho 6 dáng tay / 7 ca kiểm thử trên bản `v4.9`.

### 3. Nghi vấn / Rủi ro đang mở
- Toàn bộ tiêu chí hình học P0 (`GEO-01 → GEO-07`) đã đạt kiểm chứng số & trực quan 3D; bước kiểm chứng thực nghiệm vật lý (`GEO-10`: kiểm mẫu STL trong slicer, in 3D thử đeo, đo sai số và Convert `.obj` trong Fusion 360) cần thực hiện trên máy in/Fusion thực tế của phòng lab.

### 4. Bước tiếp theo cần làm ngay
- Nạp cặp STL `v4.9` vào slicer để kiểm tra hướng in/support và in mẫu thử; nạp cặp `.obj` All-Quad vào Fusion 360 Form đo độ lệch sau Convert T-Spline để hoàn thiện bảng kết quả Pre-thesis.

---

## Mốc 22 — 18/12/2026: Nâng cấp hình dáng lưới mở kiểu ActivArmor (`Open-Web Lattice`), Khung viền đặc gọn `8,5 mm` & Vòng cổ tay đặc gia cường (`Desktop v4.8`)

### 1. Bối cảnh & Quyết định kỹ thuật
Lấy cảm hứng từ cấu trúc nẹp 2 mảnh lưới mở thương mại **ActivArmor** nhằm tăng mạnh độ thoáng khí, giảm trọng lượng và nâng độ hoàn thiện thẩm mỹ y tế nhưng vẫn đảm bảo điều kiện bền khi in 3D FDM phòng lab:
1. **Kiến trúc lưới mở ActivArmor-style (`engine/cast_template.py`):**
   - Thiết kế lại `_tiles()` với **khung viền đặc gọn liên tục (`~8,5 mm`)** ở 2 đầu gần/xa và 2 đường khe tách (tích hợp khe luồn dây đai ngay trên thanh viền bên mà không cắt ngang lưới bằng dải đặc thô).
   - Phủ toàn bộ thân cẳng tay bằng **lưới lục giác bo tròn mở thoáng so le** (`hole_pitch_mm = 16,5 mm`, `hole_ratio = 0,68`, bề rộng thanh giằng `~5,3 mm` — đạt mức `84 lỗ` đều trên mẫu tay thật `Artec Eva`).
   - Bổ sung **ràng buộc cứng bề rộng thanh giằng FDM (`≥ 4,0 mm`)** trong `validate_cast_parameters()` để ngăn người dùng chỉnh lưới quá mảnh gây gãy lớp in.
2. **Vòng cổ tay–bàn tay đặc gia cường (`Solid Wrist–Palm Stabilization Cuff`) & Cửa ngón cái gọn `18°`:**
   - Khi kiểm ảnh 2 mặt, phát hiện 2 lỗ bị kéo dẹt ở vùng vát chéo mu bàn tay → khóa trọn vùng cổ tay–bàn tay trên khớp cổ tay thành **vòng cổ tay đặc gia cường liền lạc**, vừa xóa sạch lỗ biến dạng vừa tối đa hóa độ cứng chống uốn cổ tay.
   - Sửa lỗi reset `_reset_safe_sliders()` để giữ đúng cửa mở ngón cái gọn **`18°` mỗi mảnh / `30 mm`** ngay khi tự động nạp scan.
   - Dịch tâm vòm cửa ngón cái lên đúng vị trí tách giải phẫu (`t_z0 - 2 mm`, thay vì `t_z0 - 9 mm`) và làm phẳng bậc nhảy bán kính `22 mm` ngay tại lát cắt tách `z_split` để triệt tiêu hoàn toàn cánh nhựa nhọn chìa ngang ngón cái mặt lòng.
3. **Giao diện mặc định `Desktop v4.8` (`desktop/main_window.py`):**
   - Đặt **`Lưới mở ActivArmor (16,5 mm / 0,68)`** làm mặc định ở Bước 3, giữ nguyên các lựa chọn `Thoáng vừa` & `Vỏ kín`, đồng thời giữ file `.obj` cho Fusion 360 Form **100% All-Quad trơn không lỗ**.
   - Nâng cấp `thicken_patch()` lên **bo vát tròn 3D 4 lớp (`3D Rolled Medical Edges`)** ở cả mép trong tiếp xúc da và mép ngoài trên toàn bộ biên vỏ & lỗ thoáng; kết hợp **12 vòng bo góc chu vi ngoài 2D `(u, v)`**, **3× độ phân giải dọc (`nv = 12`)** tại vùng cổ tay–ngón cái và khóa sàn khoảng chừa 100% toàn vỏ (xóa hoàn toàn vết khuyết chữ V mặt lòng); đổi bảng màu thiết bị y tế kiểu ActivArmor (**Than chì Carbon `#1E293B` + Xám Titan `#64748B`** trên chi quét **da sáng ấm `#F5D0B5` đặc 100%**), thêm nút **`Vỏ mờ` (X-Ray)** và cấu hình camera mặc định **tự dựng đứng cánh tay** ngay khi nạp scan.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 2 tests in 44.580s — OK`** (vỏ lưới mở đạt 100% kín `watertight`, `0` cạnh non-manifold, `0` tam giác suy biến, `1` thành phần liên thông).
- **Kiểm chứng trực quan 2 mặt (`docs/images/v43_step2_dorsal.png`, `v43_step2_palmar.png`, `v43_step4_qa_1click.png`, `v43_step5_export_2path.png`):** Xác nhận 84 lỗ lục giác bo tròn đều tăm tắp dọc cả mặt mu và mặt lòng cẳng tay, vòng cổ tay–bàn tay đặc liền lạc không còn lỗ kéo dẹt, cửa ngón cái `18°` ôm sát gọn gàng.
- **Multi-Hand Benchmark (`docs/MULTI_HAND_BENCHMARK.md`):** Cập nhật đầy đủ số liệu cho 6 dáng tay / 7 ca kiểm thử trên bản `v4.8`.

### 3. Nghi vấn / Rủi ro đang mở
- Lưới mở thanh giằng `~5,3 mm` (dày `3,5 mm`) đã được kiểm chứng hình học và an toàn topo 100%, nhưng vẫn cần **in thử vật lý bằng PLA/PETG** để kiểm tra độ bền uốn thực tế và độ sạch của thanh giằng (không bị sờn nhựa gây cấn da).

### 4. Bước tiếp theo cần làm ngay
- In thử mẫu nẹp STL `v4.8` (lưới mở ActivArmor-style, dày `3,5 mm`) để đo kiểm sai số vật lý & cảm giác đeo thực tế, song song kiểm thử Convert `.obj` All-Quad trong Autodesk Fusion 360.

---

## Mốc 21 — 18/12/2026: Gia cường đặc ngang khớp cổ tay, Chuẩn hóa chỉ số lâm sàng Bước 4–5 & Bảng truy vết căn cứ khoa học (`Desktop v4.7`)

### 1. Bối cảnh & Quyết định kỹ thuật
Chuẩn hóa triệt để nguyên tắc *"mọi chi tiết và thông số trên app đều phải có lý do khoa học/lâm sàng rõ ràng"* trước buổi bảo vệ Pre-thesis:
1. **Gia cường đặc ngang khớp cổ tay (`engine/cast_template.py`):**
   - Bổ sung tham số `solid_v_band` (`±14 mm` quanh tâm khớp cổ tay) vào `_tiles()` để **không đục lỗ thông khí ngang vùng khớp quay–cổ tay** (vùng chịu mô-men uốn chính khi bất động), đồng thời vẫn giữ lưới nền `.obj` cho Fusion Form 100% All-Quad trơn sạch.
   - Thu gọn góc khoét cửa ngón cái mặc định từ `34° / 34 mm` xuống **`18° mỗi mảnh / 30 mm`** (`Nhỏ 14° / Vừa 18° / Rộng 24°`) sau khi rà soát hình ảnh trực quan để không khoét quá sâu vào lòng/mu bàn tay gây lỏng bất động cổ tay.
2. **Tách bạch chỉ số lâm sàng (Bước 4) vs. chỉ số CAD (Bước 5) (`desktop/main_window.py`):**
   - Đổi ô KPI thứ 2 ở Bước 4 từ `Lưới Quad (Fusion)` (không có ý nghĩa lâm sàng) sang **`Độ dày thành nẹp (3,5 mm)`**, cập nhật ô 3 thành **`Lỗ thoáng / Dây đai (28 lỗ • 3 dây 20 mm)`**.
   - Chuyển chỉ số **`Lưới Quad (.obj cho Fusion Form): 1,216 ô tứ giác`** sang **Bước 5**, giải thích rõ chỉ file **`.obj` 100% All-Quad** mới dùng được lệnh `Convert → Quad Mesh to T-Splines` trong Fusion 360 (file `.stl` tam giác dùng in 3D trực tiếp).
   - Đổi nhãn 3D `3. Splint Side` → **`Split Axis`** (ASCII chuẩn không rớt dấu trên VTK) và chỉ hiển thị ở Bước 2 (tự ẩn ở Bước 3–5).
   - Bổ sung **tooltip căn cứ khoa học & lâm sàng** cho toàn bộ thông số ở Bước 3.
3. **Bảng truy vết thiết kế 1–1 (`docs/DESIGN_RATIONALE.md`):**
   - Lập bảng đối chiếu toàn bộ 11 thông số cốt lõi & 7 thành phần giao diện với lý do giải phẫu/cơ sinh học, trích dẫn y văn (AO Foundation, Servi et al. 2024, y văn in 3D FDM) và ghi rõ phần giả định kỹ thuật nguyên mẫu cần thử nghiệm vật lý.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 2 tests in 25.150s — OK`**.
- **Multi-Hand Benchmark (`docs/MULTI_HAND_BENCHMARK.md`):** 6 mẫu / 7 ca đều hoạt động ổn định; vùng cổ tay đã chuyển sang dải nhựa đặc gia cường (`Artec Eva`: `34 → 28 lỗ`, `Hand & Forearm Full`: `40 → 32 lỗ`, `PIA min` giữ nguyên `1,384–1,967 mm`).
- **Kiểm chứng trực quan 2 mặt (`docs/images/`):** Đã mở kiểm trực tiếp cả 4 ảnh (`v43_step2_dorsal.png`, `v43_step2_palmar.png`, `v43_step4_qa_1click.png`, `v43_step5_export_2path.png`) — xác nhận dải đặc cổ tay liền lạc cả 2 mặt mu/lòng, nhãn `Split Axis` chỉ hiện ở Bước 2, 4 ô KPI Bước 4 rõ ràng và số ô Quad `.obj` nằm đúng Bước 5.

### 3. Nghi vấn / Rủi ro đang mở
- Các con số nguyên mẫu (`3,5 mm`, `Wrist Relief +0,7 mm`, `rim_flare 1,6 mm`, dải đặc cổ tay `±14 mm`) đã được kiểm chứng hình học nhưng vẫn cần **in thử vật lý & thử nghiệm uốn/độ vừa** trước khi kết luận lâm sàng.

### 4. Bước tiếp theo cần làm ngay
- In thử mẫu nẹp từ cặp STL xuất ra (`3,5 mm`, có dải đặc cổ tay) và thực hiện kiểm thử Convert `.obj` sang T-Spline trên Autodesk Fusion 360 để hoàn thiện bảng số liệu thực nghiệm Pre-thesis.

---

## Mốc 20 — 18/12/2026: Tối ưu thoải mái cổ tay (`Exact Skin-Clearance Floor` + `Wrist Relief`), Độ dày chuẩn lâm sàng `3,0–4,0 mm`, Ẩn dây đai 3D mặc định & Benchmark 6 dáng tay (`Desktop v4.6`)

### 1. Bối cảnh & Quyết định kỹ thuật
Tiếp thu 5 yêu cầu hoàn thiện trực tiếp từ người dùng nhằm nâng độ thoải mái tiếp xúc da, chuẩn hóa thông số kỹ thuật theo tài liệu lâm sàng và kiểm chứng ổn định đa hình dạng:
1. **Ẩn mô phỏng dây đai 3D mặc định (`desktop/main_window.py`):**
   - Đặt `chk_straps = False` theo mặc định để khung nhìn 3D giữ dáng nẹp gọn thoáng, dễ quan sát trực tiếp vùng tiếp xúc cổ tay và lỗ ngón cái; các khe luồn dây đai trên STL vẫn được giữ đầy đủ và người dùng vẫn có thể bật `Dây đai 3D` khi cần trình diễn.
2. **Chống cấn thịt / cứa da vùng cổ tay & mặt trong (`engine/cast_template.py`):**
   - Khôi phục ràng buộc **bao ngoài dương** (`radii = max(raw, smooth)`) khi làm mượt dọc trục để tuyệt đối không làm co bề mặt nẹp lấn vào da tại vùng cong cổ tay–mỏm trâm quay/trụ.
   - Bổ sung **đệm thoải mái vùng cổ tay (`Wrist Comfort Relief`)** tăng `+0,7 mm` theo phân bố Gauss quanh vùng cổ tay/mỏm trâm và tăng mặc định loe mép chống cứa `rim_flare_mm` từ `1,4 mm → 1,6 mm`.
   - Áp dụng **sàn khoảng chừa chính xác theo từng đỉnh (`Exact Per-Vertex Skin-Clearance Floor`)**: đo khoảng cách thực `d_real` từ từng đỉnh mặt trong tới bề mặt scan và đẩy ra ngoài bất kỳ đỉnh nào thấp hơn `clearance_mm` (`+0,15 mm` biên an toàn), loại bỏ hoàn toàn tình trạng phạm thịt cục bộ.
3. **Chuẩn hóa độ dày thành nẹp theo quy chuẩn lâm sàng in 3D FDM (`engine/geometry.py`, `engine/cast_template.py`, `desktop/main_window.py`):**
   - Nâng độ dày mặc định từ `3,0 mm → 3,5 mm` (mức an toàn trong dải `3,0–4,0 mm` cho nẹp cổ tay in 3D có lỗ thoáng); các nút cài sẵn độ cứng chuyển sang **`Nhẹ (3,0 mm)` / `Tiêu chuẩn (3,5 mm)` / `Tăng cứng (4,0 mm)`**.
   - Siết kiểm tra thông số trong `validate_cast_parameters(p)` (chặn độ dày `< 3,0 mm` khi bật lỗ thoáng) và bổ sung tiêu chí `wall_thickness_clinical` (`3,0–5,0 mm`) vào QA Gate.
4. **Rà soát toàn bộ thông số & Kiểm thử đa hình dạng (`tests/multi_hand_benchmark.py`, `docs/MULTI_HAND_BENCHMARK.md`):**
   - Xây dựng và chạy bộ kiểm thử không chạm (zero-click auto-import) trên **6 mô hình tay/cẳng tay khác nhau (7 ca kiểm thử)**: tay phải đầy đủ (`Artec3D_Eva_Arm_arm.stl`), tay trái đầy đủ (`Hand and Forearm - Full.stl`), chỉ cẳng tay (`Printables_JustForearm.stl`), tay ngắn từ máy quét thật sai đơn vị `cm` (`Revopoint_MIRACO_HandWrist.obj` ở cả tỷ lệ gốc `1.0` và quy đổi `cm→mm`), cùng 2 mẫu kiểm chuẩn tổng hợp.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 2 tests in 25.649s — OK`** (toàn bộ luồng nạp scan, dựng nẹp, QA Gate, xuất 7 file STL/OBJ/JSON đều đạt).
- **Multi-Hand Benchmark (`docs/MULTI_HAND_BENCHMARK.md`):**
  - `Artec3D_Eva_Arm_arm.stl` (Tay phải đầy đủ): `PASS_WITH_WARNINGS (15,21s)` | `Tay phải` | `len = 248,0 mm` | `PIA min = 1,384 mm` (tăng mạnh so với `0,78 mm` trước đó) | `Quad AR = 3,437` | `3,5 mm, 34 lỗ`.
  - `Hand and Forearm - Full.stl` (Tay trái đầy đủ): `PASS_WITH_WARNINGS (16,46s)` | `Tay trái` | `len = 277,0 mm` | `PIA min = 1,928 mm` (đạt chuẩn `≥ 1,5 mm`) | `Quad AR = 3,546` | `3,5 mm, 40 lỗ`.
  - `Printables_JustForearm.stl` (Cẳng tay–cổ tay): **`PASS (5,35s)`** | `len = 136,0 mm` | `STL min = 1,75 mm` | `PIA min = 1,967 mm` | `Quad AR = 2,001`.
  - `Revopoint_MIRACO_HandWrist.obj`: Tự động **chặn đúng (`BLOCKED/REJECTED`)** khi giữ nguyên đơn vị `cm` (`15,8 mm`), và dựng thành công khi quy đổi `×10` sang `mm` (`158 mm`, `Tay phải`, `PIA min = 1,302 mm`).
  - `synthetic_hand_envelope_mm.stl` & `synthetic_forearm_mm.obj`: đều **`PASS`** (`PIA min = 1,943–1,947 mm`, `Quad AR = 1,419–1,531`).
- **Kiểm chứng trực quan 2 mặt (`docs/images/v43_step2_dorsal.png`, `v43_step2_palmar.png`, `v43_step4_qa_1click.png`, `v43_step5_export_2path.png`):** Khung 3D gọn sạch không vướng dây đai mặc định, mép cổ tay và lỗ ngón cái thoáng mượt không phạm da, `Độ hở mặt trong: 2,0–4,6 mm`, thanh công cụ đáy không còn bị cắt chữ.

### 3. Nghi vấn / Rủi ro đang mở
- Ở chế độ có lỗ xỏ ngón cái (v4.0), chỉ số `STL min` đo bằng khoảng cách tới toàn bộ lưới scan (bao gồm thân ngón cái chui qua lỗ oval) có thể hiện gần `0,01–0,09 mm` tại viền lỗ, trong khi vùng cẳng tay–cổ tay–lòng bàn tay đã được khóa sàn `≥ 1,5 mm` (`PIA min = 1,38–1,93 mm`).
- Các thông số `3,5 mm`, `Wrist Relief +0,7 mm`, `rim_flare 1,6 mm` đã được kiểm chứng về mặt hình học trên 6 dáng tay nhưng vẫn cần **in thử vật lý và đánh giá độ vừa/độ bền cơ học** trước khi dùng lâm sàng.

### 4. Bước tiếp theo cần làm ngay
- In thử mẫu nẹp từ cặp STL xuất ra (`3,5 mm`) để đo kiểm sai số vật lý so với bản thiết kế và đánh giá cảm giác đeo thực tế tại cổ tay & gốc ngón cái.
- Nhập cặp OBJ All-Quad vào Autodesk Fusion 360 Form (T-Spline) để đo trực tiếp độ lệch sau chuyển đổi và hoàn thiện bảng số liệu cho báo cáo Pre-thesis.

---

## Mốc 19 — 18/12/2026: Tích hợp Hệ thống dây đai cố định (`Closure System`, 2–4 dây Velcro 3D), Tự nhận diện Tay phải/Tay trái & Chuẩn hóa mốc giải phẫu (`Desktop v4.5`)

### 1. Bối cảnh & Quyết định kỹ thuật
Tham chiếu nguyên tắc bất động của **AO Foundation**, cấu trúc nẹp hai mảnh **ActivArmor** và quy trình ba dây đai trong nghiên cứu **Servi et al. (2024)** (*Annals of 3D Printed Medicine*):
1. **Hệ thống dây đai cố định (`Closure System` — Phương án A cho Pre-thesis):**
   - Bổ sung cấu hình **Số dây đai Velcro (`2 / 3 / 4 dây`, mặc định `3 dây`)** và **Chiều rộng dây (`15 / 20 / 25 mm`, mặc định `20 mm`)** trong `engine/geometry.py`, `engine/cast_template.py` và Bước 3 `desktop/main_window.py`.
   - Tự động tạo dải nhựa đặc gia cường + khe luồn dây chuẩn kích thước (cộng dung sai `2 mm`), bảo đảm lỗ thông khí không cắt ngang vùng dây đai, không có chi tiết nhô vào mặt trong tiếp xúc da (`inward_protrusions = False`), và tự động hạ dây cổ tay xuống dưới cửa mở ngón cái.
   - Hiển thị trực quan **3 dây đai Velcro 3D (`Dây đai 3D`)** ôm ngoài 2 mảnh nẹp trên khung 3D và lưu đầy đủ `closure_system` vào `holes_spec.json` & `qa_report.json` để dễ tái tạo sau khi chỉnh trên Fusion 360.
2. **Hoàn thiện giải phẫu bàn tay & Tự nhận diện Tay phải / Tay trái:**
   - Tự động nhận diện `Tay phải` / `Tay trái` theo quy tắc bàn tay phải 3D (xác minh đúng 100% trên cả `Artec3D_Eva_Arm_arm.stl` → `Tay phải` và `Hand and Forearm - Full.stl` → `Tay trái`).
   - Vát chéo sinh lý `12 mm` phía ngón út né toàn bộ khớp 4 ngón, khép kín cầu nhựa ~11 mm tại kẽ ngón cái–ngón trỏ và loe viền lỗ ngón cái `+2,2 mm` ra ngoài.
3. **Chuẩn hóa mốc giải phẫu & thuật ngữ nghiên cứu:**
   - Đổi nhãn 3D sang **`1. Proximal`**, **`Wrist`** (vòng tím riêng tại cổ tay giải phẫu), **`2. Distal`**; đổi thuật ngữ sang *"Vùng thiết kế đề xuất"* / *"Vị trí cửa mở đề xuất"* và hiển thị song song chiều dài nẹp vs. chiều dài scan gốc.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 2 tests in 10.670s — OK`** (đã kiểm thử cả chuyển đổi 3 dây/20 mm ↔ 4 dây/25 mm, xuất `closure_system` trong `holes_spec.json` và `inward_protrusions = False`).
- **Kiểm chứng trực quan 2 mặt + dây đai 3D (`docs/images/`):** Xác nhận 3 dây Velcro ôm ngoài gọn tại `[44,6; 124,0; 188,5] mm`, 3 mốc giải phẫu rõ ràng, nhận diện đúng `Tay phải`.

---

## Mốc 18 — 18/12/2026: Hoàn thiện toàn bộ hạng mục P0 Pre-thesis (`Desktop v4.4`) — Sửa Quad AR bằng Arc-Length, QA Gate 2 tầng (STL vs OBJ), Cảnh báo sai đơn vị & Đồng bộ tài liệu

### 1. Bối cảnh & Quyết định kỹ thuật
Tiếp thu đầy đủ rà soát 20 nhược điểm (ưu tiên toàn bộ nhóm 🔴 **P0**) dưới góc độ thiết bị y tế và đảm bảo chất lượng phần mềm:
1. **Xử lý tận gốc lỗi `Quad AR = 78,8` & `PIA min = 0,22 mm` ở chế độ v4.0 (`engine/cast_template.py`):**
   - Chẩn đoán nguyên nhân: Lấy mẫu đều theo góc `θ` trên vùng lòng bàn tay dẹt/phình gò cái tạo ra các ô cạnh `0,42 mm` xen kẽ `18,28 mm`.
   - **Giải pháp:** Áp dụng **tái tham số hóa theo độ dài cung (Arc-length reparameterization)** cho từng hàng của lưới điều khiển All-Quad trước khi chạy bù co PIA (vẫn giữ nguyên ngưỡng kiểm định `< 3.0`, tuyệt đối không hạ ngưỡng giả).
2. **Hệ thống QA Gate 2 tầng nhất quán (`engine/geometry.py`, `desktop/main_window.py`, `tests/stress_benchmark.py`):**
   - Tách rành mạch **lỗi chặn xuất (`blocking`)** (thiếu bề mặt, vỏ không kín, điểm scan trong thành, giao 2 mảnh, sai đơn vị `m/cm`, lệch chu vi thước dây → khóa `export_ready = False`) và **cảnh báo tư vấn (`WARNING`)** tách riêng cho **STL** (`stl_qa_passed`) vs **OBJ Fusion** (`obj_qa_passed`).
   - Chuẩn hóa phân loại kết quả trong `qa_report.json` và `stress_benchmark.py` thành **`PASS` / `PASS_WITH_WARNINGS` / `BLOCKED` / `REJECTED`** (chấm dứt tình trạng ghi `PASS` khi chỉ số OBJ vượt ngưỡng).
3. **Cảnh báo đơn vị, ngôn ngữ nghiên cứu & chỉnh thủ công (`desktop/main_window.py`, `docs/USER_GUIDE.md`):**
   - Thêm kiểm tra kích thước bất thường (`< 80 mm` hoặc `> 950 mm`) ngay ở Bước 1 để phát hiện sai đơn vị `m/cm`.
   - Thêm ô **`Dịch lỗ ngón cái (từ đầu bàn tay, mm)`** ngay ở Bước 2 để chỉnh thủ công vị trí cửa ngón cái.
   - Đổi toàn bộ nhãn cài sẵn Bước 3 sang ngôn ngữ **thông số hình học nghiên cứu** kèm đơn vị & tooltip giải thích đủ 10 thông số; giải thích rõ sự khác biệt giữa **STL (đã có độ dày & lỗ)** và **OBJ (chỉ mặt trong không lỗ, không độ dày)** ở Bước 5 và xóa triệt để thanh cuộn ngang Bước 5.
   - Đồng bộ toàn bộ [docs/USER_GUIDE.md](docs/USER_GUIDE.md) theo đúng giao diện và gói xuất 7 file `v4.4`.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 2 tests in 10.352s — OK`** (gồm luồng 5 bước, 100% All-Quad, T07 phát hiện sai đơn vị `0.001x`, T16 QA chặn xuất khi lệch chu vi, T17 tính lặp lại 0,000 mm sai lệch).
- **Stress Benchmark 9 kịch bản (`docs/STRESS_TEST_REPORT.md`):**
  - `Baseline (Artec Eva v4.0)`: `Max Quad AR` giảm **22 lần** từ `78,848` → **`3,596`** (`p95 = 1,97`), `PIA min` tăng từ `0,223 mm` → **`1,033 mm`**, phân loại trung thực **`PASS_WITH_WARNINGS`** (`STL: PASS / OBJ: WARN`).
  - Xoay trục `10° / 20°` bất biến 100% (`1,033 mm | 3,596 AR`); đục lỗ giả `10 mm` bị từ chối an toàn sau **`0,24s`** (*No Hole Filling*).
- **Kiểm chứng ảnh chụp trực quan 2 mặt (`docs/images/`):** Xác nhận nhãn `Desktop v4.4 • Research Prototype`, huy hiệu `Đạt` / `Cảnh báo` tách bạch ở Bước 4 và Bước 5 không còn tràn ngang.

### 3. Hạn chế còn tồn đọng cho giai đoạn tiếp theo (P1/P2)
- Chưa đo trực tiếp sai lệch sau `Convert → T-Splines` trên Autodesk Fusion 360 thật và chưa có mẫu in 3D vật lý + dữ liệu quét KIRI đa dạng (thuộc công việc thực nghiệm vật lý tại phòng lab trước khi nộp báo cáo).
- Trên chế độ v4.0 (có cửa ngón cái), còn `7` ô Quad sát góc chuyển gò cái có `AR` từ `3,0–4,3` và 1 điểm cục bộ `0,91–1,03 mm` (đã cảnh báo rõ trên QA Gate để người dùng kiểm tra khi đưa sang Fusion).

---

## Mốc 17 — 16–18/12/2026: Hoàn thiện v4.3 — Sửa tâm vòm ngón cái (`t_z0 - 10 mm`), Vành đặc gia cường & Tối ưu giao diện cho người không chuyên

### 1. Bối cảnh & Quyết định kỹ thuật
Sau khi xoay kiểm tra mặt đối diện (mặt lòng bàn tay) của `Artec3D_Eva_Arm_arm.stl` ở bản v4.2, phát hiện 3 điểm cần hoàn thiện ngay:
1. **Lệch vị trí vòm mở ngón cái về phía ngón tay:** Tâm vòm mở trước đó đặt tại `t_z0 + 6 mm` (`19,9 mm` từ đầu bàn tay) làm khoét hở khoảng xám giữa ngón cái và ngón trỏ. → **Giải pháp:** Dời tâm vòm mở lùi về đúng gốc ngón cái (`t_z0 - 10 mm`, `~35,9 mm`), giúp thanh ôm lòng bàn tay khép kín khít ngay sát gốc 4 ngón.
2. **Lỗ thoáng khí sát viền cửa ngón cái:** Tự động chừa **vành nhựa đặc 100%** xung quanh vùng cửa mở ngón cái (`solid_uv_box` trong `engine/cast_template.py`), giảm từ `36 → 34 lỗ` nhưng tăng độ bền cầu nhựa quanh ngón cái khi in 3D.
3. **Đơn giản hóa giao diện cho Bác sĩ & Kỹ thuật viên không chuyên CAD (`desktop/main_window.py`, `engine/geometry.py`):**
   - Bước 2: Thay dropdown `Cạnh phải (+90°) / Cạnh trái (-90°)` bằng nút 1-click **`Cỡ lỗ xỏ ngón cái: Nhỏ / Vừa / Rộng`** và nút **`⇄ Đổi bên lỗ ngón cái`**.
   - Bước 4: Đưa hộp **`Chỉnh nhanh độ ôm khít (1 lần bấm)`** (`Siết ôm 1,3 mm` / `Tiêu chuẩn 2,0 mm` / `Nới rộng 3,5 mm`) lên ngay đầu trang và việt hóa toàn bộ bảng kiểm tra an toàn sang ngôn ngữ lâm sàng dễ hiểu.
   - Bước 5: Tách rõ **Cách 1: In 3D ngay** (`-1_print.stl`, `-2_print.stl`) và **Cách 2: Chỉnh dáng Fusion 360** (`-1.obj`, `-2.obj`).
   - Bổ sung quy tắc bắt buộc **kiểm tra trực quan 2 mặt (mặt mu + mặt lòng xoay 180°)** trong `AGENTS.md`.

### 2. Trạng thái & Kết quả kiểm chứng
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** **`Ran 1 test in 5.074s — OK`**.
- **Ảnh chụp kiểm chứng 2 mặt (`docs/images/`):** Xác nhận hết hoàn toàn khoảng hở lòng bàn tay, vành quanh lỗ ngón cái đặc chắc, nút 1-click hiển thị rõ ràng.
- **Tài liệu bàn giao nhanh:** Bổ sung [docs/CHATGPT_HANDOFF.md](docs/CHATGPT_HANDOFF.md) tóm tắt toàn bộ trạng thái dự án để đối chiếu hoặc trao đổi với chuyên gia / AI khác.

---

## Mốc 16 — 15/12/2026: Nâng cấp v4.2 — Bù co T-Spline PIA, QA Gate (`qa_report.json`), Khe ghép đều theo lát cắt `z`, Xuất STL in trực tiếp & Stress Test 7 kịch bản

### 1. Bối cảnh & Quyết định kỹ thuật
Tiếp thu nhận xét phản biện chuyên môn về độ sẵn sàng Pre-thesis (rủi ro co bề mặt khi chuyển T-Spline trong Fusion 360, khe ghép 2 mảnh không đều, chưa có QA Gate định lượng và bộ kiểm thử độ bền), nhóm đã triển khai **2 gói kỹ thuật (`v4.2`)**:

1. **Gói A — Lõi hình học & QA Gate (`engine/cast_template.py`, `engine/geometry.py`, `desktop/main_window.py`):**
   - **Bù co smoothing T-Spline bằng thuật toán PIA (Progressive Iterative Approximation):** Chạy lặp tiến có giảm chấn (`0,85`, giới hạn dịch chuyển `2,5 mm`) trên lưới điều khiển All-Quad không lỗ để mặt giới hạn Catmull-Clark/T-Spline giữ đúng khoảng chừa mục tiêu; đo và báo cáo định lượng khoảng chừa **trước vs. sau PIA** (`min`, `p5`, `mean`, `max`).
   - **Chuẩn hóa khe ghép 2 mảnh đồng đều theo từng lát cắt `z`:** Thay góc mở cố định bằng `arcsin(gap / r_seam(z))` tại từng lát cắt, đưa độ dao động khe từ `5,7–13,7 mm` xuống **`3,70–4,62 mm` (`std = 0,224 mm`)** trên mẫu tay thật.
   - **QA Gate tự động & Danh sách lỗ (`qa_report.json`, `holes_spec.json`):** Tự kiểm tra 5 chỉ số cứng (khoảng chừa sau smoothing, độ đồng đều khe 2 mảnh, tỉ lệ cạnh Quad `< 3.0`, vỏ STL kín & 0 điểm scan trong thành) và hiển thị trực tiếp ở Bước 4 kèm hộp **`Khuyến cáo chỉnh độ rộng / ôm khít của nẹp`**.
   - **Tự động nhận diện tối ưu khi nạp mesh & Xuất mặc định in được ngay:** Tự động bật v4.0 (có cửa xỏ ngón cái) khi phát hiện scan có đầy đủ bàn tay + ngón cái; mặc định xuất gọn **7 file** gồm **2 file STL có độ dày in 3D trực tiếp** (`-1_print.stl`, `-2_print.stl`), **2 file OBJ nền All-Quad không lỗ đã bù PIA** (`-1.obj`, `-2.obj`), `_scan.stl`, `qa_report.json`, `holes_spec.json`, kèm tùy chọn **chuẩn hóa hệ tọa độ trục `+Z` (gốc tại tâm mặt cắt gần khuỷu)**.
2. **Gói B — Bộ kiểm thử độ bền tổng hợp (`tests/stress_benchmark.py` → `docs/STRESS_TEST_REPORT.md`):**
   - Sinh tự động 9 biến thể từ file tay thật `Artec3D_Eva_Arm_arm.stl` (Baseline, nhiễu Gauss `0,5 mm` & `1,0 mm`, đục lỗ giả `10 mm`, giảm mật độ `~20k` mặt, xoay trục `10°` & `20°`, phóng/thu chu vi `±15%`).

### 2. Trạng thái & Kết quả kiểm chứng (Test-Before-Release)
- **Kiểm chứng bù co PIA trên `Artec3D_Eva_Arm_arm.stl` (chế độ cổ tay v3.2):**
  - Khoảng chừa tối thiểu mặt giới hạn **trước PIA**: **`0,616 mm`** → **sau PIA**: **`1,635 mm`** (cứu được **`+1,020 mm`** co smoothing; `p5 = 1,948 mm`, `mean = 2,109 mm`).
  - Khe ghép 2 mảnh thực đo: **`3,70–4,62 mm`** (`mean = 4,21 mm`, `std = 0,224 mm`, mục tiêu `4,0 mm`).
- **Kiểm thử độ bền tổng hợp (`docs/STRESS_TEST_REPORT.md`):**
  - Đạt tuyệt đối và bất biến 100% với **xoay trục `10°` & `20°`** (sai số `0,000 mm`), **giảm mật độ `~20k` mặt** (`4,21s`), và **phóng/thu chu vi `±15%`**.
  - **Đục lỗ giả `10 mm` trong ROI:** Từ chối an toàn trong **`0,63s`** đúng nguyên tắc *No Hole Filling*.
  - **Nhiễu Gauss mạnh (`0,5–1,0 mm`):** Hệ thống phát hiện và chặn xuất khi nhiễu làm hỏng lát cắt ngón tay/gây chạm thành — ghi nhận trung thực làm bằng chứng cho Chương 4 (khuyến nghị lọc làm mượt nhẹ hoặc quét lại bằng KIRI khi bề mặt nhiễu cao).
- **Unit Test hồi quy (`tests/test_desktop_app.py`):** Đạt **OK (9,62s)** — xác nhận đủ 7 file xuất, 100% All-Quad, `AR < 3.0`, `canonical_z_aligned = True`.
- **Chạy demo thực tế & kiểm tra ảnh chụp trực quan:** Đã chụp và rà soát toàn bộ giao diện `Desktop v4.2 • Print STL + Form` trên `Artec3D_Eva_Arm_arm.stl` và `Hand and Forearm - Full.stl`.

### 3. Nghi vấn / Rủi ro đang mở
- Cần đo thực nghiệm độ lệch sau `Convert → T-Splines` trên **Autodesk Fusion 360 thật** để đối chứng với ước tính PIA (đã có `qa_report.json` làm chuẩn đối chiếu).
- Cần hoàn tất quét KIRI Engine + đo thước dây và in 3D thử nghiệm tối thiểu 1 mẫu vật lý tại phòng lab theo [docs/EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md).

### 4. Bước tiếp theo cần làm ngay
1. Mở thử cặp file `<MãCa>-1_print.stl` / `<MãCa>-2_print.stl` trong slicer (Bambu Studio / Cura / PrusaSlicer) để in thử 1 đoạn 5 cm rồi in trọn bộ nẹp.
2. Mở `<MãCa>-1.obj` (đã bù PIA) và `<MãCa>_scan.stl` trong Fusion 360, đo khoảng cách sau `Convert → T-Splines` để điền bảng sai số Chương 4.

---

## Mốc 15 — 14/12/2026: Tự động định vị 3D ngón cái & Làm mượt chuyển tiếp lòng bàn tay (Fix lệch lỗ ngón cái trên v4.0)

### 1. Bối cảnh & Quyết định kỹ thuật
Khi kiểm tra trực quan file xuất `CASE-001-1_holes.obj` trong **MeshLab** và trên giao diện 3D (`Artec3D_Eva_Arm_arm.stl`), phát hiện 2 lỗi hình học ở chế độ v4.0:
1. **Cửa mở ngón cái bị lệch 90° khỏi ngón cái thực tế:** Trước đó góc tách 2 mảnh mặc định ở `0°` (theo trục PCA tùy ý), khiến đường tách nằm trên mặt mu/lòng bàn tay còn thân mảnh nẹp lại trùm qua gốc ngón cái.
2. **Gờ gập sắc ở mép lòng bàn tay:** Do bán kính mặt cắt nhảy bậc đột ngột tại vị trí vòng ngón cái tách khỏi lòng bàn tay, đồng thời rãnh chữ U cổ tay (`hand_notch_depth_mm = 22 mm`) vẫn bị cộng dồn lên đầu bàn tay.

**Giải pháp đã triển khai (`engine/geometry.py`, `engine/cast_template.py`, `desktop/main_window.py`):**
- **Tự động định vị tâm 3D vòng ngón cái (`_extract_closed_loops` + `suggested_points`):** Quét dải lát cắt vùng lòng bàn tay có 2–3 vòng kín, lấy vector từ tâm lòng bàn tay (vòng lớn nhất) sang tâm vòng ngón cái (vòng lớn thứ 2) để tính chính xác góc hướng ngón cái và vị trí `z` tách ngón. Khi người dùng bật chế độ v4.0, app tự động xoay thanh trượt `3. Xoay hướng tách 2 mảnh`, tự chọn đúng `Phía cửa ngón cái` (`+90°` hoặc `-90°`) và tự căn tọa độ `thumb_center_from_distal_mm` sao cho **mảnh 1 nằm mặt lòng, mảnh 2 nằm mặt mu, đường tách đi đúng cạnh ngón cái–ngón út và vòm mở ngón cái nằm chính giữa gốc ngón cái**.
- **Làm mượt 2 bước không xâm lấn da (`ScanFit`):** Làm mượt đường tâm mặt cắt theo trục dọc trước khi chiếu tia đo bán kính, sau đó áp dụng làm mượt bao ngoài `max(raw, gaussian_smooth)` để xóa sạch gờ gập vùng kẽ ngón cái mà vẫn đảm bảo toán học không bao giờ thu hẹp thành nẹp vào sát da.
- **Tắt rãnh chữ U cổ tay ở chế độ v4.0 (`effective_notch = 0`):** Giữ mép đầu bàn tay phẳng, gọn theo nếp lằn gan tay xa.

### 2. Trạng thái & Kết quả kiểm chứng
- **`Artec3D_Eva_Arm_arm.stl` (144.086 mặt):** Tự nhận diện ngón cái `auto_thumb_detected = True`, tự xoay góc tách về **`69°`** (`Cạnh trái -90°`, `dist = 21,9 mm`) → dựng thành công **2 mảnh (`257,0 mm`, 36 lỗ thoáng, 1.008 ô Quad)**, 4/4 tiêu chí an toàn hình học **Đạt**, ngón cái thoát chính giữa vòm mở.
- **`Hand and Forearm - Full.stl` (158.894 mặt):** Tự nhận diện ngón cái `auto_thumb_detected = True`, tự xoay góc tách về **`56°`** (`Cạnh trái -90°`, `dist = 14,0 mm`) → dựng thành công **2 mảnh (`286,0 mm`, 46 lỗ thoáng, 1.176 ô Quad)**, 5 file xuất đều đạt **100% All-Quad (4 đỉnh/mặt)**.
- **Kiểm thử hồi quy tự động (`tests/test_desktop_app.py`):** Đạt **OK** trên cả luồng v3.2 và v4.0.

### 3. Nghi vấn / Rủi ro đang mở
- Cần kiểm tra thực tế trên MeshLab / Fusion 360 của người dùng với 3–5 mẫu tay KIRI thật (tay trái & tay phải) để xác nhận độ mượt sau `Convert → T-Splines`.

### 4. Bước tiếp theo cần làm ngay
- Người dùng mở lại app trên Desktop (đã tự cập nhật ngay), xuất lại `CASE-001-1_holes.obj` và kiểm tra trực tiếp trong MeshLab / Fusion 360.

---

## Mốc 14 — 14/12/2026: Hoàn thành Giai đoạn 2 — Nâng cấp v4.0 (Nẹp cổ tay–bàn tay có cửa ngón cái) & Đóng gói hồ sơ Pre-thesis

### 1. Bối cảnh & Quyết định kỹ thuật
Để đưa phần mềm sát với yêu cầu cố định khớp cổ tay trong lâm sàng thực tế (*Wrist–Hand Orthosis*) và hoàn tất toàn bộ hạng mục Giai đoạn 2 của Pre-thesis:
- **Phát triển nhánh thuật toán v4.0 (`engine/geometry.py`, `engine/cast_template.py`):**
  - Mở rộng `suggested_points()` tự động dò thêm giới hạn lòng bàn tay (`palm_max_mm`) trước khi tách 4 ngón tay rời.
  - Bổ sung chế độ tách vòng mặt cắt đa vòng trong `_segments(..., allow_multi_loop=True)`: khi cắt qua vùng lòng bàn tay có ngón cái tách ngang (2–3 vòng kín), thuật toán tự giữ **vòng chu vi lớn nhất (lòng bàn tay chính)** và loại bỏ vòng ngón cái rời, đồng thời vẫn từ chối tuyệt đối bề mặt hở (*No Hole Filling*) và từ chối vùng 4 ngón tay (`>= 4` vòng).
  - Tạo **cửa mở ngón cái hình oval mượt** bằng biến dạng biên $C^1$ đối xứng trên mép bờ quay của cả 2 mảnh nẹp (`thumb_height_mm`, `thumb_depth_deg`, `thumb_center_from_distal_mm`), giữ **100% vỏ kín STL** và **100% lưới thuần tứ giác (All-Quad OBJ)** cho **Autodesk Fusion 360 Form (T-Spline)**.
- **Tích hợp giao diện Desktop v4.0 (`desktop/main_window.py`):** Thêm ô chọn **`Chế độ v4.0: Nẹp cổ tay–bàn tay (có cửa mở ngón cái)`** và chọn phía ngón cái (`Cạnh phải +90° / Cạnh trái -90°`) ngay ở Bước 2, kèm 3 thông số tinh chỉnh kích thước cửa ngón cái trong mục Kỹ thuật viên.
- **Đóng gói tài liệu Pre-thesis (`docs/`):**
  - [docs/EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md): Quy trình quét 3–5 tay thật bằng KIRI Engine, bảng đối chiếu thước dây 3 vị trí và bảng chấm điểm đeo thử mẫu in 3D tại lab.
  - [docs/PRETHESIS_REPORT_OUTLINE.md](docs/PRETHESIS_REPORT_OUTLINE.md): Dàn ý báo cáo Pre-thesis 5 chương chuẩn Kỹ thuật Y sinh.

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm thử tự động (`tests/test_desktop_app.py`):** PASS cả 2 chế độ (v3.2 cẳng tay–cổ tay hồi quy + v4.0 cổ tay–bàn tay có cửa ngón cái, xác minh `THUMB-1.obj` thuần tứ giác 4 đỉnh/mặt).
- **Kiểm chứng thực tế trên 2 file quét toàn bộ bàn tay (chế độ v4.0 có cửa ngón cái):**
  - `Hand and Forearm - Full.stl` (158.894 mặt): **PASS** (`chiều dài 286,0 mm`, **46 lỗ tổ ong**, **1.176 ô Quad** cho Fusion 360 Form).
  - `Artec3D_Eva_Arm_arm.stl` (144.086 mặt, máy quét Artec Eva): **PASS** (`chiều dài 257,0 mm`, **36 lỗ tổ ong**, **1.008 ô Quad** cho Fusion 360 Form).
- Đã cập nhật `README.md`, `USER_GUIDE.md` và đồng bộ lên GitHub.

### 3. Hạn chế & Rủi ro đang mở
- Phần thực nghiệm vật lý (quét 3–5 tay tình nguyện viên bằng điện thoại KIRI Engine, đo thước dây, và in 3D thử tại lab) cần người dùng trực tiếp thực hiện theo `docs/EXPERIMENTAL_PROTOCOL.md` để điền số liệu vào Chương 4 báo cáo Pre-thesis.
- Mép cửa ngón cái sau khi xuất sang Fusion 360 Form vẫn cần được kiểm tra độ êm và bo tròn (`Fillet`) trước khi in 3D.

### 4. Bước tiếp theo (Thực nghiệm vật lý & Nộp Pre-thesis)
1. Thực hiện quét 3–5 mẫu tay bằng KIRI Engine và điền Bảng 1–2 trong `docs/EXPERIMENTAL_PROTOCOL.md`.
2. In 3D thử nghiệm ít nhất 1 mẫu vật lý tại lab từ file STL sau Fusion 360 và chụp ảnh hoàn thiện báo cáo theo `docs/PRETHESIS_REPORT_OUTLINE.md`.

---

## Mốc 13 — 27/11/2026: Tạo biểu tượng ứng dụng (`.ico`) & Shortcut ngoài màn hình chính Desktop

### 1. Bối cảnh & Quyết định kỹ thuật
- Thiết kế tệp biểu tượng 3D nẹp cổ tay lưới tổ ong đa độ phân giải (`16×16` tới `256×256`, bo góc trong suốt chuẩn Windows 11) tại `desktop/splintfit_3d.ico` và gắn trực tiếp vào cửa sổ/thanh tác vụ của ứng dụng (`setWindowIcon`).
- Tạo lối tắt **`SplintFit Studio`** ngay trên màn hình chính Windows (`Desktop`), gọi trực tiếp `pythonw.exe` chạy `D:\SplintFit3D\App\desktop\main_window.py` để mở thẳng cửa sổ phần mềm mà không hiện cửa sổ dòng lệnh đen.

### 2. Trạng thái & Kết quả kiểm chứng
- Kiểm thử tự động (`tests/test_desktop_app.py`) PASS sau khi gắn biểu tượng cửa sổ.
- Đã đồng bộ lên GitHub nhánh `studio-v2`.

### 3. Hạn chế & Rủi ro đang mở
- Shortcut `SplintFit Studio.lnk` nằm cục bộ trên Desktop Windows (trỏ tới `D:\SplintFit3D\App`); nếu đổi vị trí thư mục `App` sau này cần cập nhật lại đường dẫn shortcut.

### 4. Bước tiếp theo cần làm ngay
1. Nhấp đúp biểu tượng **`SplintFit Studio`** trên màn hình chính Windows để sử dụng ngay.
2. Thực nghiệm quét tay thật bằng KIRI Engine và test quy trình hoàn chỉnh sang Fusion 360 Form.

---

## Mốc 12 — 27/11/2026: Hoàn thiện tài liệu hướng dẫn vận hành & giải thích thông số (`USER_GUIDE.md`)

### 1. Bối cảnh & Quyết định kỹ thuật
- Bổ sung tài liệu [USER_GUIDE.md](USER_GUIDE.md) ngay trên gốc kho mã nguồn GitHub nhằm giúp bác sĩ, kỹ thuật viên và giảng viên hướng dẫn tra cứu nhanh toàn bộ quy trình 5 bước trên **SplintFit Studio Desktop v3.2**, bảng giải thích ý nghĩa mọi thẻ lâm sàng và thông số kỹ thuật nâng cao, quy tắc tạo lưới lỗ thoáng tổ ong, cùng hướng dẫn 6 bước thực tế trên **Autodesk Fusion 360 (Form / T-Spline)** đã kiểm chứng.
- Bổ sung bộ 4 file quét 3D quang học người thật (từ Artec Eva và Revopoint) vào thư mục dữ liệu thử nghiệm `D:\SplintFit3D\Data\New folder` (kèm `README_DATA.txt`).

### 2. Trạng thái & Kết quả kiểm chứng
- Đã liên kết `USER_GUIDE.md` vào `README.md` và đẩy đồng bộ lên GitHub nhánh `studio-v2` từ `D:\SplintFit3D\App`.

### 3. Hạn chế & Rủi ro đang mở
- Chưa thực nghiệm in 3D mẫu vật lý tại lab và chưa tự quét mẫu tay thật bằng KIRI Engine kèm đối chiếu chu vi thước dây.

### 4. Bước tiếp theo cần làm ngay
1. Test chạy thử `Artec3D_Eva_Arm_arm.stl` trên **SplintFit Studio Desktop v3.2** → xuất sang Fusion 360 Form.
2. Quét thêm 3–5 mẫu tay tình nguyện viên bằng KIRI Engine kèm số đo thước dây để hoàn thiện phần thực nghiệm Pre-thesis.

---

## Mốc 11 — 27/11/2026: Kiểm chứng thành công thực tế trên Autodesk Fusion 360 Form & Chuẩn hóa hướng dẫn trong app

### 1. Bối cảnh & Quyết định kỹ thuật
- **Xác nhận thực nghiệm trên Autodesk Fusion 360 (Education License):** Người dùng đã nhập trực tiếp tệp All-Quad `.obj` xuất từ **SplintFit Studio Desktop v3.2** vào Fusion 360 và chuyển đổi thành công sang bề mặt **Form (T-Spline)** mượt mà, đều lưới, sẵn sàng kéo nắn (`Edit Form`) và tạo độ dày (`Surface → Thicken`).
- **Cập nhật đúng thứ tự thao tác thực tế trong app (`desktop/main_window.py`):** Trên phiên bản Fusion 360 mới không còn mục `Preferences → Mesh` và lệnh `Insert Mesh` nằm ở tab `SOLID` (ngoài môi trường Form). Hướng dẫn 6 bước ngay ở Bước 5 trong app đã được viết lại theo đúng thứ tự đã kiểm chứng (`SOLID → Insert Mesh → Create Form → UTILITIES → Convert → Quad Mesh to T-Splines → Edit Form → FINISH FORM → SURFACE → Thicken`).

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm chứng thực tế end-to-end (Scan tay thật → App Desktop → Fusion 360 Form):** Đạt **THÀNH CÔNG** trên máy người dùng (xác nhận trực tiếp qua ảnh chụp bề mặt T-Spline trong Fusion 360).
- **Kiểm thử tự động (`tests/test_desktop_app.py`):** PASS toàn luồng 5 bước tại `D:\SplintFit3D\AI`.
- Đã đồng bộ lên GitHub nhánh `studio-v2`.

### 3. Hạn chế & Rủi ro đang mở
- Chưa thực nghiệm in 3D mẫu vật lý từ file STL sau khi hiệu chỉnh trong Fusion 360 và chưa đo độ vừa vặn / cơ tính mẫu in.
- Chưa thử nghiệm thêm với tệp scan tay thật quay trực tiếp từ điện thoại bằng KIRI Engine kèm đối chiếu thước dây.

### 4. Bước tiếp theo cần làm ngay
1. Thử nghiệm tương tự với mảnh 2 (`<MãCa>-2.obj`) và bản có lỗ (`<MãCa>-1_holes.obj`) trong Fusion 360 để chọn quy trình chỉnh dáng tối ưu.
2. Chuẩn bị 1 mẫu scan tay thật từ **KIRI Engine** + đo chu vi thước dây để đưa vào báo cáo Pre-thesis và tiến tới in 3D thử nghiệm tại lab.

---

## Mốc 10 — 27/11/2026: Chuyển thư mục làm việc về `D:\SplintFit3D\AI`, sửa nhãn 3D tiếng Anh & Đặt tên tệp theo Mã ca

### 1. Bối cảnh & Quyết định kỹ thuật
- **Chuyển kho làm việc cục bộ:** Di chuyển toàn bộ dự án sạch (kèm `.git` nối sẵn GitHub nhánh `studio-v2`) về đường dẫn cố định `D:\SplintFit3D\AI`.
- **Sửa lỗi mất dấu tiếng Việt trên nhãn 3D:** Font nhãn tích hợp của VTK không hỗ trợ tiếng Việt có dấu (gây lỗi hiển thị `1. Đu khuu`, `2. C tay`, `3. Mt np`). → Đổi nhãn 3D sang tiếng Anh y khoa ngắn gọn, sắc nét: **`1. Elbow`**, **`2. Wrist`**, **`3. Splint Side`**.
- **Bỏ các ô tích thừa ở khung hướng dẫn Fusion 360 (Bước 5):** Các ô tích trước đó chỉ dùng để người dùng tự đánh dấu nhưng dễ gây hiểu nhầm và làm cắt chữ ở mép phải. → Đổi sang đoạn hướng dẫn tự xuống dòng (`QLabel` có `wordWrap`) gọn sạch.
- **Đặt tên tệp xuất ngắn gọn theo Mã ca:** Khi nhập Mã ca là `A`, 5 tệp xuất cho Fusion 360 Form sẽ tự đặt tên là **`A-1.obj`**, **`A-2.obj`** (nền All-Quad trơn), **`A-1_holes.obj`**, **`A-2_holes.obj`** (bản có lỗ), và **`A_scan.stl`** (cánh tay mẫu `mm`).

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm thử tự động tại `D:\SplintFit3D\AI` (`tests/test_desktop_app.py`):** PASS toàn luồng 5 bước, xác nhận đúng quy ước tên `A-1.obj`, `A-2.obj`, `A-1_holes.obj`, `A-2_holes.obj`, `A_scan.stl` và toàn bộ tệp `.obj` thuần tứ giác 4 đỉnh/mặt.
- Đã đồng bộ lên GitHub nhánh `studio-v2`.

### 3. Hạn chế & Rủi ro đang mở
- Cần thực nghiệm trực tiếp mở `A-1.obj` trong **Autodesk Fusion 360 (Create Form → Quad Mesh to T-Splines)**.

### 4. Bước tiếp theo cần làm ngay
1. Mở `D:\SplintFit3D\AI\START_STUDIO.bat` để kiểm tra nhãn 3D tiếng Anh và xuất thử file theo Mã ca (ví dụ `A-1.obj`).
2. Nhập `A-1.obj` vào Autodesk Fusion 360 Form để kiểm chứng quy trình chỉnh dáng.

---

## Mốc 9 — 26/11/2026: Nhãn 3D trực tiếp cho 3 mốc tự động & Tự dựng sẵn nẹp 2 mảnh ngay khi nạp file

### 1. Bối cảnh & Quyết định kỹ thuật
Để người dùng nhìn thấy ngay lập tức hệ thống đã tự động xác định 3 mốc giải phẫu và giảm thao tác lặp lại:
- **Gắn nhãn chữ nổi trực tiếp trên mô hình 3D (`add_point_labels`):** Hiển thị rõ 3 điểm lớn kèm nhãn chữ trắng nổi bật (**`1. Đầu khuỷu`**, **`2. Cổ tay`**, **`3. Mặt nẹp`**) ngay trên cánh tay 3D; đẩy chấm tím ra ngoài bề mặt thêm `12 mm` để không bị khuất.
- **Tự động dựng sẵn nẹp 2 mảnh ngay khi nạp file (`chk_auto_build`, bật mặc định):** Ngay khi mở tệp `.stl`/`.obj`/`.ply` hoặc mẫu thử, phần mềm tự động khóa vùng an toàn, dựng luôn nẹp 2 mảnh lưới tổ ong và chuyển sang **Bước 2** để người dùng kéo 3 thanh trượt chỉnh lại vị trí rồi bấm **Cập nhật lại nẹp 3D** nếu muốn.

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm thử tự động (`tests/test_desktop_app.py`):** PASS toàn luồng 5 bước với chế độ tự động dựng sẵn bật mặc định.
- Đã đồng bộ lên GitHub nhánh `studio-v2` và khởi chạy lại cửa sổ ứng dụng Desktop.

### 3. Hạn chế & Rủi ro đang mở
- Cần thực nghiệm mở trực tiếp `splint_form_piece_1_quad.obj` trong **Autodesk Fusion 360 (Create Form)**.

### 4. Bước tiếp theo cần làm ngay
1. Mở thử `Hand and Forearm - Full.stl` trong cửa sổ **SplintFit Studio Desktop** vừa bật để kiểm tra 3 nhãn 3D và nẹp 2 mảnh dựng tự động.
2. Xuất 5 file mesh và thử `Convert → Quad Mesh to T-Splines` trong Autodesk Fusion 360.

---

## Mốc 8 — 26/11/2026: Tinh chỉnh thẩm mỹ Desktop v3.1 (Sửa QSS, chiều sâu 3D & thẻ chọn 2 mảnh rõ ràng)

### 1. Bối cảnh & Quyết định kỹ thuật
Qua ảnh chụp thực tế bản Desktop v3.0 đầu tiên, phát hiện 3 lỗi hiển thị khiến giao diện kém trực quan hơn bản Web:
1. **Sai cú pháp selector QSS của Qt:** Dùng `.card`, `.presetCard`, `.stepPill` khiến Qt bỏ qua định dạng viền/nền của toàn bộ thẻ, nút Preset và ô tích (`QCheckBox` chưa tích bị trắng mờ không thấy ô vuông). → **Đã sửa toàn bộ sang cú pháp chuẩn Qt `[class="..."]`** và bổ sung viền rõ ràng cho `QCheckBox::indicator`.
2. **Lỗi thứ tự vẽ trong suốt 3D (Alpha-sorting):** Lớp da tay mờ bị vẽ đè lên vỏ nẹp đặc khiến nẹp trông nhạt và khó nhìn khối 3D. → **Đã bật `enable_depth_peeling(4)`** và đổi thứ tự vẽ vỏ nẹp đặc trước, lớp da mờ sau, tăng độ tương phản ánh sáng (`ambient`/`diffuse`/`specular`).
3. **Chọn cấu trúc 2 mảnh bị ẩn trong mục Nâng cao:** Đưa cặp thẻ **0. Cấu trúc nẹp (`Nẹp 2 mảnh tháo lắp` / `Nẹp 1 mảnh máng hở`)** lên ngay đầu Bước 3 (mặc định **2 mảnh**) để bác sĩ/kỹ thuật viên nhìn rõ ngay lập tức.

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm thử tự động (`tests/test_desktop_app.py`):** PASS toàn luồng 5 bước, xác nhận mặc định tạo đủ **2 mảnh nẹp** và xuất đúng 5 file All-Quad cho Fusion 360 Form.
- Đã đồng bộ lên GitHub nhánh `studio-v2` và khởi chạy lại cửa sổ ứng dụng Desktop.

### 3. Hạn chế & Rủi ro đang mở
- Vẫn cần thực nghiệm mở `splint_form_piece_1_quad.obj` trong **Autodesk Fusion 360 (Create Form)** trên máy người dùng.

### 4. Bước tiếp theo cần làm ngay
1. Kiểm tra lại giao diện trực quan & 2 mảnh nẹp trên cửa sổ **SplintFit Studio Desktop** vừa mở.
2. Xuất 5 file mesh và thử `Convert → Quad Mesh to T-Splines` trong Fusion 360.

---

## Mốc 7 — 26/11/2026: Chuyển hoàn toàn sang Ứng dụng máy tính độc lập (Native Desktop App v3.0) & Dọn sạch phần Web

### 1. Bối cảnh & Quyết định kỹ thuật
Để người dùng vận hành phần mềm hoàn toàn tự nhiên như một ứng dụng máy tính Windows chuẩn (không cần mở trình duyệt, không cần chạy server web cục bộ, mở hộp thoại chọn thư mục Windows gốc 100% ổn định), toàn bộ giao diện **SplintFit Studio** đã được viết lại thành **ứng dụng Desktop gốc bằng PyQt6 + PyVistaQt**, giữ trọn vẹn thiết kế hiện đại và các tính năng đã kiểm chứng:
- **Giao diện sáng chuẩn y khoa (`desktop/theme.py`, `desktop/main_window.py`):** Quy trình 5 bước rõ ràng với đúng 1 nút hành động chính mỗi bước, thanh báo trạng thái gọn gàng không che tiêu đề.
- **Giữ nguyên 100% các nâng cấp cốt lõi:**
  - *Bước 1:* Mở trực tiếp file `.stl`/`.obj`/`.ply` bằng hộp thoại Windows gốc (`QFileDialog`) hoặc dùng mẫu giải phẫu cẳng tay–bàn tay.
  - *Bước 2:* Tự động khóa vùng an toàn (*Safe-Zone*) + 3 thanh trượt chỉnh trực tiếp vòng cắt 3D (*Đầu khuỷu*, *Đầu bàn tay*, *Xoay hướng tách 2 mảnh*).
  - *Bước 3:* 4 nhóm thẻ cấu hình lâm sàng cho Bác sĩ + mục mở rộng cho Kỹ thuật viên.
  - *Bước 4:* Khung 3D tương tác có thanh **Tách 2 mảnh**, chỉnh **Mờ chi**, bật/tắt **Lưới Quad (Fusion Form)** và bản đồ độ thoáng mặt trong.
  - *Bước 5:* Chọn nơi lưu trực tiếp bằng cửa sổ Windows gốc (`QFileDialog.getExistingDirectory`, tự nhớ thư mục qua `QSettings`) + 3 nút nhanh (`Desktop`, `Downloads`, `Documents`), xuất mặc định đúng 5 file mesh chuẩn cho Fusion 360 Form và mở thẳng thư mục bằng `explorer.exe`.
- **Dọn gọn toàn bộ phần không dùng:** Xóa hoàn toàn thư mục `backend/`, `frontend/` và bộ test web cũ `tests/test_studio_api.py`; thay bằng `desktop/` và `tests/test_desktop_app.py`.

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm thử tự động ứng dụng Desktop (`tests/test_desktop_app.py`):** Đạt **1/1 toàn luồng 5 bước PASS (3,72 giây)** — xác minh nạp mẫu giải phẫu, trượt thanh Safe-Zone, dựng nẹp 2 mảnh lưới tổ ong, xuất đúng 5 tệp All-Quad (4 đỉnh/mặt) vào thư mục tùy chọn, và giữ nguyên tùy chọn xuất đầy đủ.
- **Kiểm chứng trên tệp tay thật `Hand and Forearm - Full.stl` (158.894 mặt):** Tự động nhận vùng an toàn cổ tay và dựng thành công nẹp 2 mảnh trực tiếp trong ứng dụng Desktop.

### 3. Hạn chế & Rủi ro đang mở
- Cần thực nghiệm trực tiếp bước chuyển đổi `Quad Mesh → T-Splines` trên phần mềm **Autodesk Fusion 360** từ gói xuất của bản Desktop v3.0.

### 4. Bước tiếp theo cần làm ngay
1. Người dùng nhấp đúp `START_STUDIO.bat` để mở trực tiếp **SplintFit Studio Desktop v3.0** trên Windows.
2. Xuất 5 file mesh ra Desktop/Documents và mở thử `splint_form_piece_1_quad.obj` trong **Autodesk Fusion 360 (Create Form)**.

---

## Mốc 6 — 26/11/2026: Chạy dạng cửa sổ ứng dụng máy tính độc lập & Dọn gọn mã nguồn

### 1. Bối cảnh & Quyết định kỹ thuật
Để người dùng không phải mở tab trình duyệt rườm rà hoặc gõ địa chỉ `127.0.0.1:8765`, đồng thời giữ thư mục dự án luôn sạch gọn, nhóm đã thực hiện 2 bước:
- **Chế độ cửa sổ ứng dụng độc lập (Standalone Desktop Window):** Nâng cấp `START_STUDIO.bat` tự động khởi chạy server nền và mở **SplintFit Studio** dưới dạng cửa sổ ứng dụng Windows độc lập (`--app=http://127.0.0.1:8765 --window-size=1440,900`, không thanh địa chỉ, không tab trình duyệt) nhưng vẫn giữ trọn hiệu năng đồ họa 3D WebGL 60fps và hộp thoại chọn thư mục trực tiếp trên máy.
- **Dọn bỏ mã nguồn dư thừa:** Xóa hẳn tệp `engine/project_io.py` (tồn dư từ bản PyQt6 cũ không còn dùng) và xóa endpoint `api_browse_folder` (`tkinter`) đã được thay thế bởi File System Access API.

### 2. Trạng thái & Kết quả kiểm chứng
- **Kiểm thử tự động:** Đạt **2/2 bài kiểm tra (2,42 giây)** sau khi dọn mã nguồn — không phát sinh lỗi hồi quy (regression).
- **Cấu trúc dự án hiện tại gọn gàng theo 4 thư mục chức năng:** `engine/` (lõi hình học), `backend/` (máy chủ API), `frontend/` (giao diện 3D Wizard), `tests/` (kiểm thử tự động).

### 3. Hạn chế & Rủi ro đang mở
- Cần thực nghiệm mở trực tiếp `splint_form_piece_1_quad.obj` trong **Autodesk Fusion 360 (Create Form → Convert Quad Mesh to T-Splines)** để xác nhận toàn chuỗi quy trình tới sản phẩm CAD hoàn chỉnh.

### 4. Bước tiếp theo cần làm ngay
1. Mở `START_STUDIO.bat` bằng File Explorer để trải nghiệm chế độ cửa sổ ứng dụng máy tính độc lập.
2. Thực hiện kiểm chứng bước `Quad Mesh → T-Splines` trong Autodesk Fusion 360.

---

## Mốc 5 — 26/11/2026: Nâng cấp chọn thư mục trực tiếp trên trình duyệt (File System Access API)

### 1. Bối cảnh & Quyết định kỹ thuật
Khi chạy ứng dụng dưới dạng Web App cục bộ, việc mở hộp thoại chọn thư mục từ tiến trình nền Python (`tkinter`) dễ bị Windows chặn hiển thị đè lên trình duyệt. Để người dùng chọn nơi lưu tệp tự nhiên và ổn định 100% ngay trên Brave/Chrome/Edge, hệ thống đã chuyển sang kết hợp 2 cơ chế:
- **Chọn thư mục trực tiếp từ trình duyệt (`window.showDirectoryPicker` — File System Access API):** Khi bấm **📁 Chọn thư mục trên máy…**, chính trình duyệt sẽ bật cửa sổ Windows Explorer chuẩn ở lớp trên cùng và ghi thẳng 5 tệp `.obj`/`.stl` vào thư mục con `<Mã_ca>_<ngày_giờ>` ngay trong thư mục người dùng chọn.
- **3 nút chọn nhanh 1-click (`Desktop`, `Downloads`, `Documents`):** Hỗ trợ chọn nhanh đường dẫn chuẩn của Windows mà không cần mở hộp thoại, vẫn giữ song song nút **Tải gói .ZIP**.

### 2. Trạng thái & Kết quả kiểm chứng
- **Mã nguồn cập nhật:** `backend/server.py` (thêm API truyền từng tệp `/api/export/<id>/file/<path>` và `/api/user-folders`), `frontend/index.html`, `frontend/app.js`, `tests/test_studio_api.py`.
- **Kiểm thử tự động:** Đạt **2/2 bài kiểm tra (2,91 giây)** — xác nhận API truyền từng tệp, danh sách thư mục chuẩn Windows (`Desktop/Downloads/Documents`), gói 5 tệp All-Quad và chế độ xuất đầy đủ đều hoạt động chính xác.

### 3. Hạn chế & Rủi ro đang mở
- API `showDirectoryPicker` hoạt động chuẩn trên trình duyệt nhân Chromium (Brave, Chrome, Edge); trên Firefox/Safari hệ thống tự động hướng người dùng dùng 3 nút `Desktop / Downloads / Documents` hoặc `Tải gói .ZIP`.
- Vẫn cần thực nghiệm trực tiếp bước `Convert (Quad Mesh to T-Splines)` trong **Autodesk Fusion 360** trên máy người dùng.

### 4. Bước tiếp theo cần làm ngay
1. Người dùng tải lại trang `http://127.0.0.1:8765`, bấm **📁 Chọn thư mục trên máy…** để xuất thử 5 file mesh ra Desktop/Documents.
2. Nhập `splint_form_piece_1_quad.obj` vào **Autodesk Fusion 360 (Create Form)** theo hướng dẫn 7 bước.

---

## Mốc 4 — 26/11/2026: Tối ưu quy trình xuất lưới cho Fusion 360 & Chọn thư mục lưu linh hoạt

### 1. Bối cảnh & Quyết định kỹ thuật
Trong quá trình dùng thử, gói xuất cũ tạo ra hơn 12 tệp (gồm báo cáo, tệp xem 3D offline, STL gộp...) gây rối cho người dùng khi mục tiêu chính chỉ là đưa mô hình sang **Autodesk Fusion 360** để chỉnh dáng. Đồng thời, việc cố định thư mục lưu khiến người thao tác khó tìm tệp trên máy tính.

Nhóm phát triển đã chốt 2 cải tiến:
- **Gói xuất gọn chuyên biệt cho Fusion 360 Form (mặc định đúng 5 tệp sạch):**
  1. `splint_form_piece_1_quad.obj` và `splint_form_piece_2_quad.obj`: Lưới bề mặt trong thuần tứ giác (nền trơn chưa đục lỗ), tối ưu để kéo nắn mượt mà trong chế độ *Edit Form (T-Spline)*.
  2. `splint_form_perforated_piece_1_quad.obj` và `piece_2`: Lưới thuần tứ giác đã đục sẵn hệ lỗ thoáng tổ ong.
  3. `scan_reference_mm.stl`: Mô hình cánh tay gốc giữ nguyên hệ tọa độ `mm` để người dùng đối chiếu trực tiếp khe hở giữa nẹp và da trong Fusion 360.
  *(Tùy chọn xuất thêm STL in trực tiếp và báo cáo kỹ thuật vẫn được giữ dưới dạng ô tích phụ khi cần làm phụ lục báo cáo).*
- **Hộp thoại chọn nơi lưu tệp trực tiếp trên Windows:** Thêm nút **Chọn thư mục…** (mở cửa sổ chọn thư mục quen thuộc của Windows, tự nhớ lựa chọn cho lần sau), sửa cơ chế mở thư mục bằng `explorer.exe` và bổ sung nút **Sao chép đường dẫn**.

### 2. Trạng thái & Kết quả kiểm chứng
- **Mã nguồn cập nhật:** `backend/server.py`, `frontend/index.html`, `frontend/app.js`, `tests/test_studio_api.py`.
- **Kiểm thử tự động:** Đạt **2/2 bài kiểm tra (1,62 giây)** — xác nhận gói mặc định chỉ xuất đúng 5 tệp mesh, toàn bộ tệp `.obj` giữ cấu trúc thuần tứ giác 4 đỉnh/mặt, lưu đúng vào thư mục tùy chọn và không làm hỏng chế độ xuất đầy đủ.
- **Lưu trữ mã nguồn:** Đã đẩy toàn bộ dự án lên GitHub tại nhánh `studio-v2` (`Hoangcamng03/SplintFit-Prethesis`) nhằm bảo toàn nguyên vẹn phiên bản thử nghiệm cũ trên nhánh `main`.

### 3. Hạn chế & Rủi ro đang mở
- **Vị trí đường khoét đầu bàn tay (Hand Notch):** Hiện đang để góc mặc định `0°` (nằm giữa mặt lòng/mu theo chấm tím). Trên tay thật có ngón cái ở cạnh bên, người dùng cần xoay góc sang `±90°` hoặc chọn chế độ *Cắt thẳng* để tránh vết khoét lệch khỏi gốc ngón cái.
- **Kiểm chứng trên Fusion 360:** Chưa thực nghiệm trực tiếp thao tác chuyển đổi `Quad Mesh → T-Splines` trên phần mềm Autodesk Fusion 360 tại máy người dùng.

### 4. Bước tiếp theo cần làm ngay
1. Mở thử `splint_form_piece_1_quad.obj` và `scan_reference_mm.stl` trong **Autodesk Fusion 360 (Create Form)** để xác nhận độ tương thích thực tế.
2. Bổ sung nút chọn nhanh vị trí mở gốc ngón cái (`+90° / -90°`) ngay ngoài Bước 3 nếu người dùng muốn dùng vết khoét tự động.

---

## Mốc 3 — 25/11/2026: Cơ chế tự động khóa vùng an toàn (Safe-Zone) & Khắc phục lỗi trên file scan tay thật

### 1. Bối cảnh & Quyết định kỹ thuật
Khi thử nghiệm trên mô hình tay thật độ phân giải cao (`Hand and Forearm - Full.stl`, 158.894 mặt tam giác), có 3 vấn đề thực tế xuất hiện:
1. **Lỗi mất kết nối máy chủ (`Failed to fetch`):** Thư viện đồ họa 3D C++ (VTK/PyVista) không an toàn khi chạy đa luồng trên Windows, gây sập server khi xử lý tệp nặng. → **Giải pháp:** Chuyển server Flask sang chạy đơn luồng an toàn trên luồng chính (`threaded=False`).
2. **Lỗi chạm thành nẹp trên vùng cổ tay cong (`21 điểm scan nằm trong thành nẹp`):** Các mặt lưới quanh lỗ thoáng hơi dài gây hiện tượng võng dây cung (*chordal sag*) vào sát da. → **Giải pháp:** Thêm 1 vòng lưới chia trung gian quanh mỗi ô lỗ thoáng trong `cast_template.py`, giúp giảm độ võng 4 lần và làm bề mặt cong ôm cổ tay mượt hơn nhưng vẫn giữ 100% lưới tứ giác.
3. **Khó khăn khi người không chuyên tự chấm điểm trên 3D:** Việc tự chấm điểm dễ chạm nhầm vào ngón cái, đầu ngón tay hoặc mép cắt hở gây báo lỗi liên tục. → **Giải pháp:** Xây dựng thuật toán **Tự động khóa vùng an toàn (Safe-Zone)** quét 32 lát cắt dọc trục cánh tay ngay khi nạp tệp, tự loại trừ vùng ngón tay và mép hở; đồng thời chuyển Bước 2 sang **3 thanh trượt chỉnh trực tiếp trên 3D** (*Đầu khuỷu*, *Đầu bàn tay*, *Xoay hướng tách 2 mảnh 0°–180°*) bị giới hạn chặt trong vùng hợp lệ.

### 2. Trạng thái & Kết quả kiểm chứng
- **Thử nghiệm trên tệp tay thật `Hand and Forearm - Full.stl` (158.894 mặt):**
  - Tự động nhận diện đúng vùng cẳng tay–cổ tay hợp lệ dài **245,5 mm** (dừng gọn dưới gốc ngón cái).
  - Cả 3 cấu hình lâm sàng (**Đang sưng**, **Ổn định**, **Ôm sát**) và các kịch bản kéo thanh trượt thu ngắn/xoay góc (`245,5 mm / 0°` và `185,5 mm / 90°`) đều dựng thành công trong **~6,5 giây** (tăng tốc gấp đôi nhờ dùng chung 1 lần dựng mặt cắt cho cả 2 mảnh).
- **Kiểm thử tự động:** Đạt **2/2 bài kiểm tra (3,61 giây)**.

### 3. Hạn chế & Rủi ro đang mở
- Hệ thống v1 vẫn giới hạn trong vùng mặt cắt một vòng kín hướng tâm (phù hợp nẹp cổ tay–cẳng tay dưới khuỷu; chưa hỗ trợ nẹp khuỷu gập góc hoặc nhánh bọc riêng ngón cái *thumb spica*).

### 4. Bước tiếp theo cần làm ngay
- Rà soát độ gọn của gói xuất file cho Fusion 360 *(đã hoàn thành ở Mốc 4)*.

---

## Mốc 2 — 25/11/2026: Nâng cấp hình học nẹp thực tế & Đơn giản hóa giao diện cho Bác sĩ

### 1. Bối cảnh & Quyết định kỹ thuật
Từ góp ý thực tế đối với bản thử nghiệm trước đó (nẹp tạo ra còn thô như ống trụ đơn giản, giao diện nhiều thuật ngữ kỹ thuật gây rối cho bác sĩ), nhóm đã thực hiện 3 nâng cấp lớn:
- **Hình học nẹp chuẩn y tế hơn:**
  - Nâng cấp mẫu thử Sandbox sang mô hình **giải phẫu cẳng tay–cổ tay–bàn tay** (có thắt cổ tay, dẹt mặt lòng/mu, phình gò cái và mỏm trâm trụ nhẹ).
  - Thay thế lưới lỗ vuông thưa bằng **lưới lỗ thoáng tổ ong xếp so le** (bo tròn 16 cạnh giúp giảm tập trung ứng suất, tránh tạo đường yếu chạy dọc thân nẹp), giữ nguyên vành biên đặc và **3 dải ngang gia cường có khe luồn dây đai Velcro**.
  - Bổ sung **độ loe nhẹ ở 2 đầu mép (`1,4 mm`)** chống cấn cắt vào da, áp dụng đồng bộ lên cả file STL và lưới Quad cho Fusion 360.
- **Đơn giản hóa thông số sang ngôn ngữ lâm sàng:** Ở Bước 3, bác sĩ chỉ cần chọn **4 nhóm thẻ trực quan** (*Tình trạng tay*, *Độ cứng vỏ nẹp*, *Kiểu thoáng khí*, *Đường mở đầu bàn tay*). Toàn bộ thanh trượt số học CAD (`mm`, `độ`, khoảng cách lỗ, đối chiếu thước dây) được thu gọn vào mục *Tinh chỉnh nâng cao dành cho Kỹ thuật viên*.
- **Nhất quán hóa thao tác:** Mỗi bước chỉ có đúng **1 nút hành động chính duy nhất** cố định ở góc dưới phải.

### 2. Trạng thái & Kết quả kiểm chứng
- Kiểm thử tự động đạt **2/2 PASS (3,21 giây)**.
- Kiểm thử thực nghiệm 3 tổ hợp cấu hình lâm sàng đều đạt vỏ kín không va chạm bề mặt chi (*Ổn định + Tổ ong*: 36 lỗ thoáng, 12 khe đai, 1.008 ô Quad; *Đang sưng + Cứng*: 24 lỗ thoáng; *Ôm sát + Vỏ kín*: đã hiệu chỉnh khoảng hở tối thiểu từ `1,0 mm` lên `1,3 mm` để tránh cấn vùng gò cái).

### 3. Hạn chế & Rủi ro đang mở
- Chưa thử nghiệm trên file scan tay thật độ phân giải cao *(đã thực hiện và khắc phục lỗi ở Mốc 3)*.

---

## Mốc 1 — 25/11/2026: Khởi tạo kiến trúc SplintFit Studio (Web App cục bộ)

### 1. Bối cảnh & Quyết định kỹ thuật
- **Chuyển đổi nền tảng giao diện:** Thay vì dùng ứng dụng desktop PyQt6 cũ (nặng, dễ khựng khi xoay 3D và bố cục khô cứng), dự án được xây dựng mới theo mô hình **Web App chạy cục bộ (Local Web App)**: phía sau dùng **Python 3.12 (Flask)** tái sử dụng lõi toán học hình học (`engine/`), phía trước dùng giao diện web hiện đại kết hợp **Three.js (WebGL)** cho phép xoay/phóng 3D mượt mà trên trình duyệt Chrome/Edge/Brave.
- **Quy trình 5 bước dẫn dắt (Wizard):** `1. Nạp Scan → 2. Chọn Vùng → 3. Thiết Kế → 4. Kiểm Tra 3D & Lưới Form → 5. Xuất Fusion 360`, bổ sung thanh kéo **Tách 2 mảnh (Exploded View)** và bật/tắt **Lưới Quad** trực tiếp trên khung 3D.
- **Chốt phạm vi v1:** Tập trung hoàn thiện trọn vẹn luồng thiết kế **nẹp cổ tay–cẳng tay 2 mảnh (dưới khuỷu)** trước khi mở rộng sang các vùng giải phẫu phức tạp hơn ở giai đoạn Thesis.

### 2. Trạng thái & Kết quả kiểm chứng
- Hoàn thiện cấu trúc dự án tách bạch tại `SplintFit-Studio/` (`engine/`, `backend/`, `frontend/`, `tests/`, `START_STUDIO.bat`).
- Bộ kiểm thử tự động đầu tiên (`tests/test_studio_api.py`) đạt **2/2 PASS (3,19 giây)**.

---

## Phụ lục: Giải thích nhanh thuật ngữ cho người không chuyên

| Thuật ngữ | Giải thích dễ hiểu |
| :--- | :--- |
| **No Hole Filling (Không tự vá lỗ)** | Phần mềm không tự động bịa thêm bề mặt vào chỗ file scan bị thiếu dữ liệu, nhằm tránh làm nẹp bị phồng hoặc ép sai vào da bệnh nhân. |
| **All-Quad Mesh (Lưới thuần tứ giác)** | Bề mặt 3D được ghép hoàn toàn từ các ô 4 cạnh đều nhau (thay vì tam giác lộn xộn). Đây là điều kiện bắt buộc để **Autodesk Fusion 360** chuyển sang chế độ **Form (T-Spline)** và kéo nắn dáng mượt mà. |
| **Safe-Zone (Vùng an toàn)** | Đoạn cẳng tay–cổ tay mà phần mềm đã tự kiểm tra là kín, tròn đều và không dính ngón tay; các thanh trượt được khóa trong vùng này để người dùng không thể chỉnh nhầm gây lỗi. |
| **Loe mép (Rim Flare)** | Hai đầu nẹp được mở loe nhẹ ra ngoài khoảng `1,4 mm` giúp viền nhựa không đâm hoặc cấn vào da khi cử động tay. |
| **Kiểm tra vỏ kín (Watertight)** | Đảm bảo mô hình nẹp 3D tạo thành một khối đặc kín hoàn toàn, không bị thủng mặt hay lỗi cạnh để máy in 3D có thể cắt lớp và in được. |
