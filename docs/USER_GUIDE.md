# Hướng dẫn sử dụng & Giải thích thông số — SplintFit Studio (`Desktop v6.0`)

> **Phạm vi nghiên cứu:** SplintFit Studio là **nguyên mẫu phần mềm nghiên cứu tiền khóa luận (Pre-thesis)** ngành Kỹ thuật Y sinh. Mọi thông số mặc định là **giá trị hình học thử nghiệm** tham chiếu y văn chỉnh hình (AO Foundation, Servi et al. 2024), **chưa kiểm chứng lâm sàng** và **chống chỉ định cho chi đang phù nề cấp**.

---

## 1. Hướng dẫn cài đặt & chạy thử trên máy tính Windows (Dành cho Giảng viên / Người đánh giá)

### Cách 1 — Chạy nhanh 1-click từ GitHub (Khuyên dùng)
1. **Cài Python 3.10 – 3.12** (nếu máy chưa có): tải tại [python.org/downloads](https://www.python.org/downloads/) — nhớ tích ô **"Add Python to PATH"** khi cài.
2. **Tải mã nguồn:** Truy cập [github.com/Hoangcamng03/SplintFit-Prethesis](https://github.com/Hoangcamng03/SplintFit-Prethesis) → bấm nút xanh **`Code`** → **`Download ZIP`** → giải nén vào một thư mục (ví dụ `D:\SplintFit-Prethesis`).
3. **Khởi chạy:** Nhấp đúp file **`START_STUDIO.bat`** trong thư mục vừa giải nén.
   - Lần chạy đầu tiên, script tự động tạo môi trường ảo `.venv` và cài các thư viện trong `requirements.txt` (mất khoảng 1–2 phút, cần có Internet).
   - Từ lần thứ 2 trở đi, ứng dụng mở ngay lập tức và chạy **100% cục bộ (offline)**.
4. **Dữ liệu mẫu có sẵn để thử ngay:** Trong thư mục `sample_data/` đã kèm sẵn file quét cánh tay thật **`Artec3D_Eva_Arm_arm.stl`** (đơn vị `mm`) cùng 2 mẫu giải phẫu tổng hợp để chạy thử trọn vòng 5 bước.

---

## 2. Giao diện tổng quan & Thanh công cụ 3D (Dưới khung nhìn 3D)

| Thành phần trên thanh dưới 3D | Tác dụng |
| :--- | :--- |
| **`Chi quét`** | Bật/tắt hiển thị mô hình 3D cánh tay bệnh nhân (màu da `#F5D0B5`). |
| **`Biên hở`** | Tô **màu đỏ** toàn bộ các cạnh hở/lỗ thủng của bản quét để phát hiện vùng thiếu dữ liệu. |
| **`Vỏ nẹp`** | Bật/tắt 2 mảnh vỏ nẹp hữu cơ in 3D (Màu Carbon `#1E293B` & Titan `#64748B`). |
| **`Vỏ mờ` (X-Ray)** | Làm mờ vỏ nẹp xuống `44%` để soi trực tiếp khoảng hở với da tay bên trong. |
| **`Dây đai`** | Hiển thị mô phỏng vị trí 2–4 dây đai Velcro bọc bên ngoài vỏ nẹp. |
| **`Lưới Quad`** | Hiển thị khung lưới **100% All-Quad** (màu cam & xanh dương) dùng để xuất sang Fusion 360 Form. Khi tích ô này, vỏ nẹp tự động mờ xuống `22%` để nhìn rõ từng ô tứ giác. |
| **`Mặt trong`** | Hiển thị bản đồ màu khoảng hở da (**Heatmap**) trên mặt tiếp xúc bên trong nẹp. |
| **Thanh trượt `Mờ chi:`** | Chỉnh độ mờ của cánh tay (`15–100%`; mặc định `100%` đặc để thấy ngay nếu vỏ nẹp phạm vào da). |
| **Thanh trượt `Tách:`** | Tách 2 mảnh nẹp **hướng ra ngoài** (`0–45 mm`) để kiểm tra mặt trong và đường ghép lượn sóng. |
| **Góc trên phải (Tay trái / Tay phải)** | Cho phép xác nhận hoặc đổi lại bên tay giải phẫu của bản quét. |

---

## 3. Quy trình thao tác chi tiết 5 bước & Giải thích toàn bộ thông số

### Bước 1 — Nạp file quét 3D (`1. Nạp Scan`)
- **Đơn vị file (`mm` / `cm` / `m`):** Chọn đúng đơn vị xuất từ máy quét hoặc ứng dụng KIRI Engine (mặc định `mm`).
- **Tự động dựng sẵn:** Tích ô *"Tự động xác định 3 mốc & dựng sẵn nẹp 2 mảnh"* để app tự nhận diện giải phẫu và dựng mẫu ngay khi mở file.
- **Khung *Trạng thái bề mặt quét*:** Báo số tam giác, chiều dài mẫu (`mm`), số cạnh biên hở và số khối bề mặt (tự lọc bỏ mảnh rác nếu có nhiều khối).
- **Hai cổng kiểm tra an toàn tự động ngay Bước 1:**
  1. **Kiểm tra tỷ lệ đơn vị (`80–950 mm`):** Cảnh báo đỏ nếu nghi sai đơn vị `m/cm`.
  2. **Nguyên tắc *Zero-Touch No Hole Filling* & Cổng chặn lâm sàng AO Foundation:** Không bao giờ sửa hay vá lỗ giả lên mesh bệnh nhân. Nếu bản quét bị thủng/rách tại vùng cổ tay–bàn tay khiến nẹp không thể băng qua khớp cổ tay, hệ thống **chặn xuất (`BLOCKED`)** và tô đỏ đúng vị trí vết hở để yêu cầu quét bổ sung.

---

### Bước 2 — Xác nhận vùng thiết kế & Hình thái lâm sàng (`2. Chọn Vùng`)
- **Bọc qua lòng bàn tay (tự mở lỗ xỏ ngón cái):** Tự động bật khi phát hiện bản quét có đủ cổ tay, bàn tay và ngón cái.
- **Hình thái lâm sàng (4 lựa chọn trực tiếp):**
  1. **`1. Vòng mở ngón cái (Open-Thumb Loop)`** *(Mặc định)*: Nẹp cổ tay–bàn tay dưới khuỷu, cắt ngang dưới khớp bàn–ngón (MCP) và mở cửa oval quanh ngón cái (đã cắt gọn thân ngón cái để ngón cái cử động tự do).
  2. **`2. Khoét chữ U tự do (Thumb-Free U)`**: Khoét chữ U sâu mở hoàn toàn vùng ngón cái và khớp cổ tay–bàn tay 1 (CMC).
  3. **`3. Ôm cố định ngón cái (Thumb Spica)`**: Kéo dài vỏ ôm đốt gần ngón cái (hướng nghiên cứu cố định xương thuyền / khớp CMC).
  4. **`4. Cẳng tay – cổ tay (Forearm Cuff)`**: Nẹp ống cẳng tay–cổ tay cơ bản.
- **Chỉnh cửa ngón cái nhanh:** Nút cỡ **`Nhỏ / Vừa / Rộng`**, ô **`Dịch lỗ ngón cái (mm)`** và nút **`⇄ Đổi bên lỗ ngón cái`**.
- **3 thanh trượt chỉnh trực tiếp trên 3D:**
  1. **`1. Đầu phía khuỷu tay (Vòng xanh)`**: Dịch đầu gần (cách nếp gấp khuỷu ~5 cm để gập khuỷu tự do).
  2. **`2. Đầu phía bàn tay (Vòng cam)`**: Dịch đầu xa (dừng dưới nếp gấp lòng bàn tay / khớp MCP để nắm bàn tay 90°).
  3. **`3. Xoay hướng tách 2 mảnh (Chấm tím)`**: Xoay góc đường tách hai mảnh (`0–180°`).

---

### Bước 3 — Thiết lập thông số hình học (`3. Thiết Kế`)

| Nhóm / Thông số | Tên kỹ thuật | Ý nghĩa & Vai trò y sinh |
| :--- | :--- | :--- |
| **0. Kiểu nẹp** | `bivalve` / `single` | Chọn **Nẹp 2 mảnh úp vào nhau** (dễ tháo lắp, ôm đều 2 mặt) hoặc **Nẹp 1 mảnh máng hở**. |
| **Kiểu đường ghép 2 mảnh** | `wavy` / `straight` | **Đường ghép lượn sóng chống trượt (`Sinusoidal Anti-Shear`)** giúp 2 mảnh khóa chống trượt dọc trục cẳng tay khi buộc dây, kết hợp **đáy khuỷu phẳng** để dựng đứng in FDM; hoặc chọn **Đường thẳng** truyền thống. |
| **1. Độ rộng bên trong nẹp** | `clearance_mm` + `padding_mm` | Khoảng chừa giữa da và mặt trong vỏ nhựa: **Rộng (`3,5 mm` — lót mút dày)**, **Vừa (`2,0 mm` — tiêu chuẩn)**, **Ôm sát (`1,3 mm`)**. |
| **2. Độ dày vỏ nhựa** | `thickness_mm` | Độ dày thành in 3D FDM (`3,0 / 3,5 / 4,0 mm`; mặc định `3,5 mm`). App chặn `< 3,0 mm` khi có lỗ thoáng để tránh vỡ lớp in. |
| **3. Độ thưa/khít lưới thoáng khí** | `hole_pitch_mm`, `hole_ratio` | Chỉnh cỡ & mật độ lỗ oval hữu cơ trên vỏ in 3D: **Thưa (`31 mm`)**, **Tiêu chuẩn (`25 mm`)**, **Khít (`20 mm`)**, hoặc **Vỏ kín**. Luôn giữ vùng đặc quanh cổ tay, mép viền & cửa ngón cái. |
| **Độ thưa/mịn lưới Quad Fusion** | `quad_cell_mm` | Chỉnh kích thước ô tứ giác của file `.obj` xuất sang Fusion 360 Form: **Lưới thưa (`12 mm`)** ít ô nhất, kéo *Edit Form* mượt; **Vừa (`8 mm`)**; **Mịn (`5,5 mm`)**. |
| **4. Kiểu mép đầu cổ tay** | `hand_notch_depth_mm` | Chỉ áp dụng khi tắt chế độ bọc bàn tay (khoét cong sâu / nhẹ / cắt thẳng). |
| **5 & 6. Hệ thống dây đai Velcro** | `strap_count`, `strap_width_mm` | Chọn **2 / 3 / 4 dây đai** và bề rộng **15 / 20 / 25 mm** bố trí ngoài vỏ (không tạo gờ lồi vào da). |
| **Tinh chỉnh nâng cao** | *(Accordion)* | Cho phép kỹ thuật viên nhập số lẻ chi tiết (`mm`, `độ`) cho khoảng hở, lót đệm, độ dày, loe mép, khe ghép, cỡ lỗ thoáng & lỗ ngón cái. |

---

### Bước 4 — Kiểm tra 3D & Cổng chất lượng QA Gate (`4. Kiểm Tra`)
- **4 thẻ KPI nhanh:** Chiều dài nẹp (`mm`), Độ dày thành (`mm`), Số lỗ thoáng & cấu hình dây đai, Độ hở mặt trong (`mm`).
- **Chỉnh nhanh độ ôm 1-click:** `Siết ôm (1,3 mm)` / `Tiêu chuẩn (2,0 mm)` / `Nới rộng (3,5 mm)`.
- **Đối chiếu chu vi thước dây (tùy chọn):** Nhập số đo chu vi thực tế trên tay bệnh nhân (đầu gần, giữa, cổ tay) để phát hiện sai lệch tỉ lệ của file scan.
- **3 mức trạng thái QA Gate:**
  - **Đạt (Xanh lá):** Vượt qua kiểm tra hình học kín khối, `0` điểm chạm da, `0` giao 2 mảnh và các ngưỡng QA.
  - **Cảnh báo (Vàng):** Vỏ STL in 3D vẫn hợp lệ (`watertight`, `0` chạm da), nhưng có lưu ý tư vấn (ví dụ 1 hàng Quad ở góc chuyển tiếp ngón cái có tỉ lệ cạnh `> 3,0` hoặc chiều dài `< 110 mm`).
  - **Chặn xuất (Đỏ):** Vi phạm điều kiện bắt buộc (thủng vùng cổ tay–bàn tay, sai đơn vị `m/cm`, vỏ hở/chạm da, lệch chu vi thước dây) — **khóa nút xuất file**.

---

### Bước 5 — Xuất file (Gói chuẩn 7 file, chuẩn hóa trục `+Z`)
Nhập **Mã ca** ẩn danh (ví dụ `A`, `CASE-001`), chọn thư mục lưu và bấm **`Xuất file in 3D & Fusion 360`**:

| Đường xuất | File tạo ra (ví dụ Mã ca = `A`) | Cấu trúc & Cách sử dụng |
| :--- | :--- | :--- |
| **Đường 1: In 3D trực tiếp (`.stl`)** | `A-1_print.stl`, `A-2_print.stl` | Vỏ hữu cơ 3D kín khối (`watertight`), dày `3,5 mm`, lỗ oval bo tròn Taubin, đường ghép lượn sóng, đáy khuỷu phẳng — **nạp thẳng vào Slicer (Bambu Studio / Cura / PrusaSlicer) để in đứng FDM**. |
| **Đường 2: Hiệu chỉnh CAD Fusion 360 (`.obj`)** | `A-1.obj`, `A-2.obj` | **Chỉ file `.obj` 100% All-Quad** (mặt trong trơn không lỗ, cắt trực tiếp trên bề mặt 3D, đã bù co PIA) mới dùng được lệnh `Convert → Quad Mesh to T-Splines` trong Fusion 360 Form. |
| **Đối chiếu & Kiểm định QA** | `A_scan.stl`, `qa_report.json`, `holes_spec.json` | Bản quét gốc nguyên vẹn cùng hệ trục `+Z` (đơn vị `mm`), báo cáo QA định lượng và tọa độ/thông số dây đai & lỗ thoáng. |

---

## 4. Hướng dẫn 6 bước nạp `.obj` vào Autodesk Fusion 360 (Form / T-Spline)
1. Ở tab **`SOLID`**: kiểm tra `Browser → Document Settings → Units` đang là **`mm`**.
2. Bấm **`INSERT → Insert Mesh`** → chọn **`A-1.obj`** (*Unit: Millimeter*, **KHÔNG** bấm *Center / Move to Ground*) → **OK**.
3. *(Tùy chọn)* `Insert Mesh` thêm **`A_scan.stl`** để đối chiếu khe hở, rồi bấm biểu tượng con mắt trong `Bodies` để tạm ẩn khi chọn lưới.
4. Bấm **`Create Form`** (khối màu tím ở tab `SOLID`) → **`UTILITIES → Convert`** → **`Quad Mesh to T-Splines`** → chọn **`A-1`** → **OK**.
5. Dùng **`MODIFY → Edit Form`** (`Alt + 1`) để kéo nắn cục bộ (ví dụ giải áp thêm mỏm trâm trụ/quay) → bấm **`FINISH FORM`**.
6. Sang tab **`SURFACE → CREATE → Thicken`** đẩy **RA NGOÀI** (`3,5 mm` hoặc `-3,5 mm`) → tab **`SOLID → Fillet`** bo mép `1 mm` → kiểm tra khe hở bằng **`INSPECT → Section Analysis`** với `A_scan.stl` → Lưu `.f3d` / Xuất `.stl`.
