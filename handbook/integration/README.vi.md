[EN](README.md) | **VI**

# Tích hợp knowledge

Đây là hướng dẫn setup cho con người, không phải instruction file. Dùng revision được owner phê duyệt; manifest approved trên branch chưa merge không đồng nghĩa release đã phát hành.

## 1. Chuẩn bị checkout cố định

Từ thư mục ngoài repository ứng dụng:

```sh
git clone https://github.com/anvh2/engineering-knowledge.git
cd engineering-knowledge
git checkout --detach v1.0.0
git rev-parse HEAD
python3 scripts/export.py --check
```

Ví dụ dùng tag release đầu tiên; kiểm tra tag tồn tại bằng git tag trước checkout, hoặc thay bằng commit SHA được owner phê duyệt. Ghi revision chính xác. Không âm thầm theo branch thay đổi liên tục. Nếu validation lỗi, dừng và điều tra thay vì sửa tay generated artifacts.

## 2. Chọn knowledge

Đọc manifest.json và chọn bootstrap entries approved phù hợp role và ngôn ngữ project. Thiếu roles hoặc languages nghĩa là không giới hạn theo chiều đó. Chỉ đọc guides, skills, references và lessons khi cần. Giới hạn bootstrap 24 KB tính theo byte nội dung, không phải token.

Ví dụ Go developer chọn nguyên tắc kỹ thuật, developer role và standards approved phù hợp. Reviewer chọn reviewer role thay thế. Ví dụ không phải danh sách đầy đủ: manifest là nguồn chính thức.

## 3. Cấu hình Claude Code

Trong repository ứng dụng, kiểm tra CLAUDE.md và instructions người dùng hiện có. Giữ ràng buộc project. Thêm đoạn instructions ngắn, có phạm vi:

```markdown
## Engineering knowledge
Use the owner-approved Engineering Knowledge checkout at <absolute-path>.
Read manifest.json and the approved bootstrap entries applicable to
the assigned role and project languages.
Read on-demand entries only when needed for the task.
Do not import the entire pack or handbook.
Report conflicting rules before changing scope.
```

Thay placeholder bằng đường dẫn thực tế có quyền đọc. Đây là yêu cầu discovery, không phải bằng chứng knowledge đã nạp. Với nội dung bắt buộc lúc khởi tạo, dùng native imports cho các file đã chọn nếu được hỗ trợ, giữ bootstrap budget. Không import cả thư mục. Kiểm tra /memory và /context trong session mới. Xem [hướng dẫn Claude Code](../claude-code/README.vi.md).

## 4. Cấu hình Codex

Thêm đoạn instructions tương tự vào AGENTS.md của ứng dụng, giữ instructions và phạm vi thư mục lồng nhau hiện có. Không chép toàn bộ knowledge vào AGENTS.md global. Đảm bảo sandbox đọc được checkout; nếu không, dùng bản sao project-local đã phê duyệt của các file được chọn hoặc xin quyền theo phạm vi. Không làm yếu sandbox. Kiểm tra instructions thực tế từ thư mục làm việc trong session mới. Xem [hướng dẫn Codex](../codex/README.vi.md).

## 5. Cấu hình Agentic Engineering

Chỉ dùng tính năng knowledge source hoặc pack import nếu build đã cài hỗ trợ. Đây là hợp đồng tích hợp, không cam kết tên nút UI cụ thể:

1. Chọn source revision đã phê duyệt hoặc dist/knowledge-pack.json được sinh từ revision đó.
2. Kiểm tra định danh nguồn, version và tính toàn vẹn entries.
3. Gán roles, standards phù hợp và ngôn ngữ project.
4. Preview execution context; xác minh không inject toàn bộ on-demand entries.
5. Chạy task thử có phạm vi nhỏ và kiểm tra context thực tế cùng trace evidence.

Không import handbook, research evidence hoặc cả repository làm agent instructions. Nếu build chưa hỗ trợ các bước trên, dùng setup native thủ công và ghi nhận capability còn thiếu.

## 6. Xác minh và cập nhật

Yêu cầu agent nêu role, source revision và rules áp dụng kèm file references. Đối chiếu manifest và native diagnostics; self-report không đủ chứng minh đã nạp. Dùng task deterministic nhỏ và review độc lập. Ghi kết quả và các kiểm tra bị chặn.

Khi nâng version, review source diff, validate pack mới, lặp lại selection và smoke checks, giữ revision cũ để rollback. Session hiện tại có thể giữ instructions cũ; mở session mới để đo baseline mới.

[Quay lại sổ tay](../README.vi.md)
