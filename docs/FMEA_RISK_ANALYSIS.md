# Phân tích Rủi ro Kỹ thuật — FMEA 1 Trang (SplintFit Studio v4.2)

- **Phạm vi:** Quy trình bán tự động `Quét 3D (KIRI Engine) → SplintFit Studio v4.2 → (Tùy chọn) Fusion 360 Form → In 3D kiểm thử`.
- **Mục đích:** Tài liệu quản trị rủi ro sơ bộ (tham chiếu khung tư duy *ISO 14971*) cho báo cáo Pre-thesis Kỹ thuật Y sinh.
- **Lưu ý:** Toàn bộ thông số trong phần mềm là **giá trị nghiên cứu thử nghiệm**, **chưa có giá trị điều trị lâm sàng**.
- **Thang chấm điểm (1–5):** `S` (Mức độ nghiêm trọng), `O` (Khả năng xảy ra), `D` (Khả năng không phát hiện), `RPN = S × O × D`.

| ID | Công đoạn | Dạng lỗi (Failure Mode) | Hậu quả tiềm ẩn lên người đeo | Nguyên nhân kỹ thuật | S | O | D | RPN | Biện pháp kiểm soát hiện có trong v4.2 | Biện pháp cần bổ sung (Thesis) |
| :--- | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :--- | :--- |
| **F1** | Quét 3D | Sai tỉ lệ kích thước (scale drift) của KIRI Engine | Nẹp quá chật (chèn ép mạch/thần kinh) hoặc quá lỏng | Thiếu vật chuẩn khi quét ảnh quang trắc | 5 | 3 | 3 | **45** | Mục nhập chu vi đối chứng thước dây (`circumference_checks.csv`) + chặn xuất khi lệch ngưỡng | Gắn thẻ chuẩn ArUco / thanh đo kích thước cố định khi quét |
| **F2** | Quét 3D | Thiếu dữ liệu (lỗ hổng bề mặt) trên vùng tiếp xúc da | Tạo mặt nội suy giả gây cấn điểm hoặc loét tỳ đè | Bóng đổ, rung tay, góc quét khuất | 4 | 3 | 1 | **12** | Quy tắc cứng **No Hole Filling**: phát hiện cạnh biên hở trong ROI và từ chối dựng nẹp | Hướng dẫn chuẩn hóa ánh sáng & tư thế quét (`EXPERIMENTAL_PROTOCOL.md`) |
| **F3** | Chỉnh Form | Co bề mặt khi chuyển `Quad → T-Spline` (smoothing shrinkage) | Khoảng chừa thực tế giảm còn < 1 mm, cấn mỏm xương quay/trụ | Phép làm mượt Catmull-Clark kéo đỉnh vào phía lõm | 4 | 4 | 2 | **32** | **Bù co PIA (15 vòng)** trên lưới điều khiển + **QA Gate** kiểm tra khoảng chừa sau smoothing (`qa_report.json`) | Đo kiểm trực tiếp độ lệch sau Convert trong Fusion 360 trên 5–10 ca thật |
| **F4** | Tạo hình nẹp | Khe ghép 2 mảnh không đều hoặc quá hẹp | Hai mảnh chạm nhau hoặc không siết chặt được dây đai Velcro | Tính góc mở cố định theo 1 bán kính duy nhất | 3 | 3 | 1 | **9** | Tính góc mở `half(z)` **theo từng lát cắt `z`** + QA kiểm tra `seam_gap_measured` đồng đều ±1 mm | Thử nghiệm kéo-siết dây đai thực tế trên mẫu in 3D |
| **F5** | Cửa ngón cái | Lệch vị trí hoặc quá hẹp tại gốc ngón cái | Cấn kẽ ngón cái, hạn chế vận động đối chiếu ngón cái | Trục PCA tùy ý của file quét không trùng mặt phẳng giải phẫu | 4 | 3 | 2 | **24** | Tự nhận diện tâm 3D vòng ngón cái + tự xoay góc tách về cạnh quay–trụ + loe mép `1,4 mm` | Kiểm chứng thực nghiệm trên 5–10 tình nguyện viên khỏe mạnh (có biên bản đồng ý) |
| **F6** | In 3D & Mép | Mép nẹp sắc, vỡ lớp in (delamination) hoặc biến dạng nhiệt | Trầy xước da, gãy nẹp khi đeo | Chưa bo mép (Fillet), hướng in yếu, vật liệu PLA mềm khi gặp nóng | 4 | 3 | 2 | **24** | Loe mép `1,4 mm`, vỏ kín `watertight = True`, khuyến nghị PETG & bo mép trước khi đeo thử | Thử cơ tính uốn 3 điểm (3-point bending) & hướng dẫn hậu xử lý nhẵn mép |
| **F7** | Dữ liệu | Lộ dữ liệu nhận dạng người tình nguyện | Vi phạm quyền riêng tư nghiên cứu | Đặt tên file theo họ tên thật hoặc tải lên kho công khai | 3 | 2 | 2 | **12** | Mã hóa tên ca ẩn danh (`CASE-001`, `A`, `B`...), toàn bộ xử lý chạy **100% cục bộ offline** trên máy | Quy trình ẩn danh hóa & biểu mẫu đồng ý tham gia (Informed Consent) cho Thesis |

## Nguyên tắc bảo mật dữ liệu cá nhân (Data Privacy)
- **Không lưu trữ đám mây:** Toàn bộ file quét 3D và tệp xuất ra chỉ lưu cục bộ trên ổ đĩa người dùng.
- **Ẩn danh hóa bắt buộc:** Chỉ sử dụng mã ca (`CASE-001`, `VOL-01`...) — không ghi họ tên, ngày sinh hay thông tin định danh y tế vào tên file hoặc `qa_report.json`.
