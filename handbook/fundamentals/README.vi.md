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

## Quản lý context và token

Context là tập thông tin model có thể sử dụng, không phải tổng token qua mọi request. Session dài có thể xử lý lại nội dung trước đó. Cached input vẫn là input; cách tính phí tùy provider. Không thể suy ra quota gói chỉ từ token.

| Dấu hiệu | Cần điều tra |
| --- | --- |
| Baseline session mới lớn | Instructions thực tế, memory index, mô tả tools và skill discovery |
| Tăng nhanh khi làm việc | Log lớn, đọc file lặp, test output dài và prompt trùng |
| Cache reuse thấp | Prefix thay đổi, model/config, thời hạn cache và ranh giới request |
| Nhiều vòng review | Tiêu chí mơ hồ, thiếu bằng chứng hoặc trách nhiệm không rõ |

Quy trình đề xuất:

1. Ghi phiên bản client, model, effort, revision và context ban đầu.
2. Kiểm kê nguồn instructions và phạm vi; phân biệt discovery với nạp thực tế.
3. Giữ quy tắc bảo mật và phê duyệt bắt buộc. Chỉ chuyển quy trình không liên quan sang skill có phạm vi sau review.
4. Backup trước khi đổi cấu hình; thay một biến rồi đo lại baseline.
5. So sánh kết quả được nghiệm thu, không chỉ token. Khôi phục nếu chất lượng hoặc an toàn giảm.

Ví dụ giả lập: request có 8.000 uncached và 32.000 cached input tokens thì tổng input là 40.000, tỷ lệ cache-read 80%. Không có nghĩa giảm 80% chi phí hoặc quota. Không cộng reasoning hai lần nếu provider đã tính trong output. Kiểm tra telemetry tích lũy hay theo request.

## Chọn model và delegation

Dùng effort thông thường cho sửa đổi nhỏ và kiểm tra deterministic. Tăng mức khi gặp kiến trúc mơ hồ, concurrency, bảo mật hoặc lỗi khó. Agent thứ hai hữu ích cho review độc lập, không phải lặp lại toàn bộ implementation. Cung cấp diff, tiêu chí và bằng chứng cho reviewer. Giao kiểm tra runtime cho operator thực sự quan sát được.

Đây là khuyến nghị kỹ thuật, không phải cam kết của provider.
