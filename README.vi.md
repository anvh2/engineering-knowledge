[EN](README.md) | **VI**

# Engineering Knowledge

Kho tri thức kỹ thuật có thể tái sử dụng, dễ phân phối và độc lập với agent provider, dành cho kỹ sư và AI agents.

Engineering Knowledge cung cấp tri thức chuẩn hóa, engineering standards, skills và knowledge templates cho Agentic Engineering và các quy trình kỹ thuật khác.

## Bắt đầu

| Đối tượng | Tài liệu |
| --- | --- |
| Kỹ sư và đội ngũ | [Sổ tay kỹ thuật](handbook/README.vi.md) |
| Người dùng Claude Code | [Hướng dẫn Claude Code](handbook/claude-code/README.vi.md) |
| Người dùng Codex | [Hướng dẫn Codex](handbook/codex/README.vi.md) |
| Cấu hình knowledge | [Hướng dẫn từng bước](handbook/integration/README.vi.md) |
| Tích hợp agents | [Manifest](manifest.json) và [portable pack](dist/knowledge-pack.json) |

Handbook dành cho con người, không nằm trong manifest, distribution hoặc context tự động của agent. Chỉ gán knowledge đã phê duyệt và phù hợp.

## Mục tiêu

- Thiết lập nguồn chính thức duy nhất cho thực hành kỹ thuật.
- Đảm bảo kết quả nhất quán giữa kỹ sư, agents và projects.
- Lưu giữ tri thức độc lập với cá nhân, repositories và AI sessions.
- Nâng cao chất lượng, độ tin cậy, bảo mật và khả năng bảo trì.
- Cung cấp knowledge templates tái sử dụng cho Agentic Engineering.
- Nạp context có chọn lọc để giảm token không cần thiết.
- Độc lập với AI providers, harnesses và execution platforms.
- Cải tiến liên tục dựa trên kinh nghiệm và phản hồi đã xác minh.

## Nguyên tắc

- Markdown là nguồn chính thức.
- JSON được sinh để phân phối và tích hợp.
- Knowledge xác định điều kỹ sư và agents cần biết.
- Standards xác định quy tắc và ràng buộc bắt buộc.
- Guides mô tả conventions và implementation patterns.
- Skills mô tả quy trình thực thi, lệnh và xác minh.
- Lessons lưu bài học tái sử dụng từ sự cố, lỗi và kinh nghiệm.
- Chỉ nạp context cần thiết cho role, project và task hiện tại.
- Tránh trùng lặp, instructions không cần thiết và phụ thuộc provider.
- Không phân phối bằng chứng mật, credentials hoặc dữ liệu repository riêng tư.

## Cấu trúc

| Đường dẫn | Trách nhiệm |
| --- | --- |
| `handbook/` | Hướng dẫn dành cho con người, không export vào knowledge pack. |
| `knowledge/ENGINEERING.md` | Nguyên tắc kỹ thuật cốt lõi. |
| `knowledge/roles/` | Định nghĩa role và trách nhiệm. |
| `knowledge/standards/` | Quy tắc và ràng buộc bắt buộc. |
| `knowledge/guides/` | Implementation patterns và ví dụ đã được owner duyệt. |
| `knowledge/profiles/` | Stack, tools và conventions của project hoặc team. |
| `knowledge/references/` | Tài liệu kỹ thuật và ví dụ chi tiết. |
| `knowledge/skills/` | Quy trình thực thi và xác minh. |
| `knowledge/lessons/` | Bài học kỹ thuật tái sử dụng. |
| `research/` | Nguồn, phương pháp, calibration và quyết định kỹ thuật. |
| `scripts/` | Công cụ validation, generation và export. |
| `dist/` | Artifacts phân phối được sinh tự động. |

## Nạp context

Hành vi nạp knowledge được định nghĩa trong manifest.json.

### Bootstrap

Nạp nguyên tắc thiết yếu, role của agent và standards phù hợp với role và ngôn ngữ project.

- Dùng `load: bootstrap`.
- `roles` liệt kê roles áp dụng; nếu thiếu thì áp dụng mọi role.
- `languages` liệt kê ngôn ngữ project; nếu thiếu thì trung lập ngôn ngữ.
- Mỗi entry có `status` là `draft` hoặc `approved`.
- Tối đa 24 KB nội dung document mỗi role, không tính frontmatter, kiểm tra với mọi ngôn ngữ bật.
- Consumer bỏ qua roles và languages sẽ nạp mọi bootstrap entry như trước; các trường này là bổ sung trong schemaVersion 1.

### On Demand

Nạp guides, references, skills, lessons và profiles khi task cần. Guide chapters khoảng 6 KB; chủ đề lớn được chia phần, ví dụ 05 và 05b.

- Dùng `load: on-demand`.
- Chọn theo role, project, công nghệ và task.
- Chỉ nạp tài liệu hoặc phần liên quan.
- Tránh nạp lặp context không thay đổi.

## Knowledge Groups

Group hỗ trợ hiển thị và discovery, không cấp quyền nạp hàng loạt. YAML frontmatter của mỗi file Markdown là nguồn chính thức cho primary group và capabilities phân cách bằng dấu phẩy. Manifest định nghĩa chín group IDs và display titles; exporter sao chép metadata vào manifest và pack. Không sửa tay grouping fields được sinh.

Thêm knowledge không tự mở rộng bootstrap prompt. Mỗi entry vẫn được chọn độc lập theo role, language, loading policy và nhu cầu task. Available không chứng minh agent đã đọc.

## Document Metadata

Mỗi knowledge document bắt đầu bằng YAML frontmatter, gồm group và capabilities. Markdown là nguồn chính thức; exporter sao chép title và description vào manifest và pack. Lệnh --check thất bại nếu một trong hai file lỗi thời.

```markdown
---
title: Go engineering standard
description: Go rules for formatting, errors, context, goroutines, logging, error translation, globals and outbound calls.
group: development
capabilities: backend, coding-standards
---
# Go engineering standard
```

| Key | Bắt buộc | Quy tắc |
| --- | --- | --- |
| title | Có | Tên tiếng Anh tối đa 80 ký tự, không dấu chấm cuối, duy nhất. |
| description | Có | Một câu tiếng Anh 20–200 ký tự mô tả phạm vi ngoài title. |
| group | Có | Một primary ID từ groups trong manifest. |
| capabilities | Có | Discovery tags phân cách dấu phẩy, không rỗng, không trùng. |
| name | Chỉ skills, tùy chọn | Skill identifier cho harness đọc trực tiếp SKILL.md. |

- Mỗi dòng một key: value. Dùng dấu ngoặc kép nếu value chứa dấu hai chấm theo sau bởi khoảng trắng, khoảng trắng theo sau bởi dấu thăng, hoặc bắt đầu bằng YAML indicator như dấu gạch ngang, ngoặc vuông hay dấu sao; value được quote không chứa dấu ngoặc kép hoặc backslash.
- Không cho phép keys khác. Identity và loading (id, path, kind, load, status, roles, languages) nằm trong manifest.
- content trong pack là toàn bộ file, gồm frontmatter; sha256 hash toàn bộ nội dung. Pack cũ chưa có title hoặc description vẫn hợp lệ theo schemaVersion 1.

### Thêm document

1. Tạo Markdown dưới knowledge/<kind>/ với frontmatter trên.
2. Thêm entry vào manifest với id, path, kind, load, status và roles/languages nếu phạm vi bị giới hạn. Không thêm tay title, description, group, capabilities.
3. Chạy python3 scripts/export.py để sinh lại manifest và dist/knowledge-pack.json.
4. Chạy exporter --check và unit tests; commit Markdown, manifest và dist cùng nhau.

## Chọn kiến trúc

Ghi language và architecture trong project profile đã duyệt, ví dụ language: go, architecture: modular-monolith. Chọn go-monolith cho modular monolith và go-service cho service-oriented projects. Shared standards áp dụng cả hai. Đây là profile conventions, không phải manifest fields mới. Tìm chapters phù hợp theo nhu cầu. Ghi ngoại lệ legacy theo phạm vi, rules bị ảnh hưởng và lý do (GEN-06).

## Tích hợp Agentic Engineering

Repository cung cấp knowledge templates tái sử dụng cho Agentic Engineering. Thiết kế tích hợp hỗ trợ:

- Import từ repository hoặc generated pack.
- Quản lý knowledge độc lập provider.
- Liên kết knowledge với roles, agents và projects.
- Nạp knowledge phù hợp lúc khởi tạo và thực thi.
- Cập nhật từ nguồn có version.
- Tái sử dụng giữa nhiều teams và projects.

Engineering Knowledge sở hữu nội dung, cấu trúc, validation và distribution. Agentic Engineering sở hữu import, management, assignment, context loading và execution.

Khả năng thực tế phụ thuộc phiên bản Agentic Engineering đã cài. Xem [hướng dẫn tích hợp](handbook/integration/README.vi.md) và xác minh trên build đang dùng.

## Continuous Learning

Working agent đánh giá phản hồi owner, không tự thêm vào knowledge base. Bootstrap trigger trỏ đến knowledge-contribution skill on-demand. Ưu tiên sửa hoặc tái sử dụng rules hiện có trước khi thêm mới; quyết định riêng project nằm trong project.

Khi được phép đóng góp, dùng source checkout riêng, validate, regenerate pack và mở knowledge PR riêng. Owner review kiểm soát promotion và release. Active sessions giữ revision gốc; sessions sau dùng revision đã đồng bộ. Đây là quy trình skill-driven, không phải tính năng automatic write-back đã triển khai.

Giới hạn bootstrap 24 KB mỗi role giữ nguyên. Lessons và benchmark evidence không phải bootstrap material; raw evidence giữ riêng tư. Xem skill để biết ví dụ architecture review và trường hợp không cần thay đổi.

## Distribution

Markdown là nguồn chính thức. dist/knowledge-pack.json là offline export của manifest và Markdown, được sinh bằng scripts/export.py.

- Không sửa tay generated artifacts.
- Regenerate pack khi source thay đổi.
- Validate trước khi phân phối.
- Giữ identifiers, references và loading metadata.

## Commands

```sh
python3 scripts/export.py
python3 scripts/export.py --check
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Dùng export.py để validate sources và sinh metadata trong manifest và pack. Dùng --check để xác minh artifacts đã commit còn đồng bộ.

## Validation

Validation bao gồm:

- Manifest và schema integrity.
- Orphan files và references không hợp lệ.
- Markdown code fences.
- Định dạng và tính duy nhất của rule identifiers.
- Source citations và decision references.
- Metadata: frontmatter, keys cho phép, title/description bắt buộc, giới hạn độ dài và title duy nhất.
- Applicability: status, roles, languages.
- Bootstrap budget mỗi role và kích thước guide chapters.
- Decision references trong rule citations.
- Tính nhất quán của manifest metadata và generated pack.
- Generic secret patterns.
- Local confidentiality denylist nếu có.

Chạy validation local trước mỗi commit. CI không truy cập private denylist.

## Confidentiality

- Giữ bằng chứng mật trong research/private/.
- Không commit hoặc export private research.
- Không phân phối credentials hoặc bằng chứng repository mật.
- Sanitize ví dụ trước khi công bố.
- Duy trì provenance trong research/sources.md.

## Status

Version 1.0.0 là release đầu tiên được owner duyệt, calibration dựa trên production Go services. Các knowledge entries đã công bố được owner duyệt theo D-01. Rule keywords giữ nguyên mức độ bắt buộc; research decisions chưa giải quyết vẫn mở. Các khoảng trống review về security CI, tooling portability và runtime loading enforcement được hoãn sang cải tiến tiếp theo.

Quyết định đã duyệt và chưa giải quyết được theo dõi trong [research/decisions.md](research/decisions.md); independent review gần nhất tại [research/reviews/claude-review.md](research/reviews/claude-review.md).

Xem [research/sources.md](research/sources.md) cho provenance và [research/CLAUDE_TASK.md](research/CLAUDE_TASK.md) cho phương pháp calibration.
