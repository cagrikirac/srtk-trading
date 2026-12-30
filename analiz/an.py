import pickle,sys
import numpy as np
D,B=pickle.load(open(sys.argv[1],'rb')); cut=int(np.datetime64('2024-01-01','s').astype('int64'))
g=lambda k:np.array([d[k] for d in D]); old=g('t')<cut
def st(r): return f'{len(r):>4} {r.mean():>6.3f}+-{r.std(ddof=1)/max(len(r),1)**.5:.3f}' if len(r)>4 else f'{len(r):>4}      -      '
print('CIKISLAR  eski | yeni')
X=['trail','tp1','tp2','tp3','tp5','genis1','genis2']
for x in X: print(f'{x:<8}',st(g(x)[old]),'|',st(g(x)[~old]))
print('OZELLIK (trail / genis2)')
def show(n,q):
    print(f'{n:<22}',st(g('trail')[old&q]),'|',st(g('trail')[~old&q]),' ## ',st(g('genis2')[old&q]),'|',st(g('genis2')[~old&q]))
for k in('side','kind','sym'):
    for v in sorted(set(g(k))): show(v,g(k)==v)
for s in('XAUUSD',):
    for sd in('LONG','SHORT'): show(s+' '+sd,(g('sym')==s)&(g('side')==sd))
for k in('stopatr','fan','trend','e100egim','tepeye'):
    v=g(k); a,b=np.quantile(v[old],[1/3,2/3])
    for n,q in((f'{k}<{a:.2f}',v<a),(f'{k} orta',(v>=a)&(v<b)),(f'{k}>{b:.2f}',v>=b)): show(n,q)
for n,a,b in(('asya 18-03 NY',18,27),('londra 03-08',3,8),('newyork 08-17',8,17)):
    h=g('saat'); show(n,((h>=a)&(h<b))|((h+24>=a)&(h+24<b)))
print('BASIT KIYAS eski | yeni')
for nm in('kirilim20','kirilim55','ema20donus'):
    for s in['hepsi']+sorted({b[0] for b in B}):
        r=[(b[3],b[4]) for b in B if b[2]==nm and s in('hepsi',b[0])]; t=np.array([x[0] for x in r]); r=np.array([x[1] for x in r]); print(f'{nm:<11}{s:<8}',st(r[t<cut]),'|',st(r[t>=cut]))
