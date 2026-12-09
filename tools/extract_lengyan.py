#!/usr/bin/env python3
"""從 CBETA XML（T19n0945《楞嚴經》卷七）取出楞嚴咒，輸出 data/lengyan.json。

用法：python3 tools/extract_lengyan.py T19n0945.xml data/lengyan.json
來源：https://raw.githubusercontent.com/cbeta-org/xml-p5/master/T/T19/T19n0945.xml
經文依 CBETA 電子佛典（CC BY-NC-SA 4.0）。不改字、不增刪；只依 CBETA 標示的句號分句。
"""
import hashlib, json, re, sys
from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"
src, out = sys.argv[1], sys.argv[2]
root = etree.parse(src).getroot()
p = root.xpath('//tei:p[@xml:id="pT19p0139a1401"]', namespaces={"tei": TEI})[0]

NUM = re.compile(r"^[一二三四五六七八九十百]+$")
ju, notes, buf = [], [], []

def walk(el):
    if el.text and etree.QName(el).localname != "note":
        buf.append(el.text)
    for c in el:
        tag = etree.QName(c).localname
        if tag == "note":
            t = re.sub(r"\s+", "", "".join(c.itertext()))
            if NUM.match(t):                       # 句號：一句結束
                ju.append(re.sub(r"[\s　]", "", "".join(buf))); buf.clear()
            else:                                   # 原注或音注：掛在前一句
                notes.append({"after": len(ju), "text": t})
        elif tag == "g":                            # 缺字：取其對應 Unicode 字
            buf.append("".join(c.itertext()))
        elif tag == "lb":
            pass
        else:
            walk(c)
        if c.tail:
            buf.append(c.tail)

walk(p)
assert not "".join(buf).strip(), "句號後仍有殘餘文字"
chars = sum(len(s) for s in ju)
assert len(ju) == 427 and chars == 2620, (len(ju), chars)   # 與通行說法（427 句、2620 字）相符

data = {
    "source": {
        "title": "大佛頂如來密因修證了義諸菩薩萬行首楞嚴經 卷七（楞嚴咒）",
        "edition": "CBETA 電子佛典，大正新脩大藏經 T19 No.945，p.139a14 起",
        "file": "T19n0945.xml",
        "sha256": hashlib.sha256(open(src, "rb").read()).hexdigest(),
        "retrieved": "2026-12-07",
        "url": "https://raw.githubusercontent.com/cbeta-org/xml-p5/master/T/T19/T19n0945.xml",
        "license": "CC BY-NC-SA 4.0（限非營利用途）",
    },
    "counts": {"ju": len(ju), "chars": chars},
    "ju": ju,
    "notes": notes,
}
json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("ok", len(ju), "句", chars, "字", len(notes), "則原注")
