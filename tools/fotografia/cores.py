"""Cor mediana do telhado de cada edificio da fonte -> cores.json."""
from base import *
M=fotos();cor={}
for b0,k0 in edificios():
    b=b0.buffer(-1);b=b0 if b.is_empty else b;a=b.bounds;X,Z=np.meshgrid(np.arange(a[0],a[2],.5),np.arange(a[1],a[3],.5));k=shapely.contains_xy(b,X,Z)
    if k.sum()<8:continue
    S=M[np.clip((Z[k]+HALF)*4,0,PX-1).astype(int),np.clip((X[k]+HALF)*4,0,PX-1).astype(int)].astype(float);l=S.sum(1);S=S[(l>=np.percentile(l,40))&(l<=np.percentile(l,92))];cor[k0]=[int(t) for t in np.median(S,0)]
json.dump(cor,open(MED+'cores.json','w'),separators=(',',':'));print(len(cor),'telhados com cor')
