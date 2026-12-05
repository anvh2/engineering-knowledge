[EN](README.md) | **VI**

# Engineering Knowledge

Kho tri thức kỹ thuật có thể tái sử dụng, độc lập với AI provider, dành cho kỹ sư và AI agents.

## Bắt đầu

| Đối tượng | Tài liệu |
| --- | --- |
| Kỹ sư và đội ngũ | [Sổ tay kỹ thuật](handbook/README.vi.md) |
| Người dùng Claude Code | [Claude Code](handbook/claude-code/README.vi.md) |
| Người dùng Codex | [Codex](handbook/codex/README.vi.md) |
| Cấu hình knowledge | [Hướng dẫn từng bước](handbook/integration/README.vi.md) |
| Tích hợp agents | [Manifest](manifest.json) và [Knowledge pack](dist/knowledge-pack.json) |

## Mục tiêu và nguyên tắc

Chuẩn hóa thực hành kỹ thuật, nâng cao chất lượng, độ tin cậy, bảo mật và khả năng bảo trì. Markdown là nguồn chính thức; JSON được sinh để phân phối. Chỉ nạp context cần thiết theo role, project và task. Không phân phối dữ liệu mật.

## Cấu trúc

- `handbook/`: tài liệu dành cho con người, không nằm trong manifest hoặc dist.
- `knowledge/`: Engineering DNA, roles, standards, guides, profiles, references, skills và lessons.
- `research/`: nguồn, phương pháp và quyết định kỹ thuật.
- `scripts/`: validation và export.
- `dist/`: knowledge pack được sinh tự động.

## Sử dụng và đóng góp

Đọc [quy trình tích hợp](handbook/workflows/README.vi.md). Bootstrap chỉ chứa knowledge thiết yếu, tối đa 24 KB nội dung mỗi role; các tài liệu khác được đọc theo nhu cầu. Khi thêm knowledge, khai báo metadata và manifest theo [README tiếng Anh](README.md), chạy exporter và tests. Không chỉnh tay generated artifacts. Owner phê duyệt trước khi promote hoặc release. Không đưa dữ liệu mật vào repository.

```sh
python3 scripts/export.py
python3 scripts/export.py --check
python3 -m unittest discover -s scripts -p 'test_*.py'
```

Bản tiếng Anh là nguồn chính thức cho chi tiết schema, metadata, validation, architecture selection và contribution. Bản tiếng Việt này là hướng dẫn bắt đầu; xem [README đầy đủ](README.md) để biết hợp đồng kỹ thuật.
