import sys,pickle; sys.path.insert(0,'.')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from srtk.mt5_data import load
from srtk.backtest import CONFIGS
from srtk.engine import _run_long
from srtk.bars import resample,ema,atr,ny_offset
def sim(H,L,C,i,entry,stop,tp,end):
    """long; stop once sayilir. R doner (maliyetsiz)"""
    risk=entry-stop; l=L[i+1:end]; h=H[i+1:end]
    a=np.flatnonzero(l<=stop); a=a[0] if len(a) else 10**9
    if tp:
        b=np.flatnonzero(h>=entry+tp*risk); b=b[0] if len(b) else 10**9
        if b<a: return float(tp)
    if a<10**9: return -1.0
    return (C[end-1]-entry)/risk
def job(s):
    base=load(s,'M1'); out=[]
    for sd in('LONG','SHORT'):
        m=base if sd=='LONG' else base.mirrored(); c=replace(CONFIGS[s],touch_tol_atr=.4,break_atr_1h=0.)
        f=resample(m,43200,c.anchor_hour); e10,e20,e100,e200=(ema(f.c,n) for n in(10,20,100,200)); a=atr(f)
        ends=np.append(f.idx.searchsorted(np.arange(1,len(f.c))),len(m.t))  # 12s mum bitis dakikasi
        sg=1 if sd=='LONG' else -1
        for t in _run_long(m,c,sd).trades:
            if t.reason=='OPEN': continue
            i=t.entry_i; en,st=sg*t.entry,sg*t.stop0; b=int(f.idx[i]); p=b-1; A=a[p]; end=min(i+45*1440,len(m.t)); k=c.spread/(en-st)
            d=dict(sym=s,side=sd,kind=t.kind,t=t.entry_t,trail=t.r)
            for n in(1,2,3,5): d[f'tp{n}']=sim(m.h,m.l,m.c,i,en,st,n,end)-k
            # genis stop + 12s EMA20 altinda kapanista cikis
            for w in(1.,2.):
                ws=en-w*A; r=None
                for q in range(b,min(b+120,len(f.c))):
                    lo=m.l[(i+1 if q==b else ends[q-1]):ends[q]]
                    if len(lo) and lo.min()<=ws: r=-1.; break
                    if f.c[q]<e20[q]: r=(f.c[q]-en)/(w*A); break
                if r is None: r=(f.c[min(b+119,len(f.c)-1)]-en)/(w*A)
                d[f'genis{w:.0f}']=r-c.spread/(w*A)
            d.update(stopatr=(en-st)/A, fan=(e10[p]-e20[p])/A, trend=(e20[p]-e100[p])/A, e100egim=(e100[p]-e100[max(p-20,0)])/A, e200ust=float(en>e200[p]),
                tepeye=(sg*t.top12-en)/A, saat=int((t.entry_t+int(ny_offset(np.array([t.entry_t]))[0]))%86400//3600), gun=int((t.entry_t//86400+4)%7))
            out.append(d)
    # basit kiyas: 12s Donchian kirilimi, 2 ATR stop, ters yonde kapanis cikisi
    base_r=[]
    for sd in('LONG','SHORT'):
        m=base if sd=='LONG' else base.mirrored(); f=resample(m,43200,CONFIGS[s].anchor_hour); e20,e100=ema(f.c,20),ema(f.c,100); a=atr(f)
        for nm,N in(('kirilim20',20),('kirilim55',55),('ema20donus',0)):
            q=101
            while q<len(f.c)-1:
                if N: ok=f.c[q]>f.h[q-N:q].max() and f.c[q]>e100[q]
                else: ok=f.l[q]<=e20[q] and f.c[q]>e20[q] and f.c[q]>f.o[q] and e20[q]>e100[q]
                if not ok: q+=1; continue
                en=f.o[q+1]; R=2*a[q]; st=en-R; r=None; z=q+1
                while z<len(f.c):
                    if f.l[z]<=st: r=(min(st,f.o[z])-en)/R; break
                    if f.c[z]<(e20[z] if not N else f.l[max(z-N//2,0):z].min()): r=(f.c[z]-en)/R; break
                    z+=1
                if r is None: break
                base_r.append((s,sd,nm,int(f.start[q+1]) if f.start[q+1]>1e9 else 0,r-CONFIGS[s].spread/R)); q=z
    return out,base_r
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,list(CONFIGS)))
    pickle.dump(([d for r in R for d in r[0]],[b for r in R for b in r[1]]),open(sys.argv[1],'wb'))
    print(sum(len(r[0]) for r in R),sum(len(r[1]) for r in R))
