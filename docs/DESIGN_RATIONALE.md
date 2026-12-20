# Bảng Truy Vết Căn Cứ Thiết Kế Khoa Học & Lâm Sàng (`Design Rationale Matrix`)
## SplintFit Studio — Phiên bản `Desktop v5.0` (Research Prototype)

> **Chống chỉ định lâm sàng:** Không khuyến nghị sử dụng nẹp cứng cố định cho bệnh nhân đang phù nề cấp hoặc có nguy cơ phù nề tăng về sau. Mọi thông số dưới đây là thông số nghiên cứu cần bác sĩ chuyên khoa xác nhận theo từng chỉ định.

Tài liệu này giải trình lý do khoa học, cơ sinh học và lâm sàng cho **từng thông số và thành phần giao diện** xuất hiện trong SplintFit Studio, đồng thời phân tách minh bạch giữa:
- **Có căn cứ y văn / hướng dẫn lâm sàng** (được trích dẫn nguồn rõ ràng), và
- **Giả định kỹ thuật nguyên mẫu** (giá trị khởi điểm để chế tạo thử và kiểm chứng thực nghiệm trong giai đoạn Pre-thesis/Thesis, **chưa** phải thông số chỉ định điều trị).

---

## 1. Bảng truy vết thông số hình học & cơ học

| STT | Thông số / Tính năng | Giá trị mặc định & Dải | Lý do giải phẫu / cơ sinh học | Nguồn căn cứ / Trạng thái kiểm chứng |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Khoảng hở mặt trong (`clearance_mm` + `padding_mm`)** | `2,0 mm` (`1,3–3,5 mm`) | Quá chật gây tăng áp lực cục bộ, thiếu máu mô và đau; quá rộng làm giảm khả năng cố định khớp cổ tay. Dải `1,3–3,5 mm` cho phép tùy biến theo có/không lớp lót vải và mức độ sưng mô mềm. | **Y văn:** Các nghiên cứu nẹp cổ tay in 3D trên PubMed/MDPI thường dùng độ hở kỹ thuật số `1,0–3,0 mm` kết hợp không gian đệm. *Chưa đo độ vừa thực tế trên người.* |
| 2 | **Độ dày thành nẹp (`thickness_mm`)** | `3,5 mm` (`3,0–4,0 mm`; chặn `< 3,0 mm` khi có lỗ) | Vật liệu in 3D FDM có tính dị hướng giữa các lớp in (*anisotropy*) và bị giảm tiết diện chịu lực khi đục lỗ thoáng; độ dày `3,0–4,0 mm` giúp duy trì độ cứng chống uốn cổ tay và hạn chế nứt tách lớp. | **Y văn:** Tài liệu nẹp in 3D dùng `2,0–3,5 mm` cho vỏ đặc/SLS và `3,0–4,0 mm` cho vỏ FDM có lỗ thoáng. *Chưa thử uốn 3 điểm vật lý.* |
| 3 | **Sàn khoảng chừa từng đỉnh (`Exact Skin-Clearance Floor`) & Bao ngoài dương** | `≥ clearance_mm` (+0,15 mm) | Làm mượt lưới bằng bộ lọc thông thường dễ kéo mặt nẹp co vào trong tại các đoạn cong mạnh (cổ tay, xương trụ), gây cấn da ẩn. Ràng buộc bao ngoài dương `max(raw, smooth)` và kiểm từng đỉnh ngăn hoàn toàn việc phạm vào bề mặt scan. | **Nguyên tắc an toàn kỹ thuật** (đã kiểm chứng hình học trên 6 dáng tay khác nhau trong `docs/MULTI_HAND_BENCHMARK.md`). |
| 4 | **Đệm thoải mái vùng cổ tay (`Wrist Comfort Relief`)** | `+0,7 mm` (phân bố Gauss vùng mỏm trâm) | Mỏm trâm quay (*radial styloid*) và mỏm trâm trụ (*ulnar styloid*) là các vùng xương nhô sát da, có nguy cơ cao nhất bị loét tỳ đè hoặc đau cấn khi đeo nẹp cứng. | **Nguyên tắc lâm sàng:** AO Foundation khuyến nghị bảo vệ đặc biệt mỏm trâm quay & đầu dưới xương trụ. *Giá trị `+0,7 mm` là thông số nguyên mẫu cần đo áp lực kiểm chứng.* |
| 5 | **Loe mép đầu gần & đầu xa (`rim_flare_mm`)** | `1,6 mm` (dải `~15 mm` ở 2 đầu) | Mép nhựa cứng cắt thẳng dễ cứa vào da cẳng tay khi gập khuỷu hoặc cứa vào gốc ngón tay khi nắm bàn tay. Loe nhẹ ra ngoài giúp phân tán lực tiếp xúc tại mép. | **Nguyên tắc lâm sàng:** AO Foundation (*Casting of the wrist and forearm*). *Giá trị `1,6 mm` là thông số nguyên mẫu.* |
| 6 | **Đường viền Mặt mu (`Dorsal`) & Mặt lòng (`Volar`) độc lập** | Mặt mu dừng dưới MCP (`10 mm` phía trụ); Mặt lòng hạ dưới nếp gấp bàn tay (`7 mm`) & vòng gò ngón cái (`14 mm`) | Nguyên tắc **AO Foundation**: giữ tự do hoàn toàn khớp bàn–ngón tay (MCP) và nếp gấp lòng bàn tay xa để bệnh nhân nắm trọn 4 ngón và đối chiếu ngón cái thoải mái, đồng thời khớp ngang nhau tại cạnh trụ (`10 mm`). | **Nguyên tắc lâm sàng chuẩn (AO Foundation)** (*Casting of the wrist and forearm*). |
| 7 | **Cửa mở ngón cái (`thumb_opening`) + Loe vành `+2,2 mm`** | Dài `30 mm`, mở `18°` mỗi mảnh (`Nhỏ 14° / Vừa 18° / Rộng 24°`), vành đặc bao quanh | Cho phép ngón cái đối chiếu và vận động tự do mà **không khoét quá sâu vào mu/lòng bàn tay** (giữ nguyên độ cứng bất động khớp cổ tay & bàn tay); đồng thời giữ cầu nhựa kín tại kẽ ngón cái–ngón trỏ và loe viền tránh cứa gò ngón cái (*thenar eminence*). | **Nguyên tắc giải phẫu chức năng** + cho phép người dùng chỉnh thủ công cỡ (`Nhỏ/Vừa/Rộng`), vị trí (`mm`) và bên tay. |
| 8 | **Lưới Voronoi mật độ biến thiên bo góc (`voronoi_uv.py`)** | `cell 16,5 mm` (lớn giữa cẳng tay, nhỏ dần về 2 đầu), `rib ≥ 4,2 mm`, `margin ≥ 6,5 mm`, `corner_r 2,0 mm` | Phát triển theo nguyên lý lưới mở Voronoi kiểu ActivArmor & nghiên cứu TU Delft: thoát nhiệt, bay hơi mồ hôi, ngăn viêm da (*skin maceration*) và nhẹ tay; ràng buộc cứng `safe.contains(h)` loại bỏ 100% lỗ cắt cụt/mảnh nhọn ở biên; thanh gân `≥ 4,0 mm` an toàn in FDM và bo góc `2,0 mm` giảm tập trung ứng suất. | **Nguyên tắc lâm sàng & cơ học** (y văn nẹp in 3D PubMed/TU Delft + tham chiếu ActivArmor). *Chưa kiểm chứng cơ học thực nghiệm / FEA.* |
| 9 | **Vòng cổ tay–bàn tay đặc gia cường (`solid_v_band`)** | Đặc liền lạc ngang khớp cổ tay & cầu bàn tay | Khớp quay–cổ tay là vị trí chịu mô-men uốn lớn nhất khi bất động; giữ đặc toàn bộ vòng cổ tay–bàn tay giúp tối đa hóa độ cứng chống gập/duỗi cổ tay và loại bỏ hoàn toàn lỗ biến dạng tại mép vát chéo bàn tay. | **Nguyên tắc cơ sinh học kết cấu** (tránh giảm tiết diện chịu lực tại vùng ứng suất uốn cực đại). |
| 10 | **Hệ thống 3 dây đai Velcro (`strap_count`, `strap_width_mm`)** | `3 dây · rộng 20 mm` (khe cộng dung sai `+2 mm`) | Liên kết chắc hai mảnh nẹp, cho phép điều chỉnh lực siết khi tay thay đổi độ sưng, bố trí dây hoàn toàn ở mặt ngoài (không có chi tiết nhô vào da) và cấm đục lỗ thoáng cắt ngang vùng neo dây. | **Trích dẫn trực tiếp:** Servi et al. (2024), *Annals of 3D Printed Medicine*, 15, 100166 (quy trình 2 mảnh + 3 dây đai trên 20 bản quét); tham chiếu ActivArmor. |
| 11 | **Bù co làm mượt T-Spline (PIA)** | Lặp tiến có giảm chấn (12 vòng) | Khi chuyển lưới điều khiển All-Quad `.obj` sang bề mặt T-Spline trong Fusion 360, phép làm mượt Catmull-Clark làm bề mặt co vào trong gần da hơn so với lưới điều khiển. Bù PIA đẩy lưới điều khiển ra ngoài vừa đủ để bề mặt giới hạn sau làm mượt giữ đúng khoảng chừa. | **Cơ sở toán học CAD** (Catmull-Clark limit stencil `(1,4,1 / 4,16,4 / 1,4,1)/36`). *Cần đo đối chiếu trực tiếp sau Convert trên Fusion 360 thật.* |

---

## 2. Bảng truy vết các thành phần giao diện (UI)

| Thành phần giao diện | Vị trí | Lý do tồn tại |
| :--- | :--- | :--- |
| **Cảnh báo `Biên hở` (đỏ) & `No Hole Filling`** | Bước 1, Bước 4, khung 3D | Tuyệt đối không tự vá dữ liệu thiếu trên vùng tiếp xúc da vì bề mặt suy đoán có thể tạo gờ cứng gây cấn/loét da. |
| **Cảnh báo sai đơn vị (`< 80 mm` / `> 950 mm`) & Đối chiếu thước dây** | Bước 1 | Phát hiện ngay file quét xuất nhầm đơn vị (`cm`/`m` thay vì `mm`, đã chứng minh chặn đúng file thật `Revopoint_MIRACO` xuất hệ `cm`). |
| **3 mốc `1. Proximal` – `Wrist` – `2. Distal`** | Khung 3D (Bước 2–4) | Phân biệt rõ ranh giới đầu gần/đầu xa của nẹp với mốc giải phẫu cổ tay để tránh cản khớp khuỷu và khớp 4 ngón. |
| **Nhãn `Hướng tách 2 mảnh` (chỉ hiện ở Bước 2)** | Khung 3D (chỉ Bước 2) | Chỉ hỗ trợ căn đường tách 2 mảnh dọc cạnh quay–trụ lúc chọn vùng; tự động ẩn ở Bước 3–5 để không gây nhầm với mốc giải phẫu. |
| **4 ô chỉ số chính (`Chiều dài`, `Độ dày`, `Độ hở mặt trong`, `Lỗ thoáng / Dây đai`)** | Bước 4 | Toàn bộ là thông số có ý nghĩa lâm sàng & chế tạo trực tiếp cho bác sĩ/KTV. |
| **Chỉ số `Lưới Quad (.obj cho Fusion Form)` & giải thích 2 đường xuất** | Bước 5 | **Chỉ định dạng `.obj` 100% All-Quad** mới dùng được lệnh `Convert → Quad Mesh to T-Splines` trong Fusion 360; tách bạch hoàn toàn với file `.stl` tam giác dùng để in 3D trực tiếp. |
| **Thanh `Tách 2 mảnh` & `Mặt trong` (ẩn `Dây đai 3D` mặc định)** | Thanh đáy khung 3D | Cho phép bác sĩ/KTV mở đôi vỏ nẹp kiểm tra mặt trong tiếp xúc da không bị che khuất. |

---

## 3. Tài liệu tham khảo chính
1. **AO Foundation Surgery Reference.** *Casting of the wrist and forearm* & *Immobilization with a cast (carpal bones).* https://surgeryreference.aofoundation.org/
2. **Servi, M., Magherini, R., Volpe, Y., & Furferi, R. (2024).** An automatic procedure for modelling patient-specific wrist orthosis. *Annals of 3D Printed Medicine*, 15, 100166. https://doi.org/10.1016/j.stlm.2024.100166
3. **MSD Manual Professional Edition.** *How to apply a volar arm splint.* https://www.msdmanuals.com/
4. **Tổng quan hệ thống về nẹp cẳng tay in 3D (2022).** PubMed PMID: 35858868 — ghi nhận tiềm năng về độ thoáng và sự hài lòng người dùng, đồng thời nhấn mạnh cần thêm bằng chứng lâm sàng & cơ học.
