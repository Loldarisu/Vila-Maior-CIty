"""Telhados de telha sem edificio na fonte nem morada (garagens e anexos) -> anexos.json. Correr depois de medir, desvio e telha."""
from base import *
from scipy import ndimage
from skimage import color as K
from shapely import STRtree
from PIL import ImageDraw
import fidelidade
M=fotos();T=json.load(open(MED+'telhados.json'));fora=[g for g,_ in edificios()]+[shapely.Polygon(q['r']) for q in T if fidelidade._boa(q)]
med=json.load(open(MED+'ruas.json'));larg=lambda r:med.get(r.id+'|%.0f|%.0f'%tuple(r.xz[0]),[0,r.w])[1]
ruas_=shapely.union_all([r.g.buffer(larg(r)/2) for r in ruas()]);shapely.prepare(ruas_);st=STRtree(fora);res=[]
FZ=[g.buffer(.7,join_style=2) for g in fora]
for i in range(SIZE//512):
    for j in range(SIZE//512):
        S=M[j*2048:(j+1)*2048,i*2048:(i+1)*2048];L=K.rgb2lab(S);L=ndimage.gaussian_filter(L,(1.2,1.2,0));m=(L[...,1]>9.5)&(L[...,2]>5)&(L[...,0]>28)&(L[...,2]<L[...,1]*1.75)
        ti=Image.new('L',(2048,2048));DD=ImageDraw.Draw(ti);bx=shapely.box(i*512-HALF,j*512-HALF,i*512+512-HALF,j*512+512-HALF)
        for o in st.query(bx):DD.polygon([((a+HALF-i*512)*4,(b+HALF-j*512)*4) for a,b in FZ[o].exterior.coords],fill=1)
        m&=np.asarray(ti)==0;m=ndimage.binary_opening(m,iterations=4)
        lab,n=ndimage.label(m)
        for k,sl in enumerate(ndimage.find_objects(lab),1):
            q=lab[sl]==k;a=q.sum()/16
            if a<14 or a>500:continue
            y,x=np.nonzero(q);h=shapely.MultiPoint(np.c_[x,y][::max(1,len(x)//1500)]).minimum_rotated_rectangle
            if h.geom_type!='Polygon' or a*16/max(h.area,1)<.7:continue
            c=np.array(h.exterior.coords)[:4]/4;w=np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1]))
            if min(w)<2.8 or max(w)/min(w)>7:continue
            c+=[sl[1].start/4+i*512-HALF,sl[0].start/4+j*512-HALF];g=shapely.Polygon(c)
            if len(st.query(g.buffer(-.4),predicate='intersects')):
                ov=sum(g.intersection(fora[o]).area for o in st.query(g,predicate='intersects'))
                if ov>.12*g.area:continue
            if ruas_.intersects(g.buffer(-1)):continue
            # borda nitida: um telhado acaba de repente, a terra nao
            cx=(g.exterior.segmentize(1));P=shapely.get_coordinates(cx);C=np.array(g.centroid.coords[0]);u=(P-C)/np.hypot(*(P-C).T)[:,None];f=lambda Q:L[np.clip((Q[:,1]+HALF-j*512)*4,0,2047).astype(int),np.clip((Q[:,0]+HALF-i*512)*4,0,2047).astype(int)]
            nit=np.median(np.linalg.norm(f(P+u*.9)-f(P-u*.7),axis=1))
            if nit<15.5:continue
            s=S[sl][q];res.append(dict(r=[[round(float(v),2) for v in p] for p in c],c=[int(v) for v in np.median(s,0)],n=round(float(nit)),a=round(g.area)))
json.dump(res,open(MED+'anexos.json','w'),separators=(',',':'));print(len(res),np.percentile([r['a'] for r in res],[10,50,90]))
