#!/usr/bin/env python3
"""把 data/lengyan.json 與 data/zhuyin.json 嵌入 tools/template.html，輸出 index.html（或指定路徑）。"""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(root / "data" / "lengyan.json", encoding="utf-8"))
z = json.load(open(root / "data" / "zhuyin.json", encoding="utf-8"))
x = json.load(open(root / "data" / "xuanhua.json", encoding="utf-8"))
d["zy"], d["zyo"], d["source"]["zhuyin"] = z["zy"], z["zyo"], z["source"]
pre = json.load(open(root / "data" / "pre.json", encoding="utf-8"))
d["zx"], d["source"]["xuanhua"] = {**x["zx"], **pre["zx"]}, x["source"]
d["pre"], d["source"]["pre"] = pre["lines"], pre["source"]
cb = json.load(open(root / "data" / "cibei.json", encoding="utf-8"))
d["zc"], d["source"]["cibei"] = cb["zc"], cb["source"]
data = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
assert "</script" not in data
html = (root / "tools" / "template.html").read_text(encoding="utf-8").replace("__DATA__", data)
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "index.html"
out.write_text(html, encoding="utf-8")
print("built", out, len(html), "bytes")
