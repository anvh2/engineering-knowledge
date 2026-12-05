[EN](README.md) | **VI**

# OpenAI Codex

## Bắt đầu

Cài đặt và xác thực theo [tài liệu Codex chính thức](https://developers.openai.com/codex/cli). Mở repository đích và chạy `codex`. Kiểm tra thư mục làm việc, branch, sandbox và chính sách phê duyệt.

## Instructions và knowledge

Dùng [AGENTS.md theo phạm vi](https://developers.openai.com/codex/guides/agents-md). Kiểm tra instructions cấp người dùng và project thực sự áp dụng, kể cả thư mục lồng nhau. Không giả định mọi file ở thư mục cha đều được nạp. Tham chiếu Engineering Knowledge phù hợp đã phê duyệt từ revision được ghim; không inject handbook hoặc toàn bộ pack.

## Session và model

Dùng resume native cho task liên quan; mở session mới cho việc khác. Chọn model và reasoning effort được hỗ trợ qua client native hoặc cấu hình chính thức. Xem help của client đã cài và [CLI reference](https://developers.openai.com/codex/cli/reference) trước khi dùng flags hoặc lệnh tương tác. Slash command tương tác không nhất thiết là đối số shell.

## Tools và an toàn

Dùng [skills](https://developers.openai.com/codex/skills) và [MCP](https://developers.openai.com/codex/mcp) native khi cần. Giữ giới hạn sandbox và phê duyệt. Không cấp quyền không giới hạn chỉ để vượt qua test lỗi; báo blocker môi trường riêng với lỗi sản phẩm.

## Usage và xử lý sự cố

Xem usage/status native khi khả dụng. Phân biệt cached input, uncached input và output; kiểm tra reasoning đã nằm trong output hay chưa. Không cộng counter tích lũy như delta từng turn. Kiểm tra cấu hình thực tế và session identity trước khi chẩn đoán caching hoặc model selection.
