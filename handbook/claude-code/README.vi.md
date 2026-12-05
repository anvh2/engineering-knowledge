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

## CLI reference và tương thích

Đối chiếu tài liệu ngày 2026-12-05. Kiểm tra `claude --version` và `claude --help` trước khi áp dụng hướng dẫn phụ thuộc phiên bản.

| Vị trí | Lệnh | Mục đích |
| --- | --- | --- |
| Shell | `claude --continue` | Tiếp tục công việc local gần đây |
| Shell | `claude --resume` | Chọn session đã lưu |
| Interactive | `/context` | Kiểm tra thành phần context |
| Interactive | `/memory` | Kiểm tra nguồn instructions và memory |
| Interactive | `/clear` | Reset hội thoại cho việc không liên quan |
| Interactive | `/compact` | Tóm tắt hội thoại |
| Interactive | `/model` | Chọn model khả dụng |
| Interactive | `/usage` | Xem usage khi được hỗ trợ |
| Interactive | `/doctor` | Chẩn đoán cài đặt |

### Tương thích instructions

Đọc trực tiếp AGENTS.md cần Claude Code từ 2.1.277 và phụ thuộc cấu hình. Theo mặc định được mô tả, CLAUDE.md của project ưu tiên hơn discovery AGENTS.md trực tiếp. Client cũ có thể dùng chung AGENTS.md qua import trong CLAUDE.md. Tránh inject trùng qua hooks. Kiểm tra nguồn thực tế thay vì giả định quy tắc Codex áp dụng.

### Khôi phục context

Nếu session mới lớn, kiểm tra memory và instructions trước khi đổi cấu hình. Nếu một tool result chiếm phần lớn, yêu cầu đoạn trích có giới hạn. Nếu compaction liên tục đầy lại, thu hẹp input và chỉ giữ plan, bằng chứng liên quan. Resume không đảm bảo cache hit. Không bỏ native tools hoặc kiểm soát quyền chỉ để giảm baseline.

### Nguồn chính thức đã đối chiếu

- [Memory — AGENTS.md và instruction loading](https://code.claude.com/docs/en/memory)
- [How Claude Code works — session và context](https://code.claude.com/docs/en/how-claude-code-works)
- [Costs — usage và tối ưu](https://code.claude.com/docs/en/costs)
- [Troubleshooting — compaction và hiệu năng](https://code.claude.com/docs/en/troubleshooting)

Các nguồn xác nhận hành vi được mô tả, không phải kết quả test runtime local.
