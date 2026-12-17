# Hướng dẫn sử dụng & Giải thích thông số — SplintFit Studio (`Desktop v4.4`)

> **Lưu ý phạm vi:** Phần mềm là **nguyên mẫu nghiên cứu tiền khóa luận (Pre-thesis)** ngành Kỹ thuật Y sinh. Mọi thông số mặc định là **giá trị hình học thử nghiệm**, **không phải chỉ định điều trị lâm sàng**.

---

## 1. Quy trình 5 bước (Từ file quét 3D đến in thử / Fusion 360)

### Bước 1 — Nạp file quét 3D (`1. Nạp Scan`)
- Nhấp đúp biểu tượng **`SplintFit Studio`** trên Desktop (hoặc chạy `python desktop/main_window.py`).
- Chọn đơn vị của file quét (`mm`, `cm`, hoặc `m`) rồi bấm **Chọn file `.stl / .obj / .ply`** (hoặc dùng mẫu thử có sẵn).
- **Kiểm tra đơn vị & chất lượng tự động:**
  - Nếu chiều dài scan `< 80 mm` hoặc `> 950 mm` (nghi sai đơn vị `m/cm`), app sẽ **cảnh báo đỏ ngay ở Bước 1** để bạn chọn lại đúng đơn vị.
  - App giữ nguyên quy tắc **No Hole Filling** (không tự động vá lỗ thiếu dữ liệu trên vùng tiếp xúc da).

### Bước 2 — Xác nhận loại nẹp & vùng thiết kế (`2. Chọn Vùng`)
- **Tự động đề xuất vùng an toàn:**
  - Nếu file quét có đầy đủ bàn tay & ngón cái, app tự bật **`Bọc qua lòng bàn tay (tự mở lỗ xỏ ngón cái)`**, tự căn hướng tách 2 mảnh đúng cạnh quay–trụ và đặt tâm vòm đúng gốc ngón cái (`t_z0 - 10 mm`).
  - Nếu file chỉ có cẳng tay–cổ tay, app tự chạy chế độ **nẹp cẳng tay–cổ tay** (không tạo lỗ ngón cái khi không có dữ liệu bàn tay).
- **Chỉnh thủ công trực tiếp trên 3D:**
  - **Cỡ lỗ xỏ ngón cái:** bấm nhanh **`Nhỏ`** (`32 mm`), **`Vừa`** (`36 mm`), hoặc **`Rộng`** (`44 mm`).
  - **Dịch lỗ ngón cái:** chỉnh trực tiếp ô **`Dịch lỗ ngón cái (từ đầu bàn tay, mm)`** để dịch vòm mở lên/xuống theo ý muốn.
  - **Đổi bên lỗ ngón cái:** bấm **`⇄ Đổi bên lỗ ngón cái`** nếu lỗ mở bị ngược phía.
  - **3 thanh trượt:** `1. Đầu phía khuỷu tay` (vòng xanh), `2. Đầu phía bàn tay` (vòng cam), `3. Xoay hướng tách 2 mảnh` (chấm tím). Sau khi kéo, bấm **`Cập nhật lại nẹp 3D theo vị trí vừa chỉnh`**.

### Bước 3 — Thiết lập thông số hình học (`3. Thiết Kế`)
Chọn nhanh 5 nhóm thông số thử nghiệm (hoặc mở **Tinh chỉnh nâng cao** cho kỹ thuật viên):

| Thông số | Tên tiếng Anh | Ý nghĩa & Đơn vị |
| :--- | :--- | :--- |
| Chiều dài nẹp | `Splint length` | Chiều dài vùng chi được nẹp bao phủ (`mm`). |
| Khoảng hở thoáng da | `Skin clearance` | Khoảng chừa hình học giữa da và mặt trong nẹp, **chưa tính lớp lót** (`mm`). |
| Độ dày lớp lót | `Padding thickness` | Không gian cộng thêm dành cho lớp mút đệm dự kiến (`mm`). |
| Độ dày thành nẹp | `Shell thickness` | Độ dày thành vật liệu của vỏ nẹp STL (`mm`, mặc định `3,2 mm`). |
| Khe ghép 2 mảnh | `Seam gap` | Khe hở vật lý đồng đều dọc trục giữa 2 mảnh nẹp (`mm`, mặc định `4,0 mm`). |
| Khoảng cách lỗ | `Hole pitch` | Khoảng cách tâm-tới-tâm giữa các lỗ thông khí tổ ong so le (`mm`). |
| Tỉ lệ kích thước lỗ | `Hole ratio` | Tỉ lệ đường kính lỗ trong mỗi ô lưới thiết kế (`0,25–0,65`). |
| Độ loe mép | `Rim flare` | Mức loe nhẹ ra ngoài tại 2 đầu mép nẹp chống cấn da (`mm`, mặc định `1,4 mm`). |
| Cửa ngón cái | `Thumb opening` | Vùng mở hình oval dành cho ngón cái (có **vành đặc 100%** bao quanh không đục lỗ). |
| Khe dây đai | `Strap position` | 3 dải ngang đặc có khe luồn dây dán Velcro tại vị trí 20%, 50%, 80% chiều dài. |

### Bước 4 — Kiểm tra 3D & QA Gate (`4. Kiểm Tra`)
- Xoay kiểm tra **cả 2 mặt (mặt mu & mặt lòng)**, kéo thanh **`Tách 2 mảnh`** ở thanh dưới để soi mặt trong và bật **`Lưới Quad (Fusion Form)`** khi cần.
- **Chỉnh nhanh độ ôm khít (1 lần bấm):** bấm **`Siết ôm (1,3 mm)`**, **`Tiêu chuẩn (2,0 mm)`**, hoặc **`Nới rộng (3,5 mm)`** ngay đầu trang.
- **Hiểu đúng 3 mức trạng thái QA Gate:**
  - **Đạt (xanh lá):** Vượt qua kiểm tra hình học/định lượng.
  - **Cảnh báo (vàng):** Lỗi tư vấn ở đường OBJ Fusion (ví dụ 1 vài ô Quad gần gốc ngón cái có tỉ lệ > 3.0 hoặc khe hơi rộng) — **vẫn xuất được STL in thử**, nhưng cần kiểm tra kỹ nếu đưa OBJ sang Fusion 360.
  - **Chặn xuất (đỏ):** Lỗi nghiêm trọng bắt buộc (thiếu bề mặt, vỏ không kín, có điểm scan trong thành nẹp, sai đơn vị `m/cm`, hoặc lệch chu vi thước dây) — **hệ thống khóa xuất file** cho tới khi sửa xong.

### Bước 5 — Xuất file (Gói chuẩn 7 file, chuẩn hóa trục `+Z`)
Chọn thư mục lưu trên Windows, nhập **Mã ca** ẩn danh (ví dụ `A`, `CASE-001`) rồi bấm **`Xuất file in 3D & Fusion 360`**. Gói mặc định tạo đúng **7 file** đặt tên theo Mã ca:

| Nhóm | Tên file (ví dụ Mã ca = `A`) | Cấu trúc & Mục đích sử dụng |
| :--- | :--- | :--- |
| **Đường 1: In 3D thử trực tiếp** | `A-1_print.stl`, `A-2_print.stl` | **Vỏ kín có độ dày (`3,2 mm`), đã đục lỗ tổ ong, vành đặc cửa ngón cái & loe mép.** Nạp thẳng vào phần mềm slicer (Bambu Studio / Cura / PrusaSlicer) — **không bắt buộc qua Fusion 360**. |
| **Đường 2: Chỉnh dáng trong Fusion 360** | `A-1.obj`, `A-2.obj` | **Chỉ là mặt trong KHÔNG lỗ, KHÔNG độ dày** dạng lưới thuần tứ giác **100% All-Quad** đã bù co smoothing **PIA**. Dùng để chuyển sang T-Spline, kéo nắn *Edit Form* rồi tự `Thicken` ra ngoài. |
| **Đối chiếu & QA** | `A_scan.stl`, `qa_report.json`, `holes_spec.json` | File cánh tay gốc cùng hệ tọa độ `+Z` (đơn vị `mm`), báo cáo QA định lượng sau smoothing và danh sách tọa độ tâm/bán kính/pháp tuyến từng lỗ. |

---

## 2. Hướng dẫn 6 bước nhập vào Autodesk Fusion 360 (Education 2026)
1. Ở tab **`SOLID`**: kiểm tra `Browser → Document Settings → Units` đang là **`mm`**.
2. Bấm **`INSERT → Insert Mesh`** → chọn **`A-1.obj`** (*Unit: Millimeter*, **KHÔNG** bấm *Center / Move to Ground*) → **OK**.
3. *(Tùy chọn)* `Insert Mesh` thêm **`A_scan.stl`** để đối chiếu khe hở, rồi bấm biểu tượng con mắt trong `Bodies` để tạm ẩn khi chọn lưới.
4. Ở tab **`SOLID`**, bấm **`Create Form`** (khối màu tím) → vào **`UTILITIES → Convert`** → chọn **`Quad Mesh to T-Splines`** → chọn **`A-1`** → **OK**.
5. Dùng **`MODIFY → Edit Form`** (`Alt + 1`) để kéo nắn cục bộ vùng gò cái/mỏm xương → xong bấm **`FINISH FORM`**.
6. Sang tab **`SURFACE → CREATE → Thicken`** đẩy **RA NGOÀI** đúng độ dày (`3,2 mm` hoặc `-3,2 mm`) → tab **`SOLID → Fillet`** bo tròn mép `1 mm` → kiểm tra lại khe hở bằng **`INSPECT → Section Analysis`** với `A_scan.stl` trước khi lưu `.f3d` / xuất `.stl`.
