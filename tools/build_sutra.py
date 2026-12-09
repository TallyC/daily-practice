#!/usr/bin/env python3
"""把 data/sutras.json 嵌入 tools/sutra_template.html，輸出 sutra/index.html。"""
import base64, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
data = (root / "data" / "sutras.json").read_text(encoding="utf-8").replace("</", "<\\/")
html = (root / "tools" / "sutra_template.html").read_text(encoding="utf-8").replace("__DATA__", data)
icon = "data:image/png;base64," + base64.b64encode((root / "tools" / "sutra-icon-180.png").read_bytes()).decode()
html = html.replace("__ICON180__", icon)
(root / "sutra" / "index.html").write_text(html, encoding="utf-8")
print("built", len(html), "bytes")
