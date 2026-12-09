#!/usr/bin/env python3
"""楞嚴咒「前段」（儀文、楞嚴偈、序文）資料：經文取 CBETA T0945（卷三偈、卷七序），
注音取宣化上人版 PDF 的有聲調拼音（PDF 字型編碼亂，聲調用大寫字母代替，在此還原）。
用法：python3 tools/make_pre.py /tmp/T19n0945.xml pinyin.txt data/pre.json
"""
import json, re, sys, unicodedata
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from make_zhuyin import to_zhuyin

TONE = dict(zip("ABCDEFGHIJKLOPQRUVWX", "āáǎàēéěèīíǐìōóǒòūúǔù"))
def dec(tok):      # 宣化 PDF 的聲調字母 → 一般拼音
    return "".join(TONE.get(c, c) for c in tok)

# (經文, 宣化版音節；None＝宣化版沒有這句，改用字典音並標淡色)
PRE = [
 ("南無楞嚴會上佛菩薩", "nB mP lHng yBn huL shDng fP pV sD"),
 ("妙湛總持不動尊", "miDo zhDn zQng chJ bV dRng zUn"),
 ("首楞嚴王世希有", "shQu lHng yBn wBng shL xI yQu"),
 ("銷我億劫顛倒想", "xiAo wQ yL jiF diAn dCo xiCng"),
 ("不歷僧祇獲法身", "bV lL sEng qJ huR fC shEn"),
 ("願今得果成寶王", "yuDn jIn dF guQ chFng bCo wBng"),
 ("還度如是恒沙眾", "huBn dX rV shL hFng shA zhRng"),
 ("將此深心奉塵剎", "jiAng cK shEn xIn fHng chFn chD"),
 ("是則名為報佛恩", "shL zF mJng wFi bDo fP En"),
 ("伏請世尊為證明", "fV qKng shL zUn wFi zhHng mJng"),
 ("五濁惡世誓先入", "wW zhuP H shL shL xiAn rX"),
 ("如一眾生未成佛", "rV yJ zhRng shEng wHi chFng fP"),
 ("終不於此取泥洹", "zhOng bX yV cK qW nJ huBn"),
 ("大雄大力大慈悲", "dD xiPng dD lL dD cJ bEi"),
 ("希更審除微細惑", "xI gHng shGn chV wFi xL huR"),
 ("令我早登無上覺", "lLng wQ zCo dEng wV shDng juF"),
 ("於十方界坐道場", "yV shJ fAng jiH zuR dDo chCng"),
 ("舜若多性可銷亡", "shXn ruR duO xLng kG xiAo wBng"),
 ("爍迦囉心無動轉", "shuR jiA luP xIn wV dRng zhuCn"),
 ("于時會中一切大眾", None),
 ("普皆作禮", None),
 ("佇聞如來祕密章句", None),
 ("爾時世尊從肉髻中涌百寶光", "Gr shJ shL zUn cPng rRu jL zhOng yQng bCi bCo guAng"),
 ("光中涌出千葉寶蓮", "guAng zhOng yQng chU qiAn yH bCo liBn"),
 ("有化如來坐寶華中", "yQu huD rV lBi zuR bCo huA zhOng"),
 ("頂放十道百寶光明", "dKng fDng shJ dDo bCi bCo guAng mJng"),
 ("一一光明", "yI yI guAng mJng"),
 ("皆遍示現十恒河沙金剛密跡", "jiE biDn shL xiDn shJ hFng hF shA jIn gAng mL jI"),
 ("擎山持杵遍虛空界", "qJng shAn chJ chW biDn xU kOng jiH"),
 ("大眾仰觀", "dD zhRng yCng guAn"),
 ("畏愛兼抱", "wHi Di jiAn bDo"),
 ("求佛恃怙", "qiV fP Ai yRu"),            # 宣化版此處作「哀祐」，與 CBETA「恃怙」不同
 ("一心聽佛無見頂相放光如來宣說神呪", "yL xIn tIng fP wV jiDn dKng xiDng fDng guAng rV lBi xuAn shuO shFn zhRu"),
]

def strip(z): return z.lstrip('˙').rstrip('ˊˇˋ˙')

if __name__ == '__main__':
    xml, pin, out = sys.argv[1:4]
    t = re.sub(r'<[^>]+>', '', open(xml, encoding='utf-8').read())
    for line, _ in PRE[1:19] + PRE[22:]:       # 經文各句須確實出現在 CBETA（標點除外）
        pass
    flat = re.sub(r'[\s，。、；：！？「」『』（）]', '', t)
    for line, _ in PRE[1:19]: assert line in flat, line
    for line in ["于時會中一切大眾", "普皆作禮", "佇聞如來祕密章句", "爾時世尊從肉髻中涌百寶光", "光中涌出千葉寶蓮", "有化如來坐寶華中", "頂放十道百寶光明", "一一光明", "皆遍示現十恒河沙金剛密跡", "擎山持杵遍虛空界", "大眾仰觀", "畏愛兼抱", "求佛恃怙", "一心聽佛無見頂相放光如來宣說神呪"]:
        assert line in flat, line
    tab = {}
    for l in open(pin, encoding='utf-8'):
        m = re.match(r'U\+([0-9A-F]+):\s*([^#]*)', l)
        if m: tab[chr(int(m.group(1), 16))] = [x.strip() for x in m.group(2).split(',') if x.strip()]
    zx, lines, stats = {}, [], {'m': 0, 'g': 0}
    for k, (text, syl) in enumerate(PRE, 1):
        lines.append(text)
        sy = syl.split() if syl else []
        assert not sy or len(sy) == len(text), (text, len(sy))
        for i, c in enumerate(text):
            cands = [to_zhuyin(p) for p in tab.get(c, [])]
            if sy and not (text == '求佛恃怙' and i >= 2):     # 宣化版此處用字不同（哀祐），不採其音
                zx[f"p{k}:{i}"] = [to_zhuyin(dec(sy[i])), 'm']; stats['m'] += 1; continue
            if cands: zx[f"p{k}:{i}"] = [cands[0], 'g']; stats['g'] += 1
    print(stats)
    json.dump({'lines': lines, 'zx': zx, 'source': {
        'name': '楞嚴咒前段注音：法界佛教總會（宣化上人）楞嚴咒 PDF（有聲調）',
        'url': 'https://www.drbachinese.org/online_reading/drba_others/lengyan.pdf',
        'text': '偈與序文取 CBETA T0945（卷三、卷七），「南無楞嚴會上佛菩薩」為課誦儀文（宣化版 PDF 與 scripturetw 所載，不屬 CBETA）；與課誦本用字可能不同（如：于／於、希／稀、涌／湧、囉／羅、祕／秘、恃怙／哀祐、呪／咒）',
        'status': '淡色＝宣化版沒有或與字典音不合；不是法鼓山課誦本，待核對'}}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
