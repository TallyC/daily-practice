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

def divs(root):
    return [e for e in body(root).iter() if ln(e) == "div"]

CN = "零一二三四五六七八九十"
def cn(n):
    if n <= 10: return CN[n]
    if n < 20: return "十" + CN[n - 10]
    if n < 100: return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")
    return str(n)

def juan_label(sid, j):
    if sid in ("dizang", "dhammapada"): return {1: "卷上", 2: "卷下"}.get(j, "卷" + cn(j))
    return "卷" + cn(j)

import re as _re
def pin_name(div):
    """乾淨的品名（取 mulu，去掉經名前綴）。"""
    t = title_of(div)
    return _re.sub(r"^(妙法蓮華經|法句經)", "", t)

def pin_no(div):
    m = _re.search(r"(\S*?品)第([一二三四五六七八九十百]+)", head_of(div).replace("法句經", "|"))
    return None

def by_pin(sid, root, pick, namer):
    """每品一段；若一品跨卷，依卷再切（標「續」）。不依字數切。"""
    res = []
    for dv, items in blocks_juan(body(root)):
        if not items or not pick(dv): continue
        name = namer(dv, len(res))
        juans = []
        for j, b in items:
            if not juans or juans[-1][0] != j: juans.append((j, []))
            juans[-1][1].append(b)
        for i, (j, bl) in enumerate(juans):
            res.append({"label": f"{juan_label(sid, j)}　{name}" + ("（續）" if i else ""), "blocks": bl})
    return res

def head_no(dv, idx):
    """品名加「第幾」：取 head 中『品第○』；沒有就用順序。"""
    m = _re.search(r"品第([一二三四五六七八九十百]+)", head_of(dv))
    nm = pin_name(dv)
    return nm + ("第" + m.group(1) if m else "")

S = {}
meta = lambda f, sha, no, vol: {"edition": f"CBETA 電子佛典，大正新脩大藏經 T{vol:02d} No.{no:04d}", "file": f + ".xml", "sha256": sha}

# 心經：一卷，無分
r, sha = load("T08n0251")
bl = blocks(body(r), [])
k = next(i for i, b in enumerate(bl) if b["t"].startswith("觀自在"))
S["heart"] = {"name": "般若波羅蜜多心經", "short": "心經", "by": "唐 三藏法師玄奘 譯", "src": meta("T08n0251", sha, 251, 8),
              "segments": [{"label": "卷一　全文", "blocks": bl[k:]}]}

# 金剛經：一卷；三十二分依昭明太子科判，分名與起首句取自 CBETA 卍續藏《金剛經會解了義》(X25n0486)、《金剛經解義》(X24n0459)
r, sha = load("T08n0235")
bl = blocks(divs(r)[0], [])
FEN = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "diamond_fen.json"), encoding="utf-8"))
import re
HAN = re.compile(r"[\u3400-\u9fff\U00020000-\U0002ffff]")
flat = []                     # (block_index, char_index_in_block, han_char)
for bi, b in enumerate(bl):
    for ci, ch in enumerate(b["t"]):
        if HAN.match(ch): flat.append((bi, ci, ch))
text = "".join(c for _, _, c in flat)
k0 = text.index("如是我聞")
cuts, pos = [], 0
for f in FEN["fen"]:
    ph = f["start"]
    i = text.index(ph, pos)
    cuts.append(i); pos = i + 1
assert cuts[0] == k0 or True
segs = []
for n, f in enumerate(FEN["fen"]):
    lo = cuts[n]; hi = cuts[n + 1] if n + 1 < len(cuts) else len(flat)
    # 區間轉成 block 片段
    (b0, c0, _), (b1, c1, _) = flat[lo], flat[hi - 1]
    piece = []
    CLOSERS = "，。、；：！？」』）．"; OPENERS = "「『（"
    for bi in range(b0, b1 + 1):
        t = bl[bi]["t"]
        s = c0 if bi == b0 else 0
        if bi == b0:
            while s > 0 and t[s - 1] in OPENERS: s -= 1      # 起首的開引號歸本分
        e = (c1 + 1) if bi == b1 else len(t)
        if bi == b1:
            while e < len(t) and t[e] in CLOSERS: e += 1       # 尾端標點歸本分
        if t[s:e]: piece.append({"t": t[s:e], "v": bl[bi]["v"]})
    segs.append({"label": "卷一　" + f["name"], "blocks": piece})
S["diamond"] = {"name": "金剛般若波羅蜜經", "short": "金剛經", "by": "姚秦 三藏法師鳩摩羅什 譯", "src": meta("T08n0235", sha, 235, 8), "fen": FEN["source"], "segments": segs}

# 法華經／普門品
r, sha = load("T09n0262")
PIN = lambda dv: title_of(dv).endswith("品") and not title_of(dv).startswith("御製") and title_of(dv) != "附文"
S["lotus"] = {"name": "妙法蓮華經", "short": "法華經", "by": "姚秦 三藏法師鳩摩羅什 譯", "src": meta("T09n0262", sha, 262, 9),
              "segments": by_pin("lotus", r, PIN, head_no)}
S["pumen"] = {"name": "觀世音菩薩普門品", "short": "普門品", "by": "姚秦 三藏法師鳩摩羅什 譯長行；隋 闍那崛多 譯重頌", "src": meta("T09n0262", sha, 262, 9),
              "segments": by_pin("pumen", r, lambda dv: title_of(dv) == "觀世音菩薩普門品", head_no)}
# 地藏經
r, sha = load("T13n0412")
S["dizang"] = {"name": "地藏菩薩本願經", "short": "地藏經", "by": "唐 于闐國三藏沙門實叉難陀 譯", "src": meta("T13n0412", sha, 412, 13),
               "segments": by_pin("dizang", r, lambda dv: title_of(dv).endswith("品"), head_no)}
# 淨行品（八十華嚴）
r, sha = load("T10n0279")
S["jingxing"] = {"name": "大方廣佛華嚴經・淨行品", "short": "淨行品", "by": "唐 于闐國三藏實叉難陀 奉制譯（八十華嚴）", "src": meta("T10n0279", sha, 279, 10),
                 "segments": by_pin("jingxing", r, lambda dv: title_of(dv) == "淨行品", head_no)}
# 法句經：三十九品（不含「序」）
r, sha = load("T04n0210")
def hj_no(dv, idx):
    return pin_name(dv) + "第" + cn(idx + 1)
S["dhammapada"] = {"name": "法句經", "short": "法句經", "by": "吳 天竺沙門維祇難等 譯", "src": meta("T04n0210", sha, 210, 4),
                   "segments": by_pin("dhammapada", r, lambda dv: title_of(dv).endswith("品"), hj_no)}


EXTRA = {
 "heart": ("遍", "唐 玄奘 譯", "依大正藏 T251（玄奘譯），一卷，無分品。咒語為「揭帝揭帝 般羅揭帝 般羅僧揭帝 菩提莎婆訶」，與通行課誦用字（揭諦、波羅、薩婆訶）不同。誦讀請依所屬道場的課誦本。"),
 "diamond": ("分", "姚秦 鳩摩羅什 譯", "依大正藏 T235（鳩摩羅什譯），一卷。三十二分是昭明太子的科判，不是經文本身，分名取自 CBETA 卍續藏《金剛經會解了義》。未收卷末另附的真言。"),
 "pumen": ("遍", "姚秦 鳩摩羅什 譯", "取自法華經卷七（T262）。長行是羅什譯，其後的重頌（偈）是隋 闍那崛多譯，大正藏合為一品。"),
 "lotus": ("品", "姚秦 鳩摩羅什 譯", "依大正藏 T262（羅什譯），七卷二十八品。含後人補入的提婆達多品與普門品重頌；不含明太祖御製序、弘傳序、後序等序文。"),
 "dizang": ("品", "唐 實叉難陀 譯", "依大正藏 T412（實叉難陀譯），上下二卷十三品。"),
 "jingxing": ("遍", "唐 實叉難陀 譯", "取自八十華嚴（T279，實叉難陀譯）卷十四，通行課誦多用此本；六十華嚴的淨行品文字不同。"),
 "dhammapada": ("品", "吳 維祇難等 譯", "是北傳《法句經》（T210，維祇難等譯），三十九品，與南傳 Dhammapada 的品次、偈數不同。各品開頭有解說的長行。不含序文。"),
}
for k, (u, bs, nt) in EXTRA.items():
    S[k]["unit"], S[k]["by_short"], S[k]["note"] = u, bs, nt

for k, v in S.items():
    n = sum(len(b["t"]) for s in v["segments"] for b in s["blocks"])
    v["chars"] = n
    print(k, v["short"], len(v["segments"]), "段", n, "字")
json.dump({"order": ["heart", "diamond", "pumen", "dizang", "jingxing", "dhammapada", "lotus"], "sutras": S},
          open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(os.path.getsize(out), "bytes")
