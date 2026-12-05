[EN](README.md) | **VI**

# Nguyên tắc AI engineering

- **Native first:** dùng tools, session lifecycle, compaction và caching của harness; không tự xây lại nếu chưa có bằng chứng thiếu sót.
- **Context tối thiểu đủ dùng:** cung cấp mục tiêu, ràng buộc, file liên quan và tiêu chí nghiệm thu; để agent tự tìm chi tiết.
- **Nạp dần:** giữ instructions ngắn; chỉ đọc hướng dẫn chi tiết khi cần.
- **Vệ sinh context:** phân biệt nội dung có sẵn, đã nạp và thực sự dùng. Kiểm tra instructions global và project trước khi dọn; bảo toàn quy tắc bảo mật và phê duyệt.
- **Session continuity:** tiếp tục session cho công việc liên quan; mở session mới cho việc khác. Tái sử dụng session không đảm bảo cache hit.
- **Chọn model:** chọn model và reasoning effort ít tốn kém nhất đáp ứng chất lượng; tăng mức khi có bằng chứng cần thiết.
- **Quota:** dung lượng context, input/output, cached input, chi phí và giới hạn gói là các chỉ số khác nhau.
- **Bằng chứng:** xác minh bằng test tái lập được, diff và commit cụ thể.
- **Con người kiểm soát:** yêu cầu phê duyệt cho thao tác phá hủy, thay đổi production và release.

## Đo trước khi tối ưu

So sánh các task tương đương với cùng model, effort, revision và tiêu chí nghiệm thu. Ghi chất lượng, thời gian, usage và mức can thiệp của con người. Không suy ra tiết kiệm chỉ từ kích thước file hoặc ước lượng context.
