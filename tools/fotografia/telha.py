"""Retangulo do telhado junto a cada morada oficial sem edificio na fonte -> telhados.json (s: nitidez das bordas, g: parte verde, c: cor)."""
from base import *
from scipy import ndimage
from skimage import color as K
from multiprocessing import Pool
M=fotos()
R=15.;N=int(R*4);ax=(np.arange(-N,N+1))*.25;ST=2;off=np.arange(-N,N+1,ST)*.25   # grelha de 0,5 m
TH=np.radians(np.arange(0,90,5));I0=N//ST
def ajusta(p):
    x,z=p;H=22;u=int((x+HALF)*4);v=int((z+HALF)*4);h=H*4
    if not(h<u<PX-h-1 and h<v<PX-h-1):return None
    C=K.rgb2lab(M[v-h:v+h+1,u-h:u+h+1]).astype(np.float32);C[...,1:]*=1.5;C=ndimage.gaussian_filter(C,(1,1,0));best=[]
    A,B=np.meshgrid(ax,ax)
    for t in TH:
        c,s=np.cos(t),np.sin(t);X=A*c-B*s;Z=A*s+B*c      # eixos rodados
        S=np.stack([ndimage.map_coordinates(C[...,k],[(Z*4+h).ravel(),(X*4+h).ravel()],order=1).reshape(A.shape) for k in range(3)],-1)
        gx=np.zeros(A.shape,np.float32);gy=gx.copy();gx[:,3:-3]=np.sqrt(((S[:,6:]-S[:,:-6])**2).sum(-1))[:,:];gy[3:-3]=np.sqrt(((S[6:]-S[:-6])**2).sum(-1))
        gx=np.minimum(gx,30);gy=np.minimum(gy,30);cy=np.vstack([np.zeros((1,gx.shape[1])),np.cumsum(gx,0)]);cx=np.hstack([np.zeros((gy.shape[0],1)),np.cumsum(gy,1)])
        g=(S[...,1]<-9).astype(np.float32)   # verde
        ig=np.zeros((g.shape[0]+1,g.shape[1]+1));ig[1:,1:]=g.cumsum(0).cumsum(1)
        id_=np.arange(0,2*N+1,ST);lo=id_[off<=-1.5];hi=id_[off>=1.5]
        a,b=[q.ravel() for q in np.meshgrid(lo,hi)];k=(b-a>=26)&(b-a<=88);a,b=a[k],b[k]      # 6,5 a 22 m
        # lados x=a,b ; y=c,d
        Lx=(cy[b+1][:,a]-cy[a][:,a])   # [y-par, x0]
        Lx2=(cy[b+1][:,b]-cy[a][:,b]);Ly=(cx[a][:,b+1]-cx[a][:,a]);Ly2=(cx[b][:,b+1]-cx[b][:,a]);ly=(b-a+1)[:,None];lx=(b-a+1)[None]
        sides=np.stack([Lx/ly,Lx2/ly,Ly/lx,Ly2/lx]);sc=sides.mean(0)*.6+np.sort(sides,0)[:2].mean(0)*.6
        gr=(ig[b+1][:,b+1]-ig[a][:,b+1]-ig[b+1][:,a]+ig[a][:,a])/(ly*lx)
        cen=np.hypot((a+b)[None]/2-N,(a+b)[:,None]/2-N)*.25
        sc=sc-18*np.clip(gr-.1,0,1)-.35*np.maximum(cen-2,0)-.12*np.maximum(np.maximum(lx/ly,ly/lx)-1.8,0)*10+.05*np.sqrt(lx*ly)*.25
        j=np.unravel_index(np.argmax(sc),sc.shape);best.append((float(sc[j]),t,ax[a[j[1]]],ax[b[j[1]]],ax[a[j[0]]],ax[b[j[0]]],float(gr[j])))
    q=max(best);_,t,x0,x1,y0,y1,gr=q;c,s=np.cos(t),np.sin(t);r=[(x+a*c-b*s,z+a*s+b*c) for a,b in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    A_,B_=np.meshgrid(np.arange(x0+1,x1-1,.5),np.arange(y0+1,y1-1,.5));col=np.median(M[((z+A_*s+B_*c+HALF)*4).astype(int),((x+A_*c-B_*s+HALF)*4).astype(int)].reshape(-1,3),0)
    return q[0],r,gr,[int(v) for v in col]
if __name__=='__main__':
    P=moradas();T=shapely.STRtree([g for g,_ in edificios()]);i,dd=T.query_nearest(shapely.points(P),return_distance=True,all_matches=False);dist=np.full(len(P),1e3);dist[i[0]]=dd;k=np.nonzero(dist>5)[0];print(len(P),'moradas,',len(k),'sem edificio',flush=True)
    with Pool(4) as e:r=e.map(ajusta,P[k],chunksize=8)
    o=[dict(p=[float(v) for v in P[a]],r=[[round(float(a_),2),round(float(b_),2)] for a_,b_ in q[1]],c=q[3],s=round(q[0],1),g=round(q[2],2)) for a,q in zip(k,r) if q];json.dump(o,open(MED+'telhados.json','w'),separators=(',',':'));print(len(o),'telhados')
