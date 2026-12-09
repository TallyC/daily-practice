#!/usr/bin/env python3
"""從 CBETA XML 取出各部經文，輸出 data/sutras.json。
用法：python3 tools/make_sutras.py <含各 XML 的資料夾> data/sutras.json
來源：https://raw.githubusercontent.com/cbeta-org/xml-p5/master/T/ （CC BY-NC-SA 4.0，限非營利用途）
不改字、不增刪；只去掉校勘註、頁行標記、標題。"""
import hashlib, json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from cbeta_text import *

d, out = sys.argv[1], sys.argv[2]

def load(f):
    p = os.path.join(d, f + ".xml")
    return etree.parse(p).getroot(), hashlib.sha256(open(p, "rb").read()).hexdigest()

def chunk(bl, limit):
    segs, cur, n = [], [], 0
    for b in bl:
        if cur and n + len(b["t"]) > limit:
            segs.append(cur); cur, n = [], 0
        cur.append(b); n += len(b["t"])
    if cur: segs.append(cur)
    return segs

def label(name, i, n):
    return name if n == 1 else f"{name}（{i + 1}／{n}）"

def divs(root):
    return [e for e in body(root).iter() if ln(e) == "div"]

def by_pin(root, pick, limit, rename=None):
    res = []
    for dv in divs(root):
        t = title_of(dv)
        if not pick(t): continue
        bl = blocks(dv, [])
        parts = chunk(bl, limit)
        for i, p in enumerate(parts):
            res.append({"label": label(rename or t, i, len(parts)), "blocks": p})
    return res

S = {}
meta = lambda f, sha, no, vol: {"edition": f"CBETA 電子佛典，大正新脩大藏經 T{vol:02d} No.{no:04d}", "file": f + ".xml", "sha256": sha}

# 心經
r, sha = load("T08n0251")
bl = blocks(body(r), [])
k = next(i for i, b in enumerate(bl) if b["t"].startswith("觀自在"))
S["heart"] = {"name": "般若波羅蜜多心經", "short": "心經", "by": "唐 三藏法師玄奘 譯", "src": meta("T08n0251", sha, 251, 8),
              "segments": [{"label": "全文", "blocks": bl[k:]}]}
# 金剛經
r, sha = load("T08n0235")
dv = divs(r)[0]
bl = blocks(dv, [])
k = next(i for i, b in enumerate(bl) if b["t"].startswith("如是我聞"))
S["diamond"] = {"name": "金剛般若波羅蜜經", "short": "金剛經", "by": "姚秦 三藏法師鳩摩羅什 譯", "src": meta("T08n0235", sha, 235, 8),
                "segments": [{"label": label("第%d段" % (i + 1), 0, 1), "blocks": p} for i, p in enumerate(chunk(bl[k:], 650))]}
# 法華經／普門品
r, sha = load("T09n0262")
PIN = lambda t: t.endswith("品") and not t.startswith("御製")
S["lotus"] = {"name": "妙法蓮華經", "short": "法華經", "by": "姚秦 三藏法師鳩摩羅什 譯", "src": meta("T09n0262", sha, 262, 9),
              "segments": by_pin(r, lambda t: PIN(t) and t != "附文", 1100)}
S["pumen"] = {"name": "觀世音菩薩普門品", "short": "普門品", "by": "姚秦 三藏法師鳩摩羅什 譯長行；隋 闍那崛多 譯重頌", "src": meta("T09n0262", sha, 262, 9),
              "segments": by_pin(r, lambda t: t == "觀世音菩薩普門品", 700, "普門品")}
# 地藏經
r, sha = load("T13n0412")
S["dizang"] = {"name": "地藏菩薩本願經", "short": "地藏經", "by": "唐 于闐國三藏沙門實叉難陀 譯", "src": meta("T13n0412", sha, 412, 13),
               "segments": by_pin(r, lambda t: t.endswith("品"), 900)}
# 淨行品（八十華嚴）
r, sha = load("T10n0279")
S["jingxing"] = {"name": "大方廣佛華嚴經・淨行品", "short": "淨行品", "by": "唐 于闐國三藏實叉難陀 奉制譯（八十華嚴）", "src": meta("T10n0279", sha, 279, 10),
                 "segments": by_pin(r, lambda t: t == "淨行品", 700, "淨行品")}
# 法句經
r, sha = load("T04n0210")
S["dhammapada"] = {"name": "法句經", "short": "法句經", "by": "吳 天竺沙門維祇難等 譯", "src": meta("T04n0210", sha, 210, 4),
                   "segments": by_pin(r, lambda t: t.endswith("品"), 900)}

for k, v in S.items():
    n = sum(len(b["t"]) for s in v["segments"] for b in s["blocks"])
    v["chars"] = n
    print(k, v["short"], len(v["segments"]), "段", n, "字")
json.dump({"order": ["heart", "diamond", "pumen", "dizang", "jingxing", "dhammapada", "lotus"], "sutras": S},
          open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(os.path.getsize(out), "bytes")
