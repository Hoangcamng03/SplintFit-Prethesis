# DÀN Ý BÁO CÁO PRE-THESIS (KỸ THUẬT Y SINH)

**Tên đề tài đề xuất:**  
*Xây dựng quy trình và ứng dụng bán tự động thiết kế nẹp cổ tay–cẳng tay in 3D cá thể hóa từ dữ liệu quét 3D kết hợp Autodesk Fusion 360 (Form / T-Spline)*

---

## Chương 1. Giới thiệu & Đặt vấn đề (Introduction)
1. **Bối cảnh lâm sàng:** Hạn chế của bó bột thạch cao/sợi thủy tinh truyền thống (nặng, bí hơi, ngứa/viêm da, khó vệ sinh, không tháo chỉnh được khi giảm sưng).
2. **Tiềm năng của nẹp in 3D cá thể hóa:** Nhẹ, thoáng khí, ôm sát giải phẫu riêng từng bệnh nhân.
3. **Nút thắt hiện tại (Problem Statement):**
   - Phần mềm CAD truyền thống (Fusion 360, SolidWorks, Blender) đòi hỏi kỹ năng dựng hình 3D cao, tốn nhiều giờ cho mỗi bệnh nhân.
   - Các giải pháp thương mại (ActivArmor, Spentys) chi phí cao và đóng mã nguồn.
   - Các công cụ tự động hóa hoàn toàn thường gặp rủi ro khi xử lý dữ liệu quét điện thoại có lỗ hở (*blind hole-filling* gây biến dạng giải phẫu) hoặc không cho phép kỹ thuật viên/bác sĩ chỉnh sửa linh hoạt khi ca khó.
4. **Mục tiêu Pre-thesis & Phạm vi:**
   - Xây dựng ứng dụng máy tính độc lập (**SplintFit Studio Desktop**) trực quan cho bác sĩ & kỹ thuật viên không chuyên CAD.
   - Đảm bảo an toàn dữ liệu quét (*No Hole Filling*), tự động nhận diện vùng an toàn (*Safe-Zone*), tạo nẹp 2 mảnh lưới tổ ong so le + hỗ trợ nhánh nẹp cổ tay–bàn tay có cửa ngón cái (*Wrist–Hand + Thumb Opening*).
   - Kết nối liền mạch với **Autodesk Fusion 360 (Form / T-Spline)** thông qua lưới thuần tứ giác (**All-Quad OBJ**) để hiệu chỉnh thủ công và tạo khối in 3D.

## Chương 2. Cơ sở khoa học & Tổng quan tài liệu (Literature Review)
1. **Nguyên tắc giải phẫu & lâm sàng vùng cẳng tay – cổ tay – bàn tay:**
   - Mốc giải phẫu quan trọng cần tránh tỳ đè: mỏm trâm trụ (*ulnar styloid*), mỏm trâm quay (*radial styloid*), gò cái (*thenar eminence*), nếp lằn gan tay xa (*distal palmar crease*).
   - Tầm quan trọng của khoảng hở thoáng khí (*clearance*), lớp lót (*padding*), và độ loe mép (*rim flare*).
2. **Tổng quan các nghiên cứu & hệ thống tương đương:**
   - Tổng hợp các công trình tiêu biểu: AutoMedPrint (Górski et al., 2020), Buonamici et al. (2020 — phân bố lỗ thoáng), Servi et al. (2024), Ellis et al. (2026 — độ chính xác quét KIRI Engine), Guebeli et al. (2024 — thử nghiệm lâm sàng nẹp in 3D).
   - Bảng so sánh: **Điểm kế thừa** (quy trình scan → offset mặt trong → tạo lỗ có kiểm soát → xuất CAD/STL) và **Điểm cải tiến của đề tài** (không vá lỗ mù quáng, khóa vùng an toàn 3 thanh trượt cho người không chuyên, xuất All-Quad thuần túy cho Fusion 360 T-Spline).

## Chương 3. Phương pháp & Thiết kế hệ thống (Methodology & System Design)
1. **Kiến trúc tổng thể (End-to-End Pipeline):**  
   `KIRI Engine (Scan 3D) → SplintFit Studio Desktop (PyQt6 + PyVistaQt) → Autodesk Fusion 360 (Form / T-Spline) → In 3D FDM`
2. **Thuật toán xử lý hình học (`engine/`):**
   - Kiểm tra độ kín bề mặt vùng chọn (*No Hole Filling*) và kiểm tra va chạm 2 mảnh (*VTK collision + solid-angle winding*).
   - Tự động phát hiện **Vùng an toàn (*Safe-Zone*)** và ranh giới lòng bàn tay.
   - Sinh lưới lỗ thoáng **tổ ong xếp so le** theo quy tắc kết cấu (vành biên đặc + 3 dải đai Velcro + bo tròn 16 cạnh + vòng lưới trung gian giảm 4× độ võng dây cung).
   - Chế độ **v4.0 Wrist–Hand + Thumb Opening:** Tách vòng mặt cắt lòng bàn tay chính (loại nhánh ngón cái rời) và biến dạng biên mượt tạo cửa ngón cái hình oval giữ nguyên cấu trúc **All-Quad**.
3. **Thiết kế giao diện hướng người dùng lâm sàng (`desktop/`):**
   - Quy trình Wizard 5 bước, 1 nút hành động chính mỗi bước.
   - Chuyển đổi thông số CAD sang các thẻ lâm sàng trực quan (*Đang sưng / Ổn định / Ôm sát*, *Độ cứng*, *Mức thoáng khí*).
4. **Quy trình tích hợp Autodesk Fusion 360 Form (T-Spline):**
   - Trình bày 6 bước đã kiểm chứng (`SOLID → Insert Mesh → Create Form → Convert Quad Mesh to T-Splines → Edit Form → Surface Thicken → Fillet`).

## Chương 4. Kết quả triển khai & Kiểm chứng thực nghiệm (Results & Validation)
1. **Kết quả phần mềm & Kiểm thử tự động:**
   - Giao diện ứng dụng máy tính độc lập (`SplintFit Studio Desktop`), ảnh chụp 5 bước và khung 3D (Tách 2 mảnh, Lưới Quad).
   - Kết quả kiểm thử trên dữ liệu quét quang học người thật (`Hand and Forearm - Full.stl` — 158.894 mặt; `Artec3D_Eva_Arm_arm.stl` — 144.086 mặt từ Artec Eva): thời gian dựng ~3–6 giây, 100% vỏ kín, 100% tệp `.obj` thuần tứ giác 4 đỉnh/mặt.
2. **Kết quả kiểm chứng thực tế trên Autodesk Fusion 360:**
   - Ảnh chụp chuyển đổi thành công `Quad Mesh → T-Splines`, kéo `Edit Form`, `Surface Thicken` ra khối đặc và bo mép `Fillet`.
3. **Kết quả thực nghiệm KIRI Engine & In thử (điền từ `EXPERIMENTAL_PROTOCOL.md`):**
   - Bảng sai số chu vi thước dây vs. file quét KIRI (3–5 mẫu tay thật).
   - Ảnh & bảng chấm điểm đeo thử mẫu in 3D tại lab.

## Chương 5. Thảo luận, Hạn chế & Kế hoạch Thesis (Discussion & Future Work)
1. **Đánh giá mức độ đạt mục tiêu Pre-thesis** (rút ngắn thời gian dựng mẫu nền từ hàng giờ xuống dưới 1 phút, giữ quyền kiểm soát lâm sàng & chỉnh sửa CAD linh hoạt).
2. **Hạn chế trung thực cần nêu rõ:**
   - Lỗ thoáng tạo theo quy tắc hình học (*rule-based*), chưa tối ưu theo ứng suất phần tử hữu hạn (FEA).
   - Chưa kiểm chứng lâm sàng trên bệnh nhân gãy xương (mới đánh giá hình học & độ vừa trên người khỏe mạnh).
3. **Kế hoạch triển khai cho Thesis kỳ sau:**
   - Chạy mô phỏng cơ tính **FEA (Static Stress)** trong Fusion 360 Simulation để tối ưu độ dày & mật độ lỗ.
   - In 3D so sánh vật liệu (PLA vs. PETG vs. TPU lót), thử nghiệm cơ học chịu uốn.
   - Tham vấn bác sĩ/kỹ thuật viên chỉnh hình và mở rộng thêm nẹp khuỷu gập góc.
