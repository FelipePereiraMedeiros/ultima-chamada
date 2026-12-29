# relevo miúdo por tipo de superfície: RG relevo, B claro/escuro, e o recorte à parte
import numpy as np, cv2, cairocffi as cr, math, random
from PIL import Image
import os,sys; RAIZ=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../real3d'); T=RAIZ+'/t/'  # python3 camadas.py [pasta real3d]
S=512; rg=np.random.default_rng(3); random.seed(5); L=[]; A=[]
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
def mechas(sem,m,n,larg,base,topo,solto,bamb,cheio,raiz):
    """m mechas lado a lado que se fecham em ponta. n fios por mecha; base/topo: onde a ponta mais curta e a mais longa terminam; solto: fios avulsos; bamb: ondulação; cheio: até onde a mecha segue larga"""
    random.seed(sem); s,x=folha(); x.set_line_cap(cr.LINE_CAP_ROUND); ks=[(k+.5)/m for k in range(m)]; alt=[base+(topo-base)*((k*.618+.37*(sem%3))%1) for k in range(m)]; alt[m//2]=topo; dv=[(.5+(c-.5)*.80)+random.gauss(0,.35/m) for c in ks]; ph=[random.uniform(0,6.3) for _ in ks]; L_=[]
    for j in range(m):
        for i in range(n): L_.append((j,random.uniform(-1,1),random.random(),1))
    for i in range(solto): L_.append((random.randrange(m),random.uniform(-1.6,1.6),random.random(),0))
    random.shuffle(L_)
    for j,u,g,pre in L_:
        c=ks[j]; y=alt[j]*(1-.30*abs(u)**1.5*random.random()-.05*random.random()) if pre else random.uniform(.6,.97); g=.10+.80*g**1.1; w=larg*random.uniform(.6,1.25); N=30; fe=random.uniform(.0,.10); r0=raiz*random.random()**1.3; b0=.5+(c+u*.62/m-.5)*.93; gg=random.gauss(0,.012)
        def X(f):
            t=f*y; a=max(0,min(1,(t-cheio*alt[j])/(alt[j]*(1-cheio)+1e-6))); a=a*a*(3-2*a); lar=(1-a)*(.62/m)+fe/m*a; ce=c+(dv[j]-c)*t+bamb*math.sin(ph[j]+t*4.2)*t; return ((1-t)**2*b0+(1-(1-t)**2)*(ce+u*lar)) if pre else ce+u*(.55/m)*(1+1.2*t)+gg*math.sin(t*9+j)
        for k in range(N): f0,f1=r0+k/N*(1-r0),r0+(k+1)/N*(1-r0); q=g*(.72+.5*f0*(1-.3*f0)); x.set_source_rgb(q,q,q); x.set_line_width(w*(1-.80*f0**2.2)); x.move_to(X(f0),f0*y); x.line_to(X(f1),f1*y); x.stroke()
    t,a=pega(s); return sangra(t,a),a
t,a=mechas(11,5,120,.0070,.70,.99,26,.022,.30,.10); poe(t,3.0,a,t)   # 4 cabelo comprido
t,a=mechas(4,6,44,.0095,.62,.99,20,.020,.05,.34); poe(t,2.8,a,t)     # 5 pelo de bicho: seis pontas de tamanhos diferentes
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
im=np.concatenate(L,0); al=np.concatenate(A,0); D=RAIZ+'/c/'; os.makedirs(D,exist_ok=True); Image.fromarray((im.clip(0,1)*255).astype(np.uint8)).save(D+'det.webp',quality=86,method=5); Image.fromarray((al.clip(0,1)*255).astype(np.uint8)).save(D+'det_a.webp',quality=86,method=5); print(im.shape,os.path.getsize(D+'det.webp')//1024,os.path.getsize(D+'det_a.webp')//1024)
v=np.concatenate([np.concatenate([np.dstack([L[k][...,2]*np.where(A[k]>.4,1,.15)]*3) for k in range(i,i+5)],1) for i in(0,5)],0); Image.fromarray((v.clip(0,1)*255).astype(np.uint8)).resize((1500,600)).save('/tmp/cam.png')
