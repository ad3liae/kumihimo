"""アプリのアイコン（Task 132）を描く。角八つ組の「組みはじめ」。

アプリに載せた形 Kumihimo/Resources/BraidSections/kaku-yatsu-8 を読み、紐の口から糸を台の8つの場所へ張り、
長さを縮めながら重なりを解いて（fell）、奥行きつきで描く。約1分。
    python3 render_icon.py <出力先>     # numpy, numba, scipy, Pillow
"""
import json,math,os,sys
import numpy as np,numba as nb
from PIL import Image,ImageFilter
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import linear_sum_assignment

HERE=os.path.dirname(os.path.abspath(__file__))
D=os.environ.get('BRAID_SECTIONS',os.path.join(HERE,'..','..','Kumihimo','Resources','BraidSections'))+'/'
BRAID='kaku-yatsu-8'
# 台の場所 1〜8 の向き（北から時計回り、度）
PLACES={1:-14,2:14,3:76,4:104,5:166,6:194,7:256,8:284}
WHITE,CORAL,LAPIS,GOLD,GREEN='fffaf0','e6494b','1e50a2','f8b500','00866b'  # 白・珊瑚朱・瑠璃紺・山吹・鸚緑
COLOURS={1:CORAL,8:LAPIS,5:GOLD,4:GREEN,2:WHITE,3:WHITE,6:WHITE,7:WHITE}
BACKGROUND=('ffffff','eeeae2')
SIZE,SS=1024,2;N=SIZE*SS
SCALE,DIST,CENTRE=101,40,(-1.0,-.75)   # 拡大・目の距離・中心
AZIMUTH,ELEVATION,ROLL=20,-30,-38      # 見る向き: 台の下から見上げる

def load(id):
    h=json.load(open(D+id+'.json')); p=np.fromfile(D+id+'.f32','<f4').reshape(-1,3).astype(float)
    return h,p

def build(id,k0,k1):
    """segments: list of (points Nx3, yarn0 idx, tangents by gradient) per section/silk"""
    h,p=load(id); L=h['section']['length'];T=h['section']['turn']
    nxt={y['number']:y['next'] for y in h['yarns']}; inv={v:k for k,v in nxt.items()}
    s=h['silks']; out=[]
    for k in range(k0,k1):
        a=k*T;c,sn=math.cos(a),math.sin(a)
        for f in range(len(s['yarn'])):
            q=p[s['firstPoint'][f]:s['firstPoint'][f]+s['pointCount'][f]]
            q=np.c_[q[:,0]+k*L, c*q[:,1]-sn*q[:,2], sn*q[:,1]+c*q[:,2]]
            m=s['yarn'][f]
            for _ in range(abs(k)): m=inv[m] if k>0 else nxt[m]
            out.append((q,m))
    return h,out

def segs(strands,cols,r):
    A=[];B=[];C=[]
    for q,m in strands:
        A.append(q[:-1]);B.append(q[1:]);C.append(np.repeat(np.array(cols[m],float)[None],len(q)-1,0))
    A=np.concatenate(A);B=np.concatenate(B);C=np.concatenate(C)
    return A,B,C,np.full(len(A),float(r))

@nb.njit(parallel=True,cache=True)
def raster(A,B,R,W,H):
    Z=np.full((H,W),-1e9);I=np.full((H,W),-1,np.int32);TT=np.zeros((H,W))
    nt=16; n=len(A)
    for t in nb.prange(nt):
        y0b=H*t//nt;y1b=H*(t+1)//nt
        for i in range(n):
            r=R[i];ax,ay,az=A[i,0],A[i,1],A[i,2];bx,by,bz=B[i,0]-ax,B[i,1]-ay,B[i,2]-az
            y0=max(y0b,int(min(ay,ay+by)-r));y1=min(y1b,int(max(ay,ay+by)+r)+2)
            if y0>=y1: continue
            x0=max(0,int(min(ax,ax+bx)-r));x1=min(W,int(max(ax,ax+bx)+r)+2)
            bb=bx*bx+by*by+bz*bz+1e-12
            for y in range(y0,y1):
                for x in range(x0,x1):
                    px=x-ax;py=y-ay
                    # ray p + z*(0,0,1), cylinder
                    zz=-1e9;tt=0.
                    a=1-bz*bz/bb
                    if a>1e-9:
                        pb=px*bx+py*by
                        b=-pb*bz/bb; c=px*px+py*py-pb*pb/bb-r*r
                        d=b*b-a*c
                        if d>=0:
                            z=(-b+math.sqrt(d))/a; u=(pb+z*bz)/bb
                            if 0<=u<=1: zz=z;tt=u
                    for e in (0,1):
                        ex=px-e*bx;ey=py-e*by;d=r*r-ex*ex-ey*ey
                        if d>=0:
                            z=math.sqrt(d)+e*bz
                            if z>zz and zz<-1e8: zz=z;tt=float(e)
                    if zz>-1e8 and zz+az>Z[y,x]: Z[y,x]=zz+az;I[y,x]=i;TT[y,x]=tt
    return Z,I,TT

@nb.njit(parallel=True,cache=True)
def ao(Z,I,rad,ndir,nst):
    H,W=Z.shape;O=np.ones((H,W))
    for y in nb.prange(H):
        for x in range(W):
            if I[y,x]<0: continue
            s=0.
            j=((x*7+y*13)%16)/16.
            for d in range(ndir):
                a=(d+j)*2*math.pi/ndir;ca=math.cos(a);sa=math.sin(a);m=0.
                for k in range(1,nst+1):
                    q=rad*(k/nst)**1.5; X=int(x+ca*q);Y=int(y+sa*q)
                    if X<0 or Y<0 or X>=W or Y>=H or I[Y,X]<0: continue
                    dz=Z[Y,X]-Z[y,x]-1.0
                    if dz>0:
                        v=dz/math.sqrt(dz*dz+q*q)*(1-0.5*q/rad)
                        if v>m:m=v
                s+=m
            O[y,x]=1-s/ndir
    return O

def lin(c): c=np.asarray(c,float);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)

def srgb(c): c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)

def hexc(s): s=s.lstrip('#');return tuple(int(s[i:i+2],16)/255 for i in(0,2,4))

def shade(A,B,C,R,W,H,light=(-.45,-.6,.75),aorad=60,aoP=1.3,spec=.35,amb=.42,shadow=True,fib=.0):
    """A,B in px coords, y down, z toward viewer. returns rgb linear, alpha"""
    Z,I,T=raster(A,B,R,W,H); M=I>=0
    L=np.array(light,float);L/=np.linalg.norm(L)
    yy,xx=np.nonzero(M);i=I[M];t=T[M][:,None]
    ax=A[i];d=B[i]-A[i]
    P=np.c_[xx,yy,Z[M]].astype(float)
    N=P-(ax+d*t);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    Tg=d/(np.linalg.norm(d,axis=1,keepdims=True)+1e-9)
    if fib:
        ref=np.array([.31,.52,.79]);e1=np.cross(Tg,ref);e1/=np.linalg.norm(e1,axis=1,keepdims=True)+1e-9;e2=np.cross(Tg,e1)
        ph=np.arctan2((N*e1).sum(1),(N*e2).sum(1))
        w=np.sin(ph*15+i*0)+.6*np.sin(ph*26+1.3);dw=np.cos(ph*15)+.9*np.cos(ph*26+1.3)
        Np=N;side=np.cross(Tg,N);N=N-side*(fib*dw)[:,None];N/=np.linalg.norm(N,axis=1,keepdims=True)
    dif=np.clip((N@L+.25)/1.25,0,1)
    if shadow:
        up=np.array([0,1.,0]);X=np.cross(up,L);X/=np.linalg.norm(X);Y=np.cross(L,X);RM=np.stack([X,Y,L])
        a=A@RM.T;b=B@RM.T;q=P@RM.T;f=.5
        lo=a[:,:2].min(0)-R.max()-4
        sz=((a[:,:2].max(0)-lo+R.max()+8)*f).astype(int)
        off=np.array([lo[0],lo[1],0])
        S,_,_=raster((a-off)*f,(b-off)*f,R*f,int(sz[0])+2,int(sz[1])+2)
        g=(q-off)*f;sh=np.zeros(len(q));r0=R[0]*f
        for dx,dy in [(0,0),(1.5,.5),(-1.5,-.5),(.5,-1.5),(-.5,1.5),(3,2),(-3,2),(2,-3),(-2,-3)]:
            X_=np.clip((g[:,0]+dx).astype(int),0,S.shape[1]-1);Y_=np.clip((g[:,1]+dy).astype(int),0,S.shape[0]-1)
            sh+=(S[Y_,X_]<g[:,2]+r0*.6+2)
        dif=dif*(.25+.75*sh/9)
    O=ao(Z,I,aorad,12,7)[M]**aoP
    V=np.array([0,0,1.]);Hh=L+V;Hh/=np.linalg.norm(Hh)
    th=Tg@Hh;kk=np.sqrt(np.clip(1-th*th,0,1))**60*np.clip(N@Hh,0,1)**3
    base=C[i]
    # occluded colour keeps saturation: multi-bounce
    Oc=O[:,None]**(1.35-.6*base)
    if fib: Oc=Oc*(1+.09*w)[:,None]
    col=base*(amb*Oc+1.0*dif[:,None]*(.35+.65*Oc))+spec*(kk*O*dif)[:,None]*(.55+.45*base/(base.max(1,keepdims=True)+1e-6))
    rgb=np.zeros((H,W,3));rgb[M]=col
    return rgb,M.astype(float),Z,I

def down(rgb,a,n):
    H,W=a.shape
    p=(rgb*a[...,None]).reshape(H//n,n,W//n,n,3).mean((1,3));b=a.reshape(H//n,n,W//n,n).mean((1,3))
    return p,b   # premultiplied linear

def rot(ax,a):
    c,s=math.cos(a),math.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])

@nb.njit(cache=True)
def relax(X,sid,free,dmin,it,step,wa):
    n=len(X);cap=n*60;pi=np.empty(cap,np.int32);pj=np.empty(cap,np.int32);m=0
    for t in range(it):
        if t%25==0:
            m=0;rr=(dmin*1.6)**2
            for i in range(n):
                for j in range(i+1,n):
                    if sid[i]==sid[j] or not(free[i] or free[j]): continue
                    dx=X[i,0]-X[j,0]
                    if dx*dx>rr: continue
                    d=dx*dx+(X[i,1]-X[j,1])**2+(X[i,2]-X[j,2])**2
                    if d<rr and m<cap: pi[m]=i;pj[m]=j;m+=1
        P=X.copy()
        for i in range(1,n-1):
            if free[i]:
                for c in range(3): X[i,c]+=step*(wa[i]*P[i-1,c]+(1-wa[i])*P[i+1,c]-P[i,c])
        for _ in range(3):
            for q in range(m):
                i=pi[q];j=pj[q];d=0.
                for c in range(3): d+=(X[i,c]-X[j,c])**2
                if d<dmin*dmin and d>1e-12:
                    d=math.sqrt(d);wi=1. if free[i] else 0.;wj=1. if free[j] else 0.
                    g=.8*(dmin-d)/d/(wi+wj)
                    for c in range(3):
                        e=(X[i,c]-X[j,c])*g; X[i,c]+=e*wi;X[j,c]-=e*wj
    return X

def packed(n):
    if n<=1:return np.zeros((n,2))
    g=[(i+.5*(j%2),j*3**.5/2) for i in range(-5,6) for j in range(-5,6)]
    g=np.array(g);best=None
    for ox in np.linspace(0,.5,6):
        for oy in np.linspace(0,.9,8):
            d=np.hypot(g[:,0]-ox,g[:,1]-oy);k=np.argsort(d)[:n]
            if best is None or d[k].max()<best[0]: best=(d[k].max(),g[k]-g[k].mean(0))
    return best[1]

def fell(id,places,slope=30,depth=14,reach=26,hold=1.2,it=2500,back=8,verbose=0,phase=None):
    """places: number -> angle clockwise from north (deg). returns h, strands in (y east, z north, x up)"""
    h=load(id)[0];Ls=h['section']['length'];nb_=int(depth/Ls)+2
    h,o=build(id,-nb_,0);nx=h['silks']['next'];n=len(nx);yn=h['silks']['yarn']
    num={}
    ch=[]
    for f0 in range(n):
        f=f0;P=[]
        for k in range(nb_):
            q,m=o[k*n+f];P.append(q if k==0 else q[1:]);f=nx[f]
        ch.append((np.concatenate(P),yn[f],m))   # number at x=0
    dm=h['silkDiameter'];pk=packed(n//len(h['yarns']))*dm*1.02
    s=math.sin(math.radians(slope));c=math.cos(math.radians(slope));D={}
    ends=[None]*n
    dl=[]
    for y in h['yarns']:
        E=np.mean([c_[0][-1] for c_ in ch if c_[1]==y['number']],0);dl.append(math.degrees(math.atan2(E[1],E[2]))-places[y['number']])
    z=np.exp(1j*np.radians(dl)).mean();ph=math.degrees(np.angle(z));print(id,'phase',round(ph),'coherence',round(abs(z),2),[round((q-ph+180)%360-180) for q in dl],flush=True)
    if phase is None: phase=ph
    places={k:v+phase for k,v in places.items()}
    for y in h['yarns']:
        i=[a for a in range(n) if ch[a][1]==y['number']];t=math.radians(places[y['number']])
        rad=np.array([0,math.sin(t),math.cos(t)]);d=rad*c+np.array([s,0,0]);e1=np.cross(d,[1,0,0]);e1/=np.linalg.norm(e1);e2=np.cross(e1,d)
        E=np.array([ch[a][0][-1] for a in i]);E=E-E.mean(0)
        pp=packed(len(i))*dm*1.02;G=pp[:,:1]*e1+pp[:,1:]*e2
        r,cc=linear_sum_assignment(((E[:,None]-G[None])**2).sum(-1))
        for a,b in zip(r,cc): ends[i[a]]=(d*reach+G[b],d)
    if verbose: pass
    X=[];sid=[];fr=[];cuts=[0]
    for a in range(n):
        q=ch[a][0];p=q[-1];e=ends[a][0];L=np.linalg.norm(e-p);g=np.cumsum(np.minimum(.18*1.035**np.arange(300),1.));g=g[g<L-.5];u=np.r_[g/L,1][:,None]
        Y=np.r_[q,p+(e-p)*u];X.append(Y);sid+=[a]*len(Y);f=Y[:,0]>-hold;f[0]=False;f[-1]=False
        fr.append(f);cuts.append(cuts[-1]+len(Y))
    X=np.concatenate(X);l=np.r_[1,np.linalg.norm(np.diff(X,axis=0),axis=1),1]+1e-9;wa=l[1:]/(l[1:]+l[:-1])
    X=relax(X,np.array(sid),np.concatenate(fr),dm,it,.9,wa)
    st=[]
    for a in range(n):
        Y=X[cuts[a]:cuts[a+1]];
        u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]
        k=CubicSpline(u,Y);uu=np.r_[np.arange(0,u[-1]-12,.045),np.linspace(u[-1]-11.9,u[-1],60)]
        st.append((k(uu),ch[a][2]))
    # overlap check
    return h,st

def cam(st,az,el,roll=0):
    """az: which compass side the viewer stands on, el: elevation of the eye above horizontal (deg)"""
    a,e=math.radians(az),math.radians(el)
    out=np.array([math.sin(e),math.sin(a)*math.cos(e),math.cos(a)*math.cos(e)]) # to viewer (x up,y,z)
    up=np.array([1.,0,0]);up=up-out*(up@out);up/=np.linalg.norm(up);right=np.cross(up,out)
    M=rot('z',math.radians(roll))@np.stack([right,up,out])
    return [(q@M.T,m) for q,m in st]

def ext(q,T):
    n=len(q)-60;g=gaussian_filter1d;q=np.r_[g(q[:n],6,axis=0,mode='nearest'),q[n+4:]];t=T.copy();t/=np.linalg.norm(t);far=500.
    if t[2]>0: far=min(far,max(.1,(DIST*.75-q[-1,2])/t[2]))
    q=np.r_[q,q[-1]+t*np.geomspace(1,far,60)[:,None]] if far>1 else q
    k=np.argmax(q[:,2]>DIST*.75) if (q[:,2]>DIST*.75).any() else len(q)
    return q[:k]

def main(out):
    os.makedirs(out,exist_ok=True)
    h,st=fell(BRAID,PLACES,it=1500,phase=0)
    cs=cam(st,AZIMUTH,ELEVATION,ROLL);T={}
    for q,m in cs: T.setdefault(m,[]).append(q[-1]-q[-61])
    T={m:np.mean(t,0) for m,t in T.items()}
    s=SCALE*SS
    A,B,C,R=segs([(ext(q,T[m]),m) for q,m in cs],{k:lin(hexc(c)) for k,c in COLOURS.items()},h['silkDiameter']/2*1.14)
    zm=(A[:,2]+B[:,2])/2
    def pr(p):
        g=DIST/(DIST-p[:,2]);return np.c_[N/2+(p[:,0]-CENTRE[0])*g*s,N/2-(p[:,1]-CENTRE[1])*g*s,p[:,2]*g*s]
    a,b=pr(A),pr(B);R=R*DIST/(DIST-zm)*s
    k=((np.maximum(a,b)[:,:2]>-.25*N)&(np.minimum(a,b)[:,:2]<1.25*N)).all(1)
    rgb,al,_,_=shade(a[k],b[k],C[k],R[k],N,N,aorad=.55*s,fib=.3)
    p,m=down(rgb,al,SS);S=SIZE                     # p は線形・乗算済み、m は不透明度
    y,x=np.mgrid[0:S,0:S]/S;t=(y*.8+x*.2)[...,None]
    G=lin(hexc(BACKGROUND[0]))*(1-t)+lin(hexc(BACKGROUND[1]))*t
    sm=Image.fromarray((m*255).astype('uint8')).resize((256,256)).transform((256,256),Image.AFFINE,(1,0,-5,0,1,-9))
    sm=np.asarray(sm.filter(ImageFilter.GaussianBlur(7)).resize((S,S),Image.BICUBIC))/255
    G=G*(1-.42*sm[...,None])
    img=lambda z:Image.fromarray((z*255).round().astype('uint8'))
    img(srgb(p+G*(1-m[...,None]))).save(f'{out}/AppIcon.png')
    c=p/np.maximum(m,1e-6)[...,None]
    img(np.dstack([srgb(c*.88),m])).save(f'{out}/AppIcon-dark.png')       # 背景は透明
    # 色合い調整: 明るさだけ。暗い色の糸が沈まないよう底を上げ、黒の上に置く
    g=srgb(c@np.array([.2126,.7152,.0722]))
    img((.30+.70*g)*(g>0)*m).save(f'{out}/AppIcon-tinted.png')

if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else '.')
