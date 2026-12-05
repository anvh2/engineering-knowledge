[EN](README.md) | **VI**

# Quy trình kỹ thuật

## Hợp đồng task

Nêu mục tiêu, repository và revision, phạm vi cho phép, ràng buộc, tiêu chí nghiệm thu và bằng chứng cần có. Yêu cầu agent kiểm tra implementation hiện tại trước khi sửa.

## Implement và review

1. Kiểm tra standards áp dụng và code hiện tại.
2. Lập kế hoạch có phạm vi rõ; xin phê duyệt khi phạm vi hoặc rủi ro thay đổi.
3. Implement và chạy kiểm tra deterministic có mục tiêu.
4. Review diff độc lập theo tiêu chí nghiệm thu.
5. Chỉ sửa findings đã xác nhận; phân biệt kiểm tra bị chặn với thất bại.
6. Có nghiệm thu của con người trước khi merge hoặc release.

## Prompt mẫu

```text
Implement the requested change in the assigned repository.
Follow applicable approved engineering standards.
Keep unrelated files unchanged.
Run targeted tests and report exact commands and results.
Report blockers and unverified criteria; do not claim success without evidence.
Do not merge or deploy without approval.
```

## Tích hợp

Khi dùng Claude Code hoặc Codex thủ công, tham chiếu các file phù hợp trong checkout Engineering Knowledge được ghim revision qua instructions native của project. Với Agentic Engineering, dùng knowledge source đã phê duyệt hoặc generated pack nếu phiên bản đã cài hỗ trợ. Chỉ gán roles và standards phù hợp. Xác minh context thực tế thay vì giả định import đồng nghĩa inject. Không tự động import handbook.
