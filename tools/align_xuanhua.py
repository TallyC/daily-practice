import json,sys
sys.path.insert(0,'/home/user/daily-practice/tools')
from make_zhuyin import to_zhuyin
d=json.load(open('/home/user/daily-practice/data/lengyan.json'));z=json.load(open('/home/user/daily-practice/data/zhuyin.json'))
xh=json.load(open('/home/user/daily-practice/data/src/xuanhua_pinyin.json'))
chars=[(n+1,i,c) for n,t in enumerate(d['ju']) for i,c in enumerate(t)]
strip=lambda s:s.lstrip('˙').rstrip('ˊˇˋ˙')
syl=[]
for n in sorted(xh,key=int):
    for s in xh[n]:
        try: zz=strip(to_zhuyin(s))
        except Exception: zz='?'+s
        syl.append((int(n),s,zz))
N,M=len(chars),len(syl); print(N,M)
cand=[set(strip(x) for x in z['zy'].get(c,[])) for _,_,c in chars]
for ov in z['zyo']:
    pass
import numpy as np
INF=-10**6
dp=np.full((N+1,M+1),INF,dtype=np.int32);bt=np.zeros((N+1,M+1),dtype=np.int8)
dp[0,:]=0
for j in range(M+1): dp[0,j]=-2*j; bt[0,j]=2
for i in range(N+1): dp[i,0]=-2*i; bt[i,0]=1
for i in range(1,N+1):
    ci=cand[i-1]
    for j in range(1,M+1):
        sc=3 if syl[j-1][2] in ci else -1
        best=dp[i-1,j-1]+sc;b=0
        if dp[i-1,j]-2>best: best=dp[i-1,j]-2;b=1
        if dp[i,j-1]-2>best: best=dp[i,j-1]-2;b=2
        dp[i,j]=best;bt[i,j]=b
i,j=N,M;pairs=[]
while i>0 or j>0:
    b=bt[i,j]
    if i>0 and j>0 and b==0: pairs.append((i-1,j-1));i-=1;j-=1
    elif i>0 and (b==1 or j==0): pairs.append((i-1,None));i-=1
    else: pairs.append((None,j-1));j-=1
pairs.reverse()
ok=bad=gapc=gaps=0;out={};badl=[]
for ci,sj in pairs:
    if ci is None: gaps+=1; badl.append(('extra syl',syl[sj])); continue
    if sj is None: gapc+=1; badl.append(('no syl',chars[ci])); continue
    n,i_,c=chars[ci]
    if syl[sj][2] in cand[ci]: ok+=1
    else: bad+=1; badl.append(('mism',chars[ci],syl[sj][1]))
    out[f"{n}:{i_}"]=syl[sj][1]
print('match',ok,'mismatch',bad,'char w/o syl',gapc,'extra syl',gaps)
res={}
for ci,sj in pairs:
    if ci is None or sj is None: continue
    n,i_,c=chars[ci]; key=f"{n}:{i_}"
    full=[x for x in z['zy'].get(c,[]) if strip(x)==syl[sj][2]]
    if full: res[key]=[full[0],'m']
    elif not syl[sj][2].startswith('?'): res[key]=[syl[sj][2],'g']
json.dump({'source':{'name':'大佛頂首楞嚴神咒 漢語拼音（法界佛教總會／宣化上人版 lengyan.pdf，無聲調）','url':'https://www.drbachinese.org/online_reading/drba_others/lengyan.pdf','retrieved':'2026-12-07','status':'音節取自宣化上人版，聲調借字典；g＝與字典音不合，待核對；不是法鼓山課誦本'},'zx':res},open('/home/user/daily-practice/data/xuanhua.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(res),sum(1 for v in res.values() if v[1]=='g'))
