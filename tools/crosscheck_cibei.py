#!/usr/bin/env python3
"""把慈悲寺（紐約龍佛寺）楞嚴咒有聲調拼音（data/src/cibei_pinyin.json）與宣化版音節對齊，
輸出 data/cibei.json：每個字 → [慈悲寺的注音, 與宣化版音節是否一致]。需先有 data/xuanhua.json 與 data/src/xuanhua_pinyin.json。"""
import json, sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from make_zhuyin import to_zhuyin
R = __file__.rsplit('/', 2)[0] + '/data/'
strip = lambda s: s.lstrip('˙').rstrip('ˊˇˋ˙')
d = json.load(open(R + 'lengyan.json')); z = json.load(open(R + 'zhuyin.json'))
xh = json.load(open(R + 'src/xuanhua_pinyin.json')); ci = json.load(open(R + 'src/cibei_pinyin.json'))
chars = [(n + 1, i, c) for n, t in enumerate(d['ju']) for i, c in enumerate(t)]
def conv(p):
    try: return to_zhuyin(p)
    except Exception: return None
X = [(int(n), s, strip(conv(s) or '?')) for n in sorted(xh, key=int) for s in xh[n]]
C = [(s, conv(s)) for s in ci if not s.startswith('?')]
C = [(s, zz) for s, zz in C if zz]
def dp_align(A, B, eq):
    N, M = len(A), len(B); dp = np.zeros((N + 1, M + 1), np.int32); bt = np.zeros((N + 1, M + 1), np.int8)
    for j in range(M + 1): dp[0, j] = -j; bt[0, j] = 2
    for i in range(N + 1): dp[i, 0] = -i; bt[i, 0] = 1
    for i in range(1, N + 1):
        for j in range(1, M + 1):
            best, b = dp[i-1, j-1] + (2 if eq(A[i-1], B[j-1]) else -1), 0
            if dp[i-1, j] - 1 > best: best, b = dp[i-1, j] - 1, 1
            if dp[i, j-1] - 1 > best: best, b = dp[i, j-1] - 1, 2
            dp[i, j], bt[i, j] = best, b
    i, j, m = N, M, {}
    while i > 0 or j > 0:
        b = bt[i, j]
        if i > 0 and j > 0 and b == 0: m[i-1] = j-1; i -= 1; j -= 1
        elif i > 0 and (b == 1 or j == 0): i -= 1
        else: j -= 1
    return m
# 字 ↔ 宣化音節
xa = json.load(open(R + 'xuanhua.json'))['zx']
cand = [set(strip(x) for x in z['zy'].get(c, [])) for _, _, c in chars]
mx = dp_align(chars, X, lambda ch, s: s[2] in cand[chars.index(ch)] if False else False) if False else None
# （用索引版本，避免 O(n) 查找）
idx = list(range(len(chars)))
mx = dp_align(idx, X, lambda i, s: s[2] in cand[i])
# 宣化音節 ↔ 慈悲寺音節（無調比較）
mc = dp_align(X, C, lambda s, c: s[2] == strip(c[1]))
out, same, diff = {}, 0, 0
for ci_, xj in mx.items():
    n, i, c = chars[ci_]
    k = mc.get(xj)
    if k is None: continue
    agree = X[xj][2] == strip(C[k][1])
    out[f"{n}:{i}"] = [C[k][1], 1 if agree else 0]
    same += agree; diff += (not agree)
print('字', len(chars), '有慈悲寺對應', len(out), '音節一致', same, '不一致', diff)
json.dump({'source': {'name': '楞嚴咒全文注音（美國慈悲寺／紐約龍佛寺網站）', 'url': 'https://cibeitemple.org/practice/chanting-mantras/%E6%A5%9E%E4%B8%A5%E5%92%92%E5%85%A8%E6%96%87%E6%B3%A8%E9%9F%B3', 'retrieved': '2026-12-07', 'status': '有聲調拼音；與宣化版音節相符者採其聲調；不是法鼓山念法'}, 'zc': out}, open(R + 'cibei.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
