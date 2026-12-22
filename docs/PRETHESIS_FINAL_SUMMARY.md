# BÁO CÁO TỔNG HỢP TIẾN ĐỘ & KẾT QUẢ PRE-THESIS (`v6.0` — Chốt phiên bản Pre-thesis)
## Đề tài: SplintFit Studio — Hệ thống bán tự động thiết kế nẹp cổ tay–cẳng tay 3D cá thể hóa kết hợp Autodesk Fusion 360

---

## 1. Thông tin định danh & Mốc chốt Pre-thesis

| Hạng mục | Thông tin xác thực |
| :--- | :--- |
| **Tên phần mềm** | **SplintFit Studio Desktop `v6.0`** (Windows native app — PyQt6 + PyVistaQt, chạy 100% offline) |
| **Trạng thái phiên bản** | **Chốt phiên bản `v6.0` cho Pre-thesis** (mọi nâng cấp lõi mới và kiểm chứng vật lý/lâm sàng chuyển sang giai đoạn Thesis) |
| **Kho mã nguồn (GitHub)** | `https://github.com/Hoangcamng03/SplintFit-Prethesis` (nhánh duy nhất `main`, tag `v6.0`, 25 mốc trong [LABNOTE.md](../LABNOTE.md)) |
| **Định vị khoa học** | *"Quy trình bán tự động từ dữ liệu quét 3D cánh tay đến mô hình nẹp cổ tay–cẳng tay cá thể hóa (STL in đứng FDM & OBJ 100% All-Quad cho Fusion 360 Form), có kiểm soát khoảng hở da, cổng chặn lâm sàng AO Foundation và báo cáo định lượng."* |
| **Phạm vi lâm sàng** | Nguyên mẫu nghiên cứu Pre-thesis — ưu tiên hình thái chính **nẹp cổ tay–bàn tay 2 mảnh mở ngón cái (`Open-Thumb Loop`)**; **chống chỉ định cho chi đang phù nề cấp**; chưa kiểm chứng vật lý/lâm sàng. |

---

## 2. Tiến trình phát triển (Mốc 1 → Mốc 25)

| Giai đoạn | Phiên bản / Mốc | Thành quả cốt lõi |
| :--- | :--- | :--- |
| **GĐ 1 — Khởi tạo & Lõi cơ bản** | `v1.0 → v3.2` (Mốc 1–14) | Xây dựng ứng dụng Desktop PyQt6 + PyVistaQt 5 bước, quy tắc an toàn *No Hole Filling*, tự động xác định vùng an toàn (Safe-Zone), xuất `.obj` 100% All-Quad cho Autodesk Fusion 360 Form. |
| **GĐ 2 — Giải phẫu bàn tay & QA** | `v4.0 → v4.9` (Mốc 15–23) | Mở rộng qua cổ tay–bàn tay có cửa ngón cái, bù co T-Spline **PIA** (Progressive Iterative Approximation), nhận diện tay Trái/Phải, đường viền mặt mu/mặt lòng độc lập chuẩn AO Foundation, 3 dây đai Velcro 20 mm, bo mép 3D 4 lớp, chuẩn hóa trục `+Z`, bộ test độ bền & đa dáng tay. |
| **GĐ 3 — Đối chứng lưới & Cảnh báo** | `v5.0` (Mốc 24) | Thử nghiệm A/B lưới Voronoi UV (`engine/voronoi_uv.py`) vs. lưới lục giác bo tròn đều; bổ sung bảng truy vết căn cứ khoa học [DESIGN_RATIONALE.md](DESIGN_RATIONALE.md) và cảnh báo chống chỉ định phù nề cấp. |
| **GĐ 4 — Vỏ hữu cơ 3D & Chốt Pre-thesis** | **`v6.0`** (Mốc 25) | Xây dựng động cơ **Direct 3D Surface-Offset Organic** (`engine/surface_splint.py`), 4 hình thái lâm sàng, đường ghép lượn sóng chống trượt trục (`Sinusoidal Anti-Shear`), đáy khuỷu phẳng in đứng FDM, lưới All-Quad cắt trên bề mặt 3D, **Cổng chặn lâm sàng AO Foundation**, gói cài đặt độc lập 1-click cho giảng viên (`8,97 MB`), Manual Word có ảnh minh họa ([SplintFit_Studio_v60_Manual.docx](SplintFit_Studio_v60_Manual.docx)) & Video thao tác thật `1m51s` ([SplintFit_v60_Demo.mp4](SplintFit_v60_Demo.mp4)). |

---

## 3. Phương pháp luận & Kiến trúc hệ thống (Dùng cho chương *Materials & Methods*)

### 3.1. Lưu đồ quy trình 5 bước & 2 đường xuất độc lập

```mermaid
flowchart TD
    A["1. Nạp bản quét 3D (.STL/.OBJ/.PLY, chọn đơn vị mm/cm/m)"] --> B{"Kiểm tra an toàn đầu vào\n(Tỷ lệ 80-950 mm & Zero-Touch No Hole Filling)"}
    B -->|"Sai đơn vị hoặc thủng cổ tay-bàn tay"| C["CHẶN LÂM SÀNG (BLOCKED)\nTô đỏ vị trí cạnh hở, yêu cầu quét lại"]
    B -->|"Đạt điều kiện hình học"| D["2. Xác nhận vùng thiết kế & Hình thái\n(Proximal, Wrist, Distal, Open-Thumb Loop)"]
    D --> E["3. Thiết lập thông số hình học\n(Hở da, Độ dày 3.5 mm, Đường ghép sóng, Lưới thoáng & Quad)"]
    E --> F["4. Tạo hình kép & Kiểm tra QA Gate\nDirect 3D Surface-Offset (STL) + Surface All-Quad PIA (OBJ)"]
    F --> G{"Kiểm tra QA\n(Watertight, 0 chạm da, 0 giao 2 mảnh)"}
    G -->|"Chặn xuất"| E
    G -->|"Đạt / Đạt kèm cảnh báo"| H["5. Xuất gói chuẩn 7 file (Trục +Z)"]
    H --> I["Đường A: *-1_print.stl, *-2_print.stl\nNạp thẳng Slicer in đứng FDM"]
    H --> J["Đường B: *-1.obj, *-2.obj (100% All-Quad)\nChỉnh Form/T-Spline trên Fusion 360"]
```

### 3.2. Nâng cấp cốt lõi về thuật toán tạo hình (`v4.x–v5.0` vs. `v6.0`)
- **Phương pháp cũ (`engine/cast_template.py` — Polar `r(θ, z)`):** Dùng tia cực trên mặt cắt 2D theo trục `Z`. Hạn chế khi gặp vùng phân nhánh bàn tay–ngón cái (tạo bậc chuyển tiếp bán kính lớn và khó ôm sát vòm kẽ ngón cái). Hiện chỉ giữ làm cấu trúc khung tham số dự phòng và hỗ trợ kiểm tra lát cắt.
- **Phương pháp mới (`engine/surface_splint.py` — Direct 3D Surface-Offset Organic):**
  1. Đẩy trực tiếp toàn bộ bề mặt lưới scan 3D ra ngoài theo pháp tuyến (`clearance + padding + 0,35 mm` bù trước Taubin) → ôm sát giải phẫu cổ tay, cạnh trụ và vòm kẽ ngón cái mà không sinh bậc.
  2. Cắt biên bằng trường vô hướng 3D mượt: mép gần phẳng vuông góc trục `Z` (đáy in đứng FDM), mép xa ngang đều dưới khớp MCP mặt mu và dưới nếp gấp lòng bàn tay mặt lòng, cắt gọn thân ngón cái (`pr > 18 mm`).
  3. Tách 2 mảnh bằng **đường ghép lượn sóng sin (`±4,5 mm`)** căn theo trục lớn giải phẫu quay–trụ để chống trượt dọc trục khi buộc dây đai.
  4. Đùn vỏ dày `3,5 mm` bo mép 4 lớp kết hợp **Taubin Smoothing bảo toàn thể tích** tạo gân tròn hữu cơ kiểu ActivArmor, đồng thời cắt lát trực tiếp trên bề mặt 3D để tạo **lưới All-Quad (`.obj`)** có thể chỉnh độ thưa/mịn (`12 / 8 / 5,5 mm`) dùng trực tiếp cho chế độ **Form (T-Spline)** trên Fusion 360.

### 3.3. Bảng thông số thiết kế & Căn cứ khoa học

| Thông số | Giá trị trong `v6.0` | Căn cứ kỹ thuật / y văn |
| :--- | :--- | :--- |
| **Độ dày thành nẹp (`thickness_mm`)** | `3,0–4,0 mm` *(mặc định `3,5 mm`)* | Khuyến nghị nẹp in FDM PLA/PETG có lỗ thoáng đủ độ cứng uốn; chặn `< 3,0 mm` khi có lỗ. |
| **Khoảng hở mặt trong (`clearance + padding`)** | `1,3 / 2,0 / 3,5 mm` *(mặc định `2,0 mm`)* | Giảm nguy cơ tỳ đè da/xương nhô, cho phép lót vải mỏng hoặc mút đệm. |
| **Đường viền đầu xa (`Dorsal / Volar trimline`)** | Cắt ngang dưới khớp MCP & nếp gấp lòng bàn tay | AO Foundation — bảo toàn biên độ gập khớp MCP 90° và vận động đối chiếu ngón cái. |
| **Đường ghép 2 mảnh (`seam_style`)** | Sóng sin chống trượt (`wavy`) hoặc thẳng (`straight`) | Khóa cơ học chống trượt dọc trục (axial shear) khi buộc 2 mảnh vỏ sò. |
| **Đáy gần khuỷu (`proximal base`)** | Cắt phẳng vuông góc trục `Z` | Thiết kế cho in 3D (DfAM) — dựng đứng 2 mảnh trên bàn in FDM hạn chế tối đa support. |
| **Lưới thoáng khí (`hole_pitch_mm`)** | `31 / 25 / 20 mm` hoặc vỏ kín | Giữ vùng đặc (`keep-out`) quanh cổ tay, mép viền, đường ghép & vành cửa ngón cái. |
| **Độ thưa/mịn lưới Quad (`quad_cell_mm`)** | `12 / 8 / 5,5 mm` | Lưới ô tứ giác điều khiển trực tiếp khi chuyển sang **Form (T-Spline)** trên Fusion 360. |
| **Hệ thống dây đai (`closure_system`)** | `2–4` dây Velcro *(mặc định `3` dây rộng `20 mm`)* | Tham chiếu Servi et al. (2024, *Annals of 3D Printed Medicine*) — bọc ngoài vỏ, không gờ lồi vào da. |
| **Chính sách lỗ quét (`hole_filling`)** | **Tắt 100% (*Zero-Touch No Hole Filling*)** | Không nội suy giả lên bề mặt da bệnh nhân; chặn lâm sàng khi bản quét thủng vùng cổ tay–bàn tay. |

---

## 4. Tổng hợp kết quả kiểm thử thực nghiệm (Dùng cho chương *Results*)

> **Ghi chú khoa học:** Toàn bộ số liệu dưới đây là **kết quả chạy thật trên máy tính** (không ước lượng). Đây là **kiểm chứng hình học phần mềm**, chưa thay thế kiểm chứng in 3D vật lý, cơ học và lâm sàng.

### 4.1. Kiểm thử hồi quy tự động (`tests/test_desktop_app.py`)
- **Kết quả:** **PASS 2/2 (`60,34s — OK`)**.
- **Nội dung xác minh:** Trọn quy trình 5 bước, xuất đúng 7 file chuẩn hóa trục `+Z`, kiểm tra **100% All-Quad** trên cả 2 file `.obj`, chặn sai đơn vị (T07), chặn xuất khi QA lỗi (T16), và tính lặp lại (T17).

### 4.2. Kiểm thử trên 7 mẫu cánh tay quét thật (sau Cổng chặn lâm sàng AO Foundation)

| Mẫu quét thật | Cạnh hở trên scan | Kết quả `v6.0` | Thời gian | Hình thái & Chiều dài | Hở STL Min / P5 | Chạm da / Kín khối | Lưới `.obj` All-Quad |
| :--- | :---: | :--- | :---: | :--- | :---: | :---: | :---: |
| `Artec3D_Eva_Arm_arm.stl` | 0 | **PASS** | 31,0 s | `Open-Thumb Loop` · 248 mm | 1,46 / 2,06 mm | 0 / Kín | 1.050 ô (100% Quad) |
| `Mesh_Tay_Khoi.stl` *(khuỷu gập 90°)* | 1.061 | **PASS** | 37,3 s | `Open-Thumb Loop` · 253 mm | 1,53 / 2,07 mm | 0 / Kín | 1.136 ô (100% Quad) |
| `tay2.stl` *(bàn tay khép cong)* | 539 | **PASS** | 36,4 s | `Open-Thumb Loop` · 270 mm | 1,55 / 2,04 mm | 0 / Kín | 864 ô (100% Quad) |
| `tay1.stl` *(rách dọc cẳng tay–gò cái)* | 1.848 | **BLOCKED (Đúng)** | 9,0 s | Chặn lâm sàng AO Foundation | — | Tô đỏ vết hở | — |
| `tay3.stl` *(lỗ oval cạnh quay cổ tay)* | 1.011 | **BLOCKED (Đúng)** | 8,5 s | Chặn lâm sàng AO Foundation | — | Tô đỏ vết hở | — |
| `tay4.stl` *(rách dọc cạnh quay cổ tay)* | 937 | **BLOCKED (Đúng)** | 8,1 s | Chặn lâm sàng AO Foundation | — | Tô đỏ vết hở | — |
| `tay5.stl` *(khuyết nửa mặt cẳng tay)* | 2.491 | **BLOCKED (Đúng)** | 7,8 s | Chặn *No Hole Filling* | — | Tô đỏ vết hở | — |

- **Giải thích nhất quán số liệu:** Bảng [MULTI_HAND_BENCHMARK.md](MULTI_HAND_BENCHMARK.md) được chạy lúc `21/12 15:15` (trước khi bật Cổng chặn AO Foundation nên `tay3, tay4` còn ở dạng ống cẳng tay `149 mm`); sau khi bổ sung Cổng chặn lâm sàng AO Foundation (Mốc 25), `tay1, tay3, tay4` đều chuyển sang **BLOCKED** đúng nguyên tắc bất động cổ tay. Mẫu tay trái `Hand & Forearm Full` đạt `PASS_WITH_WARNINGS` (`277 mm`, `stl_min = 1,59 mm`, `0` chạm da).

### 4.3. Kiểm thử độ bền tổng hợp 9 kịch bản ([STRESS_TEST_REPORT.md](STRESS_TEST_REPORT.md))
- **Bất biến góc xoay trục (`10°` & `20°`):** Kết quả giống hệt baseline (`len = 247,7 mm`, `0` chạm da).
- **Xác minh an toàn *No Hole Filling* (đục lỗ giả `10 mm` trong ROI):** Bị từ chối an toàn sau **`0,75 giây`**.
- **Ngưỡng chịu nhiễu & mật độ lưới:** Vượt qua nhiễu Gauss `σ = 0,5 mm`, giảm lưới xuống `~20k` tam giác (`7,15s`), phóng/thu `±15%`; từ chối an toàn khi nhiễu quá nặng `σ = 1,0 mm` (`3,6s`).

### 4.4. Bằng chứng thực nghiệm củng cố chính sách *Zero-Touch No Hole Filling*
- Khi chạy thử vá phẳng cục bộ (`fill_holes ≤ 25 mm`) trên `tay3.stl` trong thí nghiệm tách biệt: dù hình dáng nhìn mượt, miếng vá phẳng cắt dây cung hơi lõm vào cổ tay làm **khoảng hở cục bộ tụt xuống còn `0,76 mm`**. Kết quả này chứng minh bằng số liệu rằng **không nên sửa trực tiếp mesh bệnh nhân** mà giữ 100% *Zero-Touch* cho Pre-thesis và chuyển giải pháp xử lý ở tầng vỏ nẹp sang Thesis.

---

## 5. Hạn chế trung thực & Thảo luận (Dùng cho chương *Discussion & Limitations*)

1. **Chưa kiểm chứng vật lý, cơ học và lâm sàng:** Chưa in 3D mẫu thực tế (PLA/PETG), chưa đo sai số bản in so với thiết kế, chưa thử độ bền uốn và chưa đánh giá biên độ vận động/áp lực tiếp xúc trên người khỏe mạnh.
2. **Chưa đo định lượng độ lệch sau Convert T-Spline trên Autodesk Fusion 360 cho `v6.0`:** File `.obj` đã được xác minh 100% All-Quad ở mức phần mềm, cần kiểm chứng trực tiếp trên Fusion 360 ở giai đoạn kế tiếp.
3. **Tính nhất quán của một số chỉ số QA phụ trợ trong `v6.0` (đưa vào kế hoạch sửa ở Thesis):**
   - Một số chỉ số phụ (`pia_compensation`, `seam_gap_measured`) vẫn kế thừa từ khung tham số cũ thay vì đo lại trên chính geometry cuối của `surface_splint.py` (dẫn tới cảnh báo `pia_min = 0,035 mm` trên `tay2` dù `stl_min = 1,55 mm`).
   - Tại hàng chuyển tiếp sát cửa ngón cái của lưới Quad, `Quad AR max` vượt `3,0` (`6,99–15,42`) dù `AR trung bình = 1,33–1,37`.
   - Trên vỏ `.stl` hữu cơ mới, hệ thống dây đai mới có mô phỏng 3D bọc ngoài, chưa tách riêng 3 dải nhựa đặc định vị dây đai ở cao độ `20%, 50%, 80%`.
4. **Phụ thuộc chất lượng bản quét đầu vào:** 4/7 mẫu trong bộ `Demo` bị rách/hở tại góc khuất cạnh quay–ngón cái do thao tác quét, đòi hỏi chuẩn hóa quy trình quét (Scanning Protocol) khi thu thập dữ liệu lâm sàng.

---

## 6. Lộ trình giai đoạn Thesis (Tháng 2 – 6/2027)

1. **Ổn định lõi phần mềm (`v6.1`):** Tính lại toàn bộ chỉ số QA/PIA/seam gap trên đúng geometry cuối của `surface_splint.py`; bổ sung 3 dải gia cường/rãnh định vị dây đai vật lý trên STL; tách riêng trạng thái xuất `stl_export_ready` / `obj_export_ready`; đồng bộ hóa toàn bộ báo cáo benchmark trên cùng 1 commit.
2. **Nghiên cứu thuật toán *Non-Contact Relief Window / Outward Bridge*:** Xử lý lỗ quét nhỏ `≤ 20 mm` hoàn toàn ở **tầng vỏ nẹp** (mở lỗ thoáng hoặc bắc cầu giải áp lồi ra ngoài `+1,5 mm`) mà không sửa mesh bệnh nhân, kèm *Local Relief Mapping* cho các mỏm xương nhô (mỏm trâm quay, mỏm trâm trụ).
3. **Chế tạo thử & Kiểm chứng thực nghiệm:** In 3D mẫu thực tế (so sánh độ dày `3,0 / 3,5 / 4,0 mm` và kiểu lỗ thoáng), kiểm chứng Convert `.obj` trong Fusion 360, đo sai số hình học, thử nghiệm cơ học tại lab và đánh giá độ vừa / biên độ vận động (gập MCP 90°, đối chiếu ngón cái, gập khuỷu) trên tình nguyện viên khỏe mạnh.

---

## 7. Danh mục sản phẩm bàn giao Pre-thesis (`v6.0`)

- **Gói cài đặt chạy thử 1-click gửi giảng viên (`8,97 MB`, smoke-test PASS):** `SplintFit_Studio_v6.0_Demo_Package.zip` *(đóng gói độc lập cho thầy)*
- **Manual hướng dẫn sử dụng có hình minh họa (Word `.docx`):** [docs/SplintFit_Studio_v60_Manual.docx](SplintFit_Studio_v60_Manual.docx)
- **Video thao tác thật 5 bước (`1m51s`, H.264, mở Windows Explorer gốc):** [docs/SplintFit_v60_Demo.mp4](SplintFit_v60_Demo.mp4)
- **Nhật ký phát triển đầy đủ (Mốc 1 → Mốc 25):** [LABNOTE.md](../LABNOTE.md)
- **Bảng truy vết căn cứ khoa học & lâm sàng:** [docs/DESIGN_RATIONALE.md](DESIGN_RATIONALE.md)
- **Dàn ý báo cáo & quy trình thực nghiệm:** [docs/PRETHESIS_REPORT_OUTLINE.md](PRETHESIS_REPORT_OUTLINE.md) · [docs/EXPERIMENTAL_PROTOCOL.md](EXPERIMENTAL_PROTOCOL.md)
- **Báo cáo kiểm thử tự động:** [docs/MULTI_HAND_BENCHMARK.md](MULTI_HAND_BENCHMARK.md) · [docs/STRESS_TEST_REPORT.md](STRESS_TEST_REPORT.md)
