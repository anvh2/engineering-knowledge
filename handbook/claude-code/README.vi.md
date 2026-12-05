[EN](README.md) | **VI**

# Claude Code

## Bắt đầu

Cài đặt và xác thực theo [tài liệu Claude Code chính thức](https://code.claude.com/docs/en/overview). Mở terminal tại repository đích và chạy `claude`. Kiểm tra thư mục làm việc và branch trước khi cho phép sửa code.

## Instructions và knowledge

Dùng [CLAUDE.md và memory](https://code.claude.com/docs/en/memory) cho instructions theo phạm vi. Kiểm tra instructions cấp người dùng và project. Chỉ tham chiếu file Engineering Knowledge đã phê duyệt, phù hợp từ checkout được ghim revision; không dán toàn bộ JSON pack hoặc handbook vào instructions.

## Session và usage

Dùng `/context` để kiểm tra context, `/clear` cho việc không liên quan và `/compact` khi phù hợp. Tiếp tục session liên quan bằng cơ chế resume native. Dùng `/model` để chọn model khả dụng. Xem usage trong client hoặc dashboard tài khoản; không đồng nhất phần trăm context với quota gói.

## Skills, tools và permissions

Dùng [skills](https://code.claude.com/docs/en/skills) và [MCP](https://code.claude.com/docs/en/mcp) native có chọn lọc. Kiểm tra quyền tools và server bên thứ ba. Chỉ giao task độc lập, có phạm vi rõ; tránh nhiều agent điều tra trùng lặp. Không tắt cơ chế bảo vệ quyền để tiết kiệm thời gian.

## Xử lý sự cố

Nếu context tăng bất thường, kiểm tra instructions, tools, memory và lịch sử session. Nếu không resume được, mở session mới với task và phần việc còn lại, không chép toàn bộ transcript. Xem [CLI reference](https://code.claude.com/docs/en/cli-reference) cho tùy chọn theo phiên bản.
