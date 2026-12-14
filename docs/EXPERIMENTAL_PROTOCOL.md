# QUY TRÌNH THỰC NGHIỆM QUÉT 3D, ĐO ĐỐI CHIẾU & IN THỬ (PRE-THESIS PROTOCOL)

Tài liệu chuẩn hóa quy trình thu thập dữ liệu tay người thật (tình nguyện viên khỏe mạnh) bằng **KIRI Engine**, đối chiếu sai số hình học và đánh giá mẫu nẹp in 3D tại phòng thí nghiệm cho báo cáo Pre-thesis.

---

## 1. Chuẩn bị trước khi quét (3–5 tình nguyện viên khỏe mạnh)
- **Đa dạng cỡ tay:** Chọn ít nhất 3–5 tình nguyện viên có chu vi cổ tay khác nhau (nhỏ / trung bình / lớn) để kiểm chứng tính tổng quát của phần mềm.
- **Vật chuẩn tỷ lệ (Scale Marker):** Đặt một thước thẳng hoặc khối lập phương kích thước biết trước (ví dụ **`50 mm`**) nằm gần cẳng tay trong cùng khung quét để kiểm tra tỷ lệ KIRI Engine.
- **Dụng cụ đo chuẩn (Ground Truth):** Thước dây mềm y tế (độ chia `1 mm`), bút đánh dấu da dễ xóa.

## 2. Tư thế tay & Quy trình quét KIRI Engine
1. **Đánh dấu 3 mốc đo trên da** bằng bút lông chấm nhỏ:
   - **Mốc 1 (Gần khuỷu — Proximal):** Cách nếp gấp khuỷu tay khoảng `40–50 mm` về phía cổ tay.
   - **Mốc 2 (Giữa cẳng tay — Mid):** Trung điểm giữa Mốc 1 và Mốc 3.
   - **Mốc 3 (Cổ tay — Distal):** Ngay trên mỏm trâm trụ/quay (nếp lằn cổ tay).
2. **Đo thước dây trước khi quét** (ghi vào Bảng 1 bên dưới):
   - Chu vi tại Mốc 1 ($C_1$), Mốc 2 ($C_2$), Mốc 3 ($C_3$) đơn vị `mm`.
   - Khoảng cách thẳng từ Mốc 1 đến Mốc 3 ($L$, đơn vị `mm`).
3. **Tư thế giữ tay cố định:** Cẳng tay đặt thoải mái trên giá đỡ hoặc giơ ngang ở tư thế trung tính (*neutral wrist*, cổ tay duỗi nhẹ ~10–15°, các ngón tay hơi thả lỏng, ngón cái tách nhẹ tự nhiên). Giữ tay bất động trong ~30–45 giây.
4. **Quay vòng 360° với KIRI Engine:** Quay đều xung quanh toàn bộ cẳng tay, cổ tay và bàn tay (chú ý quét kỹ mặt dưới cẳng tay và kẽ ngón cái để tránh lỗ thủng bề mặt). Xuất file định dạng **`.STL`** hoặc **`.OBJ`** (đơn vị `mm`).

---

## 3. Bảng ghi nhận dữ liệu thực nghiệm & Sai số kích thước

### Bảng 1: Đối chiếu số đo thước dây (Ground Truth) vs. File quét KIRI Engine

| Mã ca | Giới tính / Bên tay | $C_1$ thật (mm) | $C_1$ scan (mm) | Sai số $\Delta C_1$ (mm) | $C_2$ thật (mm) | $C_2$ scan (mm) | Sai số $\Delta C_2$ (mm) | $C_3$ thật (mm) | $C_3$ scan (mm) | Sai số $\Delta C_3$ (mm) | Đạt ngưỡng ($\le 3$ mm)? |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `CASE-01` | | | | | | | | | | | |
| `CASE-02` | | | | | | | | | | | |
| `CASE-03` | | | | | | | | | | | |
| `CASE-04` | | | | | | | | | | | |
| `CASE-05` | | | | | | | | | | | |

### Bảng 2: Thông số thiết kế & Thời gian xử lý (SplintFit Studio → Fusion 360)

| Mã ca | Chế độ nẹp | Chiều dài nẹp (mm) | Thời gian dựng trong App (s) | Số lỗ thoáng / Số ô Quad | Convert T-Spline trong Fusion 360 | Thời gian hoàn thiện CAD (phút) | Ghi chú |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `CASE-01` | 2 mảnh / Có cửa ngón cái | | | | Đạt / Lỗi | | |
| `CASE-02` | | | | | | | |
| `CASE-03` | | | | | | | |

---

## 4. Quy trình in 3D thử nghiệm & Bảng đánh giá đeo thử (Lab Validation)
- **Thông số in tham khảo (FDM):** Vật liệu **PLA** hoặc **PETG**, chiều cao lớp `0,2 mm`, tường (wall loops) `3–4`, độ đặc (infill) `25–30%`, in đứng hoặc nghiêng có support gọn ở mép dưới.
- **Hoàn thiện sau in:** Gỡ support, mài nhẹ các cạnh nếu có bavia, lắp **3 dây đai Velcro** qua 3 dải khe đai và dán lớp mút mỏng (nếu thiết kế có `padding_mm > 0`).
- **Đánh giá trên tình nguyện viên khỏe mạnh** *(lưu ý: chỉ thử nghiệm độ vừa trên người khỏe mạnh, không thử trên bệnh nhân gãy xương khi chưa có xác nhận lâm sàng)*:

| Tiêu chí đánh giá | Thang điểm (1–5) | Ghi nhận thực tế & Điểm cần chỉnh |
| :--- | :---: | :--- |
| **1. Độ vừa vặn & không cấn xương** (mỏm trâm trụ/quay, gốc ngón cái) | / 5 | |
| **2. Độ dễ đeo / tháo lắp** (căn khớp 2 mảnh & siết dây Velcro) | / 5 | |
| **3. Độ ổn định cố định khớp cổ tay** (hạn chế gập/duỗi) | / 5 | |
| **4. Độ thoáng khí & độ êm mép viền** (loe mép + bo Fillet) | / 5 | |
