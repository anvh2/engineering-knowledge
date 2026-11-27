from pathlib import Path
import json, hashlib
root = Path(__file__).resolve().parents[1]
pack = json.loads((root / "manifest.json").read_text())
seen = set()
for entry in pack["entries"]:
    path = (root / entry["path"]).resolve()
    if not path.is_relative_to(root / "knowledge") or path.suffix != ".md" or entry["id"] in seen:
        raise ValueError("Invalid or duplicate entry")
    seen.add(entry["id"])
    entry["content"] = path.read_text(encoding="utf-8")
    entry["sha256"] = hashlib.sha256(entry["content"].encode()).hexdigest()
(root / "dist").mkdir(exist_ok=True)
(root / "dist/knowledge-pack.json").write_text(json.dumps(pack, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
