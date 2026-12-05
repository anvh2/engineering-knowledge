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

## CLI reference và tương thích

Đối chiếu tài liệu ngày 2026-12-05. Kiểm tra `codex --version` và `codex --help` theo phiên bản đã cài.

| Vị trí | Lệnh | Mục đích |
| --- | --- | --- |
| Shell | `codex resume` | Chọn session hiện có |
| Shell | `codex resume --last` | Tiếp tục việc gần đây tại thư mục hiện tại |
| Shell | `codex review --help` | Xem tùy chọn review |
| Shell | `codex mcp list` | Kiểm kê MCP servers |
| Shell | `codex login status` | Kiểm tra chế độ xác thực |
| Interactive | `/status` | Xem cấu hình session và usage khi hỗ trợ |

Không chạy `codex /status` trong shell: lệnh tương tác có thể bị hiểu là prompt. Dùng command picker của client nếu slash command không khả dụng.

### Discovery instructions

Codex dùng hướng dẫn global trong CODEX_HOME (thường là ~/.codex) và hướng dẫn project từ root repository tới thư mục làm việc. File override có thể thay thế instructions thông thường tại phạm vi đó. Giới hạn tổng project instructions mặc định được mô tả là 32 KiB, chỉnh qua project_doc_max_bytes. Ưu tiên instructions ngắn, có phạm vi thay vì tăng giới hạn. Kiểm tra thư mục và cấu hình thực tế sau resume.

### Xử lý sự cố

Nếu thiếu instructions, kiểm tra home directory, overrides, fallback filenames và giới hạn kích thước. Nếu test lỗi vì sandbox, báo kiểm tra bị chặn và xin xác minh được phép thay vì tắt sandbox. Nếu usage cao bất thường, kiểm tra phạm vi request và tool output lặp trước khi đổi model.

### Nguồn chính thức đã đối chiếu

- [AGENTS.md — discovery và xử lý sự cố](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Developer commands — resume, review, MCP và status tương tác](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

Các nguồn xác nhận hành vi được mô tả, không phải kết quả test runtime local.
