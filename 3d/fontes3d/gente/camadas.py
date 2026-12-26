# relevo miúdo por tipo de superfície: RG relevo, B claro/escuro, e o recorte à parte
import numpy as np, cv2, cairocffi as cr, math, random
from PIL import Image
S=512; T='/home/claude/real/real3d/t/'; rg=np.random.default_rng(3); random.seed(5); L=[]; A=[]
def ler(n): return np.asarray(Image.open(T+n+'.webp').convert('RGB').resize((S,S),Image.LANCZOS)).astype(np.float32)/255
def nrm(h,f): dx=(np.roll(h,-1,1)-np.roll(h,1,1))*f; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*f; n=np.dstack([-dx,dy,np.ones_like(h)]); return n/np.linalg.norm(n,axis=2)[...,None]*.5+.5
def bl(x,s): return cv2.GaussianBlur(np.tile(x,(3,3)),(0,0),s)[S:2*S,S:2*S]
um=np.ones((S,S),np.float32)
def poe(h,f,a=None,tom=None): n=nrm(h.astype(np.float32),f); t=tom if tom is not None else np.clip((h-h.min())/(np.ptp(h)+1e-6),0,1); L.append(np.dstack([n[...,0],n[...,1],t])); A.append(um if a is None else a)
def usa(n): a=ler(n); L.append(np.dstack([a[...,0],a[...,1],np.clip(a[...,2],0,1)])); A.append(um)
# 0 poros
d=np.full((S,S),9.,np.float32); P=rg.random((1500,2))*S
for ox in(-S,0,S):
    for oy in(-S,0,S): pass
yy,xx=np.mgrid[0:S,0:S].astype(np.float32); d1=np.full((S,S),1e9,np.float32); d2=d1.copy()
from scipy.spatial import cKDTree
PP=np.concatenate([P+[a*S,b*S] for a in(-1,0,1) for b in(-1,0,1)]); q,_=cKDTree(PP).query(np.c_[xx.ravel(),yy.ravel()],2); d1=q[:,0].reshape(S,S); d2=q[:,1].reshape(S,S)
cel=np.clip((d2-d1)/4,0,1); poe(bl(cel,1.)*.8+bl(rg.random((S,S)),1.5)*1.2,1.6)
usa('d_la'); usa('d_linho'); usa('d_couro')
# 4 mecha de fios: raiz embaixo (v=0), ponta em cima
def folha():
    s=cr.ImageSurface(cr.FORMAT_ARGB32,S*2,S*2); x=cr.Context(s); x.scale(S*2,S*2); return s,x
def pega(s): a=np.frombuffer(s.get_data(),np.uint8).reshape(S*2,S*2,4).astype(np.float32)/255; al=a[...,3]; t=np.where(al>0,a[...,2]/np.maximum(al,1e-3),0); r=lambda m:cv2.resize(m,(S,S),interpolation=cv2.INTER_AREA); al=r(al); t=r(t*a[...,3])/np.maximum(al,1e-3); return t,al
def sangra(t,a):
    k=t*(a>.5); w=(a>.5).astype(np.float32); f=np.full_like(t,.5); g=np.zeros_like(t)
    for r in(5,17,61,201): n=cv2.blur(k,(r,r)); m=cv2.blur(w,(r,r)); q=(g==0)&(m>.003); f[q]=(n/np.maximum(m,1e-5))[q]; g[q]=1
    return np.where(a>.5,t,f)
def fios(n,abre,pont,larg,curva,junta=0):
    random.seed(n)
    s,x=folha(); x.set_line_cap(cr.LINE_CAP_ROUND)
    for i in range(n):
        u=random.random(); b=.5+(u-.5)*(.92 if not junta else junta); t=.5+(u-.5)*abre+random.gauss(0,.035); y=1-pont*random.random()**1.1; c=random.gauss(0,curva); g=.12+.85*random.random()**1.2; N=26; w=larg*random.uniform(.6,1.3)
        for k in range(N):
            f0,f1=k/N,(k+1)/N; X=lambda f:b+(t-b)*f+c*math.sin(f*math.pi); x.set_source_rgb(g*(.8+.2*f0),0,0) ; x.set_source_rgb(g,g,g); x.set_line_width(w*(1-.75*f0**2)); x.move_to(X(f0),f0*y); x.line_to(X(f1),f1*y); x.stroke()
    t,a=pega(s); return sangra(t,a),a
t,a=fios(250,.86,.72,.0088,.022); poe(t,3.2,a,t)
t,a=fios(110,1.05,.62,.016,.05,.42); poe(t,2.6,a,t)
# 6 escamas
h=np.zeros((S,S),np.float32); c=S/8
for j in range(-1,18):
    for i in range(-1,10):
        cx=(i+.5*(j%2))*c; cy=j*c*.5; r=np.hypot((xx-cx)/(c*.56),(yy-cy)/(c*.62)); m=(r<1)&(yy>cy-c*.7); v=(1-r**3)*.5+.5*np.clip((yy-cy)/(c*.62)+.4,0,1); h=np.where(m,v+(.02*j%1)*0,h) if j>=0 else h
h=bl(h,1.2); poe(h,2.6,None,np.clip(.35+.65*h,0,1))
# 7 pena
s,x=folha()
for i in range(420):
    f=i/420; lado=1 if i%2 else -1; y0=.04+.9*f; w=.40*math.sin(math.pi*min(1,f*.92+.10))**.7; g=.35+.4*random.random(); x.set_source_rgb(g,g,g); x.set_line_width(.0042); 
    if random.random()<.012: continue
    x.move_to(.5,y0); x.curve_to(.5+lado*w*.5,y0+.015,.5+lado*w*.85,y0+.05,.5+lado*w,y0+.105*(1-f*.6)); x.stroke()
x.set_source_rgb(.95,.95,.95); x.move_to(.493,0); x.line_to(.507,0); x.line_to(.5,.97); x.fill(); t,a=pega(s); poe(bl(sangra(t,a),.6),3,a,sangra(t,a))
# 8 véu de tule com ramos bordados
s,x=folha(); x.set_line_width(.0022); n=30
for i in range(-n,2*n):
    for q in(1,-1): x.set_source_rgb(.55,.55,.55); x.move_to(i/n,0); x.line_to(i/n+q*1.0,1); x.stroke()
def flor(cx,cy,r,rot):
    for k in range(5):
        a=rot+k*2*math.pi/5; x.save(); x.translate(cx+math.cos(a)*r*.6,cy+math.sin(a)*r*.6); x.rotate(a); x.scale(r*.55,r*.36); x.arc(0,0,1,0,7); x.restore(); x.set_source_rgb(.92,.92,.92); x.fill()
    x.arc(cx,cy,r*.22,0,7); x.set_source_rgb(.6,.6,.6); x.fill()
for (cx,cy,r,o) in((.25,.25,.10,.2),(.75,.75,.10,.9),(.75,.25,.055,.5),(.25,.75,.055,0)):
    flor(cx,cy,r,o)
    for k in range(3):
        a=o+.6+k*2.1; x.set_line_width(.008); x.set_source_rgb(.85,.85,.85); x.move_to(cx,cy); x.curve_to(cx+math.cos(a)*r*1.6,cy+math.sin(a)*r*1.6,cx+math.cos(a+.6)*r*2,cy+math.sin(a+.6)*r*2,cx+math.cos(a+1)*r*1.9,cy+math.sin(a+1)*r*1.9); x.stroke()
t,a=pega(s); poe(bl(a*t,.7),2.5,a,sangra(t,a))
# 9 metal riscado e batido
h=bl(rg.random((S,S)),14)*9+bl(rg.random((S,S)),3)*.8
r_=np.zeros((S,S),np.float32)
for _ in range(170): p=rg.random(2)*S; an=rg.random()*6.28; l=rg.uniform(20,130); cv2.line(r_,(int(p[0]),int(p[1])),(int(p[0]+math.cos(an)*l),int(p[1]+math.sin(an)*l)),float(rg.uniform(.2,1)),1,cv2.LINE_AA)
poe(h-r_*.35,1.8)
im=np.concatenate(L,0); al=np.concatenate(A,0); D='/home/claude/real/real3d/c/'; import os; os.makedirs(D,exist_ok=True); Image.fromarray((im.clip(0,1)*255).astype(np.uint8)).save(D+'det.webp',quality=86,method=5); Image.fromarray((al.clip(0,1)*255).astype(np.uint8)).save(D+'det_a.webp',quality=86,method=5); print(im.shape,os.path.getsize(D+'det.webp')//1024,os.path.getsize(D+'det_a.webp')//1024)
v=np.concatenate([np.concatenate([np.dstack([L[k][...,2]*np.where(A[k]>.4,1,.15)]*3) for k in range(i,i+5)],1) for i in(0,5)],0); Image.fromarray((v.clip(0,1)*255).astype(np.uint8)).resize((1500,600)).save('/tmp/cam.png')
