# SplintFit Studio — Project Engineering & Repository Rules (`AGENTS.md`)

Quy tắc bắt buộc cho mọi phiên làm việc trên kho mã nguồn `SplintFit Studio` (`D:\SplintFit3D\App`):

## 1. Quy trình bắt buộc trước khi chốt cập nhật app (Test-Before-Release)
Mọi thay đổi về lõi hình học (`engine/`) hoặc giao diện (`desktop/`) **phải vượt qua đầy đủ 3 bước kiểm chứng sau** trước khi báo hoàn thành hoặc đẩy lên GitHub:

1. **Kiểm thử hồi quy tự động (`tests/test_desktop_app.py`):**
   - Chạy `python -m unittest discover -s tests -v` và xác nhận `OK`.
2. **Chạy thử thực tế như Demo App & Kiểm tra trực quan 2 mặt:**
   - Khởi chạy `SplintFitStudioWindow` trên dữ liệu tay thật (`Artec3D_Eva_Arm_arm.stl` / `Hand and Forearm - Full.stl`).
   - Bắt buộc chụp và soi bằng mắt **ít nhất 2 mặt đối diện (mặt mu + mặt lòng xoay 180°)** cùng Bước 4 (QA Gate) và Bước 5 (xuất file).
3. **Chỉ cập nhật & phát hành khi mọi thứ ổn:**
   - Nếu có bất kỳ lỗi nào ở Bước 1 hoặc Bước 2 → sửa triệt để và chạy lại từ Bước 1.

## 2. Nguyên tắc bất biến của dự án Y sinh
- **No Hole Filling:** Tuyệt đối không tự vá lỗ thiếu dữ liệu trên vùng tiếp xúc da.
- **Fusion 360 Form Compatibility:** Mọi file `.obj` xuất cho Fusion 360 phải là **100% All-Quad (4 vertices/face)**, đã bù co PIA và đồng bộ hệ tọa độ `mm` với `<MãCa>_scan.stl`.

## 3. Quy tắc tổ chức kho gọn sạch (Repository Hygiene — Single Source of Truth)
- **1 nhánh chính duy nhất (`main`):** Mọi bản cập nhật hoàn thiện đẩy thẳng lên `origin/main`; không tạo nhánh phụ chồng chéo (như `studio-v2`) hay để tồn đọng nhiều tag trùng lặp.
- **Tập trung tài liệu vào `docs/`:** Toàn bộ hướng dẫn (`USER_GUIDE.md`), quy trình thực nghiệm, báo cáo benchmark và ảnh kiểm chứng (`docs/images/`) đặt trong `docs/`; root chỉ giữ `README.md`, `LABNOTE.md`, `AGENTS.md`, `START_STUDIO.bat`.
- **Làm tới đâu dọn tới đó:** Không tạo file tóm tắt trùng nội dung với `README.md` / `LABNOTE.md`; ảnh chụp phiên bản mới ghi đè thay cho ảnh phiên bản cũ trong `docs/images/`.
