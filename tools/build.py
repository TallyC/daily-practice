#!/usr/bin/env python3
"""把 data/lengyan.json 嵌入 tools/template.html，輸出 index.html。"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
data = json.dumps(json.load(open(root / "data" / "lengyan.json", encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
assert "</script" not in data
html = (root / "tools" / "template.html").read_text(encoding="utf-8").replace("__DATA__", data)
(root / "index.html").write_text(html, encoding="utf-8")
print("built index.html", len(html), "bytes")
