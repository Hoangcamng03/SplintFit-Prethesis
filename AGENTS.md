# SplintFit Studio — Project Engineering & Release Rules (`AGENTS.md`)

Quy tắc bắt buộc cho mọi phiên làm việc trên kho mã nguồn `SplintFit Studio` (`D:\SplintFit3D\App`):

## 1. Quy trình bắt buộc trước khi chốt cập nhật app (Test-Before-Release)
Mọi thay đổi về lõi hình học (`engine/`) hoặc giao diện (`desktop/`) **phải vượt qua đầy đủ 3 bước kiểm chứng sau** trước khi báo hoàn thành hoặc đẩy lên GitHub:

1. **Kiểm thử hồi quy tự động (Unit & Regression Tests):**
   - Chạy `python -m unittest discover -s tests -v` và xác nhận `OK` (cả chế độ v3.2 cẳng tay–cổ tay, chế độ v4.0 cổ tay–bàn tay có cửa ngón cái, và kiểm tra 100% mặt 4 đỉnh All-Quad cho các file `.obj` xuất ra).
2. **Chạy thử thực tế như Demo App & Kiểm tra trực quan (Live Demo Verification):**
   - Khởi chạy `SplintFitStudioWindow` trên dữ liệu tay thật (ví dụ `D:\SplintFit3D\Data\Demo\Artec3D_Eva_Arm_arm.stl` và/hoặc `Hand and Forearm - Full.stl`) để kiểm tra luồng nạp file tự động nhận diện tối ưu.
   - Chụp ảnh giao diện 3D và kiểm tra trực quan bằng mắt: xác nhận cửa xỏ ngón cái nằm đúng vị trí giải phẫu, 2 mảnh ôm khít đều (~4 mm), không có gờ gập bất thường, không có điểm quét nằm trong thành nẹp và hiển thị tiếng Việt rõ ràng.
3. **Chỉ cập nhật & phát hành khi mọi thứ ổn:**
   - Nếu có bất kỳ lỗi nào ở Bước 1 hoặc Bước 2 → sửa triệt để và chạy lại từ Bước 1.
   - Chỉ khi mọi kiểm chứng đều đạt mới cập nhật `LABNOTE.md` (khi có mốc đáng chú ý), commit và đẩy lên nhánh `studio-v2` trên GitHub.

## 2. Nguyên tắc bất biến của dự án Y sinh
- **No Hole Filling:** Tuyệt đối không tự vá lỗ thiếu dữ liệu trên vùng tiếp xúc da.
- **Fusion 360 Form Compatibility:** Mọi file `.obj` xuất cho Fusion 360 phải là **100% All-Quad (4 vertices/face)** và giữ nguyên đơn vị `mm` đồng bộ hệ tọa độ với `<MãCa>_scan.stl`.
- **Bảo toàn nhánh Git:** Đẩy mã nguồn mới lên `origin/studio-v2`; không `force-push` lên `origin/main` khi chưa có xác nhận của người dùng.
