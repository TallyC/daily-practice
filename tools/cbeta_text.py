"""CBETA TEI XML 取經文用的共用函式。不改字、不增刪；只去掉校勘註、頁行標記、標題。"""
import re
from lxml import etree

def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else ""

CHANGES = []   # CBETA 改字（lem 屬 wit.cbeta）：[{cbeta, taisho}]
SKIP = {"note", "rdg", "anchor", "lb", "pb", "mulu", "head", "byline", "title", "juan", "jhead",
        "trailer", "docNumber", "milestone", "caesura", "app_skip"}

def inline(el, buf):
    """取一個元素內的文字（略過註、標題）。"""
    for c in el:
        n = ln(c)
        if n == "g":
            buf.append("".join(c.itertext()))
        elif n == "space":
            buf.append("　")
        elif n in SKIP or n == "":
            pass
        elif n == "fan":                     # 反切：zi 是正文字，yin 是音注
            for z in c:
                if ln(z) == "zi": buf.append("".join(z.itertext()))
        elif n == "app":
            lem = [x for x in c if ln(x) == "lem"]
            if lem:
                b0 = len(buf)
                buf.append(lem[0].text or "")
                inline(lem[0], buf)
                if "wit.cbeta" in (lem[0].get("wit") or ""):
                    orig = [x for x in c if ln(x) == "rdg" and "wit.orig" in (x.get("wit") or "")]
                    CHANGES.append({"cbeta": clean("".join(buf[b0:])), "taisho": clean("".join(orig[0].itertext())) if orig else ""})
        else:
            if c.text: buf.append(c.text)
            inline(c, buf)
        if c.tail:
            buf.append(c.tail)

def clean(s):
    s = re.sub(r"[\s]+", "", s.replace("　", "")).replace("", "　")
    return s

def text_of(el):
    buf = [el.text or ""]
    inline(el, buf)
    return clean("".join(buf))

def blocks(el, out):
    """依文件順序取段落：p 為散文，lg 為偈頌（每行一列）。"""
    for c in el:
        n = ln(c)
        if n == "p":
            kids = [x for x in c if ln(x) == "lg"]
            if not kids:
                t = text_of(c)
                if t: out.append({"t": t, "v": False})
            else:
                buf = [c.text or ""]
                for x in c:
                    if ln(x) == "lg":
                        t = clean("".join(buf))
                        if t: out.append({"t": t, "v": False})
                        buf = []
                        out.append(lg(x))
                    else:
                        tmpw = etree.Element("w"); tmpw.append(etree.fromstring(etree.tostring(x, with_tail=False)))
                        inline(tmpw, buf)
                        continue_tail = True
                    buf.append(x.tail or "")
                t = clean("".join(buf))
                if t: out.append({"t": t, "v": False})
        elif n == "lg":
            out.append(lg(c))
        elif n in ("div", "body", "back", "cb:div"):
            blocks(c, out)
    return out

def lg(el):
    lines = []
    for l in el:
        if ln(l) == "l":
            t = text_of(l)
            if t: lines.append(t)
    return {"t": "\n".join(lines), "v": True}

def body(root):
    return [e for e in root.iter() if ln(e) == "body"][0]

def title_of(div):
    for c in div:
        if ln(c) == "mulu":
            return re.sub(r"^\d+\s*", "", "".join(c.itertext()).strip())
    for c in div:
        if ln(c) == "head":
            return "".join(c.itertext()).strip()
    return ""


def head_of(div):
    """品名：優先取 head（含「第幾」），沒有再取 mulu。"""
    for e in div.iter():
        if ln(e) == "head":
            s = re.sub(r"\s+", "", "".join(e.itertext()))
            if s: return s
    return title_of(div)

def blocks_juan(root_body):
    """依文件順序走一遍，回傳 [(div, [(juan, block), ...]), ...]。juan 取自 milestone unit=juan。"""
    cur = [0]; res = []
    def walk(el, sink):
        for c in el:
            n = ln(c)
            if n == "milestone" and c.get("unit") == "juan":
                cur[0] = int(c.get("n"))
            elif n in ("p", "lg"):
                tmp = []; blocks(_Wrap(c), tmp)
                for b in tmp: sink.append((cur[0], b))
            elif n == "div":
                s2 = []; res.append((c, s2)); walk(c, s2)
            elif n in ("body", "back"):
                walk(c, sink)
    walk(root_body, [])
    return res

class _Wrap(list):
    """讓 blocks() 能處理單一 p / lg 元素。"""
    def __init__(self, e): super().__init__([e])
