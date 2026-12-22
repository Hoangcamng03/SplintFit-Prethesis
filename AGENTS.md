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
- **Zero-Touch No Hole Filling & Cổng chặn lâm sàng AO Foundation:** Tuyệt đối không sửa hay tự vá lỗ thiếu dữ liệu trên mesh bệnh nhân; chặn xuất khi bản quét bị thủng vùng cổ tay–bàn tay.
- **Chạy thật, kết quả thật (Không giả định):** Mọi chỉ số, báo cáo QA và kết luận đều phải từ kết quả chạy kiểm thử thực tế trên dữ liệu thật.
- **Fusion 360 Form Compatibility:** Mọi file `.obj` xuất cho Fusion 360 phải là **100% All-Quad (4 vertices/face)**, đã bù co PIA và đồng bộ hệ tọa độ `mm` với `<MãCa>_scan.stl`.

## 3. Quy tắc tổ chức kho gọn sạch (Repository Hygiene — Single Source of Truth)
- **1 nhánh chính duy nhất (`main`) & 1 tag mới nhất:** Mọi bản cập nhật hoàn thiện đẩy thẳng lên `origin/main` và chỉ giữ 1 tag phiên bản mới nhất; xóa ngay nhánh phụ/nhánh thử nghiệm cũ sau khi xong.
- **Dọn dẹp sau mỗi mốc thay đổi tiến độ:** Bất kỳ file mã nguồn, ảnh chụp, script hay tài liệu phiên bản cũ nào đã được thay thế bởi bản mới phải được xóa khỏi cây thư mục hiện hành — chỉ giữ lại phiên bản mới nhất để dễ truy cập và tìm kiếm; toàn bộ lịch sử thay đổi được lưu gọn trong `LABNOTE.md`.
- **Tập trung tài liệu vào `docs/`:** Toàn bộ hướng dẫn (`USER_GUIDE.md`, Manual Word, Video demo), quy trình thực nghiệm, báo cáo benchmark và ảnh kiểm chứng mới nhất (`docs/images/`) đặt trong `docs/`; root chỉ giữ `README.md`, `LABNOTE.md`, `AGENTS.md`, `requirements.txt`, `START_STUDIO.bat`.
