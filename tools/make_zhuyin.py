#!/usr/bin/env python3
"""由 pinyin-data（Unicode Unihan 字典音）產生楞嚴咒用字的「暫用注音」，輸出 data/zhuyin.json。

用法：python3 tools/make_zhuyin.py pinyin.txt data/lengyan.json data/zhuyin.json
來源：https://github.com/mozillazg/pinyin-data （pinyin.txt，v0.16.1）
注意：這是字典讀音，不是法鼓山課誦本的注音。多音字取字典第一音，咒語特殊讀法可能不同，必須人工核對。
"""
import json, re, sys, unicodedata

INIT = {'zh':'ㄓ','ch':'ㄔ','sh':'ㄕ','b':'ㄅ','p':'ㄆ','m':'ㄇ','f':'ㄈ','d':'ㄉ','t':'ㄊ','n':'ㄋ','l':'ㄌ',
        'g':'ㄍ','k':'ㄎ','h':'ㄏ','j':'ㄐ','q':'ㄑ','x':'ㄒ','r':'ㄖ','z':'ㄗ','c':'ㄘ','s':'ㄙ'}
FIN = {'a':'ㄚ','o':'ㄛ','e':'ㄜ','ê':'ㄝ','ai':'ㄞ','ei':'ㄟ','ao':'ㄠ','ou':'ㄡ','an':'ㄢ','en':'ㄣ','ang':'ㄤ',
       'eng':'ㄥ','er':'ㄦ','i':'ㄧ','ia':'ㄧㄚ','io':'ㄧㄛ','ie':'ㄧㄝ','iao':'ㄧㄠ','iu':'ㄧㄡ','ian':'ㄧㄢ',
       'in':'ㄧㄣ','iang':'ㄧㄤ','ing':'ㄧㄥ','iong':'ㄩㄥ','u':'ㄨ','ua':'ㄨㄚ','uo':'ㄨㄛ','uai':'ㄨㄞ','ui':'ㄨㄟ',
       'uan':'ㄨㄢ','un':'ㄨㄣ','uang':'ㄨㄤ','ong':'ㄨㄥ','ü':'ㄩ','üe':'ㄩㄝ','üan':'ㄩㄢ','ün':'ㄩㄣ','ueng':'ㄨㄥ','iou':'ㄧㄡ','uei':'ㄨㄟ','uen':'ㄨㄣ'}
TONE = {0x304: '', 0x301: 'ˊ', 0x30C: 'ˇ', 0x300: 'ˋ'}
SPECIAL = {'zhi':'ㄓ','chi':'ㄔ','shi':'ㄕ','ri':'ㄖ','zi':'ㄗ','ci':'ㄘ','si':'ㄙ'}

def to_zhuyin(py):
    base, tone, has_tone = '', '', False
    for ch in unicodedata.normalize('NFD', py):
        cp = ord(ch)
        if cp in TONE: tone, has_tone = TONE[cp], True
        elif cp == 0x308: base = base[:-1] + 'ü'   # u + 分音符 → ü
        elif cp == 0x302: base = base[:-1] + 'ê'   # e + 抑揚符 → ê
        else: base += ch
    if base in SPECIAL: z = SPECIAL[base]
    else:
        ini = ''
        for k in ('zh', 'ch', 'sh'):
            if base.startswith(k): ini, rest = k, base[2:]; break
        else:
            if base[0] in INIT and base[0] not in 'yw': ini, rest = base[0], base[1:]
            else: rest = base
        if not ini:
            if rest.startswith('y'):
                r = rest[1:]
                rest = ('ü' + r[1:]) if r.startswith('u') else (r if r.startswith('i') else 'i' + r)
            elif rest.startswith('w'):
                r = rest[1:]
                rest = r if r == 'u' else 'u' + r
        if ini in ('j', 'q', 'x') and rest.startswith('u'): rest = 'ü' + rest[1:]
        if rest == 'ng' or rest not in FIN: raise ValueError(py)
        z = INIT.get(ini, '') + FIN[rest]
    if not has_tone: return '˙' + z            # 輕聲
    return z + tone

if __name__ == '__main__':
    pin, src, out = sys.argv[1:4]
    # 自我檢查：已知詞例
    for py, want in [('zhōng','ㄓㄨㄥ'),('nán','ㄋㄢˊ'),('wú','ㄨˊ'),('mó','ㄇㄛˊ'),('luó','ㄌㄨㄛˊ'),('yé','ㄧㄝˊ'),
                     ('jiā','ㄐㄧㄚ'),('qié','ㄑㄧㄝˊ'),('xué','ㄒㄩㄝˊ'),('yuān','ㄩㄢ'),('nǚ','ㄋㄩˇ'),('yuè','ㄩㄝˋ'),
                     ('jūn','ㄐㄩㄣ'),('xiōng','ㄒㄩㄥ'),('yōng','ㄩㄥ'),('shì','ㄕˋ'),('zī','ㄗ'),('diū','ㄉㄧㄡ'),
                     ('huī','ㄏㄨㄟ'),('yīn','ㄧㄣ'),('yǒu','ㄧㄡˇ'),('wèn','ㄨㄣˋ'),('luo','˙ㄌㄨㄛ'),('lǜ','ㄌㄩˋ'),('qiū','ㄑㄧㄡ'),
                     ('yī','ㄧ'),('wǔ','ㄨˇ'),('ér','ㄦˊ'),('bēi','ㄅㄟ'),('xiāng','ㄒㄧㄤ')]:
        assert to_zhuyin(py) == want, (py, to_zhuyin(py), want)
    tab = {}
    for line in open(pin, encoding='utf-8'):
        m = re.match(r'U\+([0-9A-F]+):\s*([^#]*)', line)
        if m: tab[chr(int(m.group(1), 16))] = [x.strip() for x in m.group(2).split(',') if x.strip()]
    ju = json.load(open(src, encoding='utf-8'))['ju']
    zy, missing = {}, []
    for c in sorted(set(''.join(ju))):
        if c not in tab: missing.append(c); continue
        cands = []
        for py in tab[c]:
            z = to_zhuyin(py)
            if z not in cands: cands.append(z)
        zy[c] = cands
    data = {
        "zy": zy,
        "zyo": [{"p": "南無", "r": ["ㄋㄚˊ", "ㄇㄛˊ"], "note": "佛教念誦常見讀法，待核對"},
                {"p": "𤙖", "r": ["ㄏㄨㄥ"], "note": "咒語『虎𤙖』常見讀法，待核對"}],
        "missing": missing,
        "source": {"name": "pinyin-data（Unicode Unihan 字典音，轉為注音）", "version": "0.16.1",
                   "url": "https://github.com/mozillazg/pinyin-data", "retrieved": "2026-12-07",
                   "status": "暫用，未與法鼓山課誦本核對"},
    }
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("ok", len(zy), "字有注音；查不到：", missing, "；多音字", sum(1 for v in zy.values() if len(v) > 1))
