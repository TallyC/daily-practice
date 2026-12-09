"""CBETA TEI XML 取經文用的共用函式。不改字、不增刪；只去掉校勘註、頁行標記、標題。"""
import re
from lxml import etree

def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else ""

SKIP = {"note", "rdg", "anchor", "lb", "pb", "mulu", "head", "byline", "title", "juan", "jhead",
        "trailer", "docNumber", "milestone", "caesura", "fan", "zi", "yin", "app_skip"}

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
        elif n == "app":
            lem = [x for x in c if ln(x) == "lem"]
            if lem:
                inline(lem[0], buf)
                if lem[0].text: pass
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
                        if ln(x) == "g": buf.append("".join(x.itertext()))
                        elif ln(x) not in SKIP: buf.append(x.text or ""); inline(x, buf)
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
