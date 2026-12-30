import sys,pickle; sys.path.insert(0,'.')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from srtk.mt5_data import load
from srtk.backtest import CONFIGS
from srtk.bars import resample,ema,atr
sys.path.insert(0,sys.argv[2]); from feat import sim
D,_=pickle.load(open(sys.argv[1],'rb')); K=30
def job(s):
    rng=np.random.default_rng(1); base=load(s,'M1'); o=[]
    for sd in('LONG','SHORT'):
        m=base if sd=='LONG' else base.mirrored(); f=resample(m,43200,CONFIGS[s].anchor_hour)
        e20,e100,a=ema(f.c,20),ema(f.c,100),atr(f); ends=np.append(f.idx.searchsorted(np.arange(1,len(f.c))),len(m.t))
        up=np.zeros(len(f.c),bool); up[1:]=(f.c[:-1]>e20[:-1])&(e20[:-1]>e100[:-1]); up[:101]=False
        ok=np.flatnonzero(up[f.idx])
        for d in D:
            if d['sym']!=s or d['side']!=sd: continue
            # ayni yon, +-90 gun, ayni trend sarti, ayni stop/ATR; giris dakikasi rastgele
            z=ok[ok.searchsorted(m.t.searchsorted(d['t']-90*86400)):ok.searchsorted(m.t.searchsorted(d['t']+90*86400))]
            if len(z)<100: continue
            q3=[];qw=[]
            for i in rng.choice(z,K):
                b=int(f.idx[i]); A=a[b-1]; en=m.c[i]; sp=CONFIGS[s].spread
                R=max(d['stopatr'],.05)*A; q3.append(sim(m.h,m.l,m.c,i,en,en-R,3,min(i+45*1440,len(m.t)))-sp/R)
                ws=en-2*A; r=None; last=min(b+119,len(f.c)-1)
                for q in range(b,last+1):
                    lo=m.l[(i+1 if q==b else ends[q-1]):ends[q]]
                    if len(lo) and lo.min()<=ws: r=-1.; break
                    if f.c[q]<e20[q]: r=(f.c[q]-en)/(2*A); break
                qw.append((r if r is not None else (f.c[last]-en)/(2*A))-sp/(2*A))
            o.append((s,sd,d['t'],d['tp3'],np.mean(q3),d['genis2'],np.mean(qw)))
    return o
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=[x for r in ex.map(job,list(CONFIGS)) for x in r]
    c=int(np.datetime64('2024-01-01','s').astype('int64'))
    def p(n,x):
        a=np.array([r[3:] for r in x]); f=lambda u,v:f'bot {u.mean():>6.3f} rastgele {v.mean():>6.3f} fark {(u-v).mean():>6.3f}+-{(u-v).std(ddof=1)/len(u)**.5:.3f}'
        print(f'{n:<22}{len(x):>4} | +3R: {f(a[:,0],a[:,1])} | genis: {f(a[:,2],a[:,3])}')
    M=('XAUUSD','XAGUSD')
    for n,q in(('hepsi eski',lambda r:r[2]<c),('hepsi yeni',lambda r:r[2]>=c),('doviz eski',lambda r:r[2]<c and r[0] not in M),('doviz yeni',lambda r:r[2]>=c and r[0] not in M),('altin long eski',lambda r:r[2]<c and r[:2]==('XAUUSD','LONG')),('altin long yeni',lambda r:r[2]>=c and r[:2]==('XAUUSD','LONG')),('gumus long yeni',lambda r:r[2]>=c and r[:2]==('XAGUSD','LONG')),('hepsi',lambda r:1)): p(n,[r for r in R if q(r)])
