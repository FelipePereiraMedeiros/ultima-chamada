"""doze superfícies ladrilháveis para o resto da ilha, em cinza (a cor vem do modelo): normal xy, claro/escuro e aspereza"""
import numpy as np, cv2
exec(open('tex.py').read().split("def damasco")[0])
from scipy.spatial import cKDTree
def celulas(n,sem,ani=(1,1),jit=1.):
    g=int(round(n**.5)); r=np.random.default_rng(sem); i,j=np.mgrid[0:g,0:g]; p=np.c_[(i.ravel()+.5+(r.random(g*g)-.5)*jit)/g,(j.ravel()+.5+(r.random(g*g)-.5)*jit)/g]; k=np.concatenate([p+np.array([a,b]) for a in (-1,0,1) for b in (-1,0,1)]); t=cKDTree(k*np.array(ani)); X=np.c_[x.ravel(),y.ravel()]*np.array(ani); d,q=t.query(X,3); v=r.random(g*g)[q[:,0]%(g*g)]
    a,b=k[q[:,0]]*ani,k[q[:,1]]*ani; m=(a+b)/2; nn=(b-a); nn/=np.linalg.norm(nn,axis=1)[:,None]; e=((m-X)*nn).sum(1); s=(N,N); return d[:,0].reshape(s),e.reshape(s),v.reshape(s),(q[:,0]%(g*g)).reshape(s)
def torce(a,dx,dy): return cv2.remap(np.pad(a,64,'wrap').astype(np.float32),((x*N+dx+64)).astype(np.float32),((y*N+dy+64)).astype(np.float32),cv2.INTER_LINEAR)
f1,f2,f3=ruido(N,1.7),ruido(N,1.2),ruido(N,.7); fino=ruido(N,.35,220); nz=lambda a:(a-a.min())/(a.max()-a.min())
def risco(sem,b=1.,corte=.06): # rachaduras: onde um ruído cruza zero
    global rg; r0=rg; rg=np.random.default_rng(sem); a=ruido(N,1.9); m=ruido(N,1.6); rg=r0; g=np.hypot(np.roll(a,-1,1)-a,np.roll(a,-1,0)-a); return np.clip(1-np.abs(a)/(g*2.2*b+1e-6),0,1)*st(.3,1.0,m)
R={}
def junta(n,h,k,cinza,rug,cav_=(7,1.6)): 
    nn=normal(h,k); ao=cav(h,*cav_); c=np.clip(cinza*(.45+.55*ao),0,1); c=c*(.5/c.mean()); R[n]=(np.dstack([nn[...,0],nn[...,1],np.clip(c,0,1)]),np.clip(np.broadcast_to(rug,h.shape),0,1)); print(n,c.std().round(3),flush=True)
def madeira():
    a=ruido(N,1.15,None,(9,1)); b=ruido(N,.75,None,(26,1)); dd,ee,v,_=celulas(9,4); no=np.exp(-(dd/.035)**2)*(v>.55); an=S((dd*190+a*.8))*np.exp(-(dd/.10)**2)*(v>.55); h=.5*a+.35*b+.5*an-1.1*no; fend=st(1.35,2.1,ruido(N,1.2,None,(18,1))); h-=1.6*fend; junta('madeira',h*.010,150,.52+.09*a+.07*b+.06*an-.20*no-.26*fend,.62-.10*nz(h)+.18*fend)
def pedra():
    dd,ee,v,_=celulas(196,7); cin=w(np.maximum(0,.045-dd)*18,1.5); h=.95*f1+.40*f2+.10*fino+.35*cin; r=risco(3,1.1); po=st(1.3,2.4,ruido(N,.6,70)); h-=1.0*r+.8*po; junta('pedra',h*.012,120,.5+.075*f1+.06*f2+.03*fino+.05*cin-.20*r-.12*po,.80+.05*f2-.05*cin,(9,1.4))
def casca():
    a=ruido(N,1.5,None,(4.5,1)); b=ruido(N,1.0,None,(5,1)); m=torce(np.abs(banda(N,8,5,(2.6,1))),16*f1,14*f2); pl=st(.10,.75,m); h=pl*1.6+.25*a+.22*b+.10*fino; junta('casca',h*.020,130,.20+.32*pl+.05*a+.05*b,.86,(12,1.2))
def folha():
    H=np.zeros((N,N)); G=np.zeros((N,N))
    for s,n in ((21,180),(22,260),(23,340)):
        dd,ee,v,i=celulas(n,s,(1,1.0)); r=np.random.default_rng(s); q=r.random(100000)[i]; hh=st(0,.018,ee)*(.45+.55*v)+.25*S(dd*60+q*9)*0+.2*(q-.5); k=hh>H; H=np.where(k,hh,H); G=np.where(k,.30+.34*v+.16*st(0,.02,ee),G)
    junta('folha',H*.05,70,G+.04*fino,.62,(8,1.8))
def reboco():
    dd,ee,v,_=celulas(16,9); lasca=st(1.05,1.25,ruido(N,1.7)); h=.35*f1+.25*f2+.12*fino-1.5*lasca-.8*risco(8,1.0); junta('reboco',h*.008,120,.55+.05*f1+.035*f2-.13*lasca-.14*risco(8,1.0),.88-.04*f2,(10,1.0))
def palha():
    h=np.zeros((N,N)); g=np.zeros((N,N))
    for s in range(5):
        a=ruido(N,.95,None,(15,1)); b=torce(a,0,9*ruido(N,1.8)); k=b+s*.10>h; g=np.where(k,.42+.11*b,g); h=np.maximum(h,b+s*.10)
    junta('palha',h*.010,130,np.clip(g,.05,1),.85,(6,1.3))
def telha():
    ty=y*8; ry=np.floor(ty); tx=x*8+.5*(ry%2); ix=np.floor(tx)%8; u=tx%1; v_=ty%1; r=np.random.default_rng(5).random((8,8)); idd=r[ry.astype(int)%8,ix.astype(int)]; cu=.08+.10*np.abs(u-.5)**2.3*8*.5; borda=st(0,.045,u)*st(0,.045,1-u)*st(0,.06,v_-cu*.0); arc=st(-.03,.03,(1-v_)-cu*.6); h=(1-v_)*.9*0+v_*1.0*borda+.10*f2+.07*fino; h=h+idd*.25; junta('telha',h*.020,110,(.42+.20*idd+.05*f2)*(.45+.55*borda)*(.6+.4*arc),.74+.1*idd)
def metal():
    a=ruido(N,1.0,None,(1,14)); am=ruido(N,1.8,16); fer=st(.35,1.2,.75*f1+.5*f2); h=.30*am+.05*a+.05*fino-.35*fer*(.6+.4*fino); junta('metal',h*.010,110,.56+.035*a+.03*f1-.20*fer,.36+.05*a+.05*f1+.42*fer,(8,.8))
def grama():
    h=np.zeros((N,N)); g=np.zeros((N,N)); r=np.random.default_rng(4); im=np.zeros((N*3,N*3),np.float32); hi=np.zeros((N*3,N*3),np.float32)
    L_=[]
    for i in range(15000): L_.append((r.random()*N,r.random()*N,r.uniform(22,52),r.normal(0,.9)-pi/2,r.random()))
    im=np.full((N,N),.17,np.float32); hi=np.zeros((N,N),np.float32)
    for j,(px,py,l,a,c) in enumerate(L_):
        q=j/len(L_); b=[(px+C(a+.5*t*(c-.5))*l*t,py+S(a+.5*t*(c-.5))*l*t) for t in np.linspace(0,1,5)]
        for ox in (-N,0,N):
            for oy in (-N,0,N):
                P_=np.array([(u+ox,v+oy) for u,v in b]); 
                if P_[:,0].max()<0 or P_[:,0].min()>N or P_[:,1].max()<0 or P_[:,1].min()>N: continue
                for k in range(4): cv2.line(im,tuple((P_[k]*8).astype(int).tolist()),tuple((P_[k+1]*8).astype(int).tolist()),float(.22+.22*q+.18*c+.06*k),max(1,3-k//2),cv2.LINE_AA,3); cv2.line(hi,tuple((P_[k]*8).astype(int).tolist()),tuple((P_[k+1]*8).astype(int).tolist()),float(.3+.6*q+.05*k),max(1,3-k//2),cv2.LINE_AA,3)
    junta('grama',w(hi,.8)*.05,60,im.astype(float)*(1+.10*f1),.80,(9,1.5))
def terra():
    dd,ee,v,i=celulas(1100,12); r=(v-.72).clip(0)*.055+.002; pe=np.clip(1-(dd/np.maximum(r,1e-4))**2,0,1)**.5*(v>.72); h=.7*f1+.35*f2+.22*f3+.10*fino; h=np.where(pe>0,h*.4+1.2*pe*(v+.2)+.2,h); junta('terra',h*.013,120,np.where(pe>0,.52+.22*(v-.72)*3+.10*pe,.42+.07*f1+.06*f2+.05*f3),np.where(pe>0,.62,.92))
def laje():
    dd,ee,v,i=celulas(30,15,jit=.75); r=np.random.default_rng(2).normal(size=(4000,2)); ee=ee+.0022*f2+.0010*f3; b=st(.004,.016,ee); inc=(r[i%4000,0]*(x*N%(N))/N*0); bo=st(.0,.045,ee); h=b*(1.6+.5*(v-.5)+.35*bo)+(.30*f1+.20*f2+.08*fino)*b+.25*f3*(1-b)-.7*risco(18,.9)*b; junta('laje',h*.016,120,(.50+.20*(v-.5)+.06*f1+.05*f2-.12*risco(18,.9))*b+.20*(1-b),.70+.12*(1-b)-.10*bo+.05*f2,(9,1.1))
def areia():
    on=S(2*pi*(y*13+.55*ruido(N,2.1)*.22+.06*f1)); h=.9*nz(on)**1.3+.10*f1+.05*fino+.05*ruido(N,.1,400); dd,ee,v,i=celulas(500,33); pe=np.clip(1-(dd/.006)**2,0,1)*(v>.9); h+=.6*pe; junta('areia',h*.012,130,.5+.07*nz(on)+.035*f1+.03*fino+.12*pe,.93-.3*pe,(8,.7))
import os; O='/home/claude/real/real3d/t/'
for f in (madeira,pedra,casca,folha,reboco,palha,telha,metal,grama,terra,laje,areia): f()
A=np.concatenate([R[n][0] for n in R]); B=np.concatenate([R[n][1] for n in R])
sm_=lambda a:cv2.resize(a,(N,N))
for i,n in enumerate(R): cv2.imwrite(f'{O}s_{n}.webp',(np.clip(R[n][0],0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,84])
cv2.imwrite(O+'s_rug.webp',(np.clip(np.concatenate([cv2.resize(R[n][1],(256,256)) for n in R]),0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,85])
# amostra iluminada para conferir
v=[]
for n in R:
    a=R[n][0]; nx,ny=a[...,0]*2-1,a[...,1]*2-1; nz_=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1)); l=np.clip(nx*-.55+ny*.55+nz_*.62,0,1); v.append(cv2.resize((a[...,2]*l*1.5).clip(0,1),(400,400)))
cv2.imwrite('/tmp/t2.png',(np.concatenate([np.concatenate(v[i:i+6],1) for i in (0,6)])*255).astype(np.uint8)); os.system(f'du -ch {O}s_*.webp | tail -1')
