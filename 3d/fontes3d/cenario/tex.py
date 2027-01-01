"""texturas PBR ladrilháveis feitas por conta: cor (sRGB), normal, e orm (oclusão, rugosidade, metal)"""
import numpy as np, cv2, sys
from scipy.ndimage import gaussian_filter as gf
OUT='/home/claude/realista/cena/t/'; rg=np.random.default_rng(11)
def ruido(n,b,s=None,an=(1,1)): # ruído periódico: expoente b, escala mínima
    f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f*an[0],f*an[1]); r=np.hypot(fx,fy); r[0,0]=1; a=r**-b
    if s: a*=np.exp(-(r/s)**2)
    a[0,0]=0; z=np.fft.ifft2(np.fft.fft2(rg.normal(size=(n,n)))*a).real; return (z-z.mean())/z.std()
def banda(n,c,l,an=(1,1)):
    f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f*an[0],f*an[1]); r=np.hypot(fx,fy); a=np.exp(-((r-c)/l)**2); z=np.fft.ifft2(np.fft.fft2(rg.normal(size=(n,n)))*a).real; return z/z.std()
w=lambda z,s: gf(z,s,mode='wrap')
def normal(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n*.5+.5
def cav(h,s,k): return np.clip(1-(w(h,s)-h)*k,.25,1)
def grava(nome,cor,h,k,rug,met=0,ao=None,q=88,cavs=(6,1.0)):
    n=h.shape[0]; ao=cav(h,*cavs) if ao is None else ao
    def sv(a,t,q=q): cv2.imwrite(f'{OUT}{nome}_{t}.webp',(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
    if cor is not None: sv(np.clip(cor,0,1)**(1/2.2),'c')
    sv(normal(h,k),'n',92); sv(np.dstack([ao,np.broadcast_to(np.clip(rug,.04,1),h.shape),np.broadcast_to(met,h.shape)]),'o'); print(nome,flush=True)
L=lambda *c: np.array(c,float)
mix=lambda a,b,t: a*(1-t[...,None])+b*t[...,None]
S,C,pi=np.sin,np.cos,np.pi
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
N=1024; y,x=np.mgrid[0:N,0:N]/N
def damasco():
    # uma célula ogival e outra deslocada meia altura
    def motivo(u,v): # u em -.5..5, v em -.5...5, espelhado
        a=np.abs(u); m=np.zeros_like(a)
        th=np.arctan2(a,v+.02); r=np.hypot(a,(v+.02))
        pal=.17+.075*np.abs(C(th*5))**.6-.03*np.abs(th)/pi; m=np.maximum(m,st(.012,-.004,r-pal)*(v>-.13)); m=np.minimum(m,1-st(.010,.0,np.abs(r-pal*.62))*1); m=np.minimum(m,1-st(.008,.0,np.abs(a-.0))*(r<pal*.55)*(v>0))
        for (cx,cy,rx,ry,g) in ((.17,-.12,.085,.032,.8),(.11,-.215,.07,.026,.35),(.245,.02,.06,.024,1.25),(.085,.27,.055,.02,1.0),(.05,-.31,.045,.018,.1)):
            q=(a-cx)*C(g)+(v-cy)*S(g); p=-(a-cx)*S(g)+(v-cy)*C(g); d=(q/rx)**2+((p-.35*q*q/rx)/ry)**2; m=np.maximum(m,st(1.12,.9,d)*(1-st(.10,.0,np.abs(p-.35*q*q/rx)/ry)*(np.abs(q/rx)<.8)))
        m=np.maximum(m,st(.05,.038,np.hypot(a,(v-.36)*.8))); m=np.maximum(m,st(.010,.004,np.abs(a-.018*S(v*30)))*(v<-.1)*(v>-.42))
        og=.46*np.abs(C(v*pi))**.62; b=np.abs(a-og); m=np.maximum(m,st(.026,.016,b)*(1-st(.009,.004,b))); m=np.maximum(m,st(.030,.022,np.hypot(a-.46*np.abs(C(v*pi))**.62,((v*12)%1-.5)/12*1.0)))
        return m
    X=x*2; Y=y*1.25*1.0; Y=y*1; m=np.zeros((N,N))
    for ox,oy in ((0,0),(.5,.5)): u=((x*2+ox)%1)-.5; v=((y+oy)%1)-.5; mm=motivo(u,-v); m=np.where((np.abs(u)<.46*np.abs(C(v*pi))**.62+.03),np.maximum(m,mm),m)
    m=w(m,.8); fio=S(y*N*pi*.5)*.5+.5; fio2=S(x*N*pi*.5+pi*(np.floor(y*N/2)%2))*.5+.5; g=ruido(N,1.1); var=ruido(N,1.6)
    h=m*1.6+fio*.35*(1-m)+fio2*.3*m+.12*g; cor=mix(L(.075,.0035,.008),L(.17,.009,.018),m)*(1+.10*g+.16*var)[...,None]*(.86+.14*fio)[...,None]; suj=st(.4,2.2,ruido(N,1.9)); cor*=(1-.4*suj)[...,None]
    grava('damasco',cor,h,1.1,.74-.33*m+.05*g,cavs=(3,.25))
def nogueira():
    d=ruido(N,1.9,an=(1,8.33333)); aneis=S((x*13+d*.55+.05*S(y*2*pi))*2*pi); f=banda(N,150,60,an=(1,20)); p=st(.9,2.0,banda(N,210,70,an=(1,22.2222))); lig=ruido(N,1.5,an=(1,3.33333)); v=.5+.28*aneis+.12*f+.12*lig; cor=mix(L(.035,.0135,.006),L(.155,.066,.028),np.clip(v,0,1)); cor*=(1-.55*p)[...,None]; ris=st(2.6,3.2,banda(N,60,25,an=(3,1)))
    grava('nogueira',cor*(1-.25*ris)[...,None],-p*1.2+.18*f-.5*ris,1.0,.36+.10*lig*.5+.22*p+.2*ris+.05*f)
def veios(esc,sem):
    a=ruido(N,1.7); b=ruido(N,1.9); z=np.zeros((N,N))
    for k,l in ((0,.035),(1.1,.02),(-1.2,.022),(.55,.012)): z=np.maximum(z,np.exp(-np.abs(a*.8+b*.35-k)/l)*(1 if l>.03 else .7))
    return w(z,.6)
def marmore():
    ax,ay=np.floor(x*2),np.floor(y*2); par=(ax+ay)%2; fx=(x*2)%1; fy=(y*2)%1; bd=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy)); irr=.0018*ruido(N,1.2); lasca=st(.4,1.7,ruido(N,1.3))*.010; junta=st(.0065,.0025,bd-irr-lasca*(bd<.03))
    v1,v2=veios(1,1),veios(1,2); n=ruido(N,1.5); n2=ruido(N,1.1)
    a=mix(L(.012,.011,.012),L(.36,.31,.24),v1*.75)*(1+.35*n)[...,None]; b=mix(L(.125,.018,.014),L(.46,.33,.27),v2*.8)*(1+.28*n)[...,None]; b=mix(b,L(.05,.008,.008),st(.6,1.8,ruido(N,1.6)))
    cor=np.where(par[...,None]>0,a,b); tr=np.exp(-np.abs(ruido(N,1.75)*1.0)/.012)*st(.3,1.2,ruido(N,1.9)); cor*=(1-.75*tr)[...,None]; cor=mix(cor,L(.028,.022,.018),junta); ris=st(2.2,3.0,banda(N,130,50,an=(6,1)))+st(2.3,3.1,banda(N,130,50,an=(1,4))); gasto=st(-.6,1.6,ruido(N,1.8))
    tilt=(np.sin(ax*3.1+ay*1.7)*(fx-.5)+np.cos(ax*2.3+ay*4.1)*(fy-.5))*1.6
    h=-junta*5+st(0,.03,bd)*1.2+tilt-tr*2.2+.10*n2-.25*ris; grava('marmore',cor,h,.9,np.clip(.13+.20*gasto+.6*junta+.35*tr+.10*ris+.03*n2,.07,1),cavs=(5,.22))
def coluna():
    v=veios(1,3); n=ruido(N,1.7); n2=ruido(N,1.1); cor=mix(L(.52,.44,.33),L(.24,.19,.15),np.clip(v*.75+.12*n,0,1))*(1+.09*n2)[...,None]; suj=st(.3,2,ruido(N,1.8)); cor*=(1-.35*suj)[...,None]; grava('coluna',cor,.25*n2-v*.6,.8,.24+.12*suj+.08*v)
def ouro():
    n=ruido(N,1.3); m=banda(N,26,14); f=ruido(N,.9); g=st(1.35,2.4,n+.35*m); fol=st(.018,.0,np.abs(((x*5+.03*n)%1)-.0))*.5; h=.9*m+.5*n+.16*f-1.0*g; cor=mix(L(.93,.60,.21),L(.68,.35,.095),st(-1,1.5,ruido(N,1.7))); cor=mix(cor,L(.085,.028,.016),g*.85); grava('ouro',cor,h,.55,.27+.10*np.abs(m)*.5+.42*g+.04*f,1-.85*g)
def tapete():
    p=np.abs(x-.5)*2; v=y; c=np.tile(L(.115,.004,.008),(N,N,1)); 
    def pinta(m,q): 
        nonlocal c; c=mix(c,q,np.clip(m,0,1))
    au=L(.42,.23,.062); esc=L(.018,.006,.009); pinta(st(.735,.745,p)*(1-st(.955,.965,p)),esc)
    for a in (.725,.965,.985): pinta(st(.012,.006,np.abs(p-a)),au)
    vv=(v*6)%1-.5; q=(p-.85)/.095; r=np.hypot(q,vv*1.5); th=np.arctan2(vv*1.5,q); pinta(st(.03,-.03,r-(.42+.2*C(th*8)))*(r>.16)+(r<.09),au); pinta(st(.05,.0,np.abs(q-.0-.55*S(v*12*pi)))*(r>.7)*(np.abs(q)<.95),L(.30,.02,.022))
    for oy in (0,.5): u=(p)*1.35; k=((v*2+oy)%1-.5)*1.15; r=np.hypot(u,k); th=np.arctan2(k,u); pinta(st(.02,-.01,np.abs(r-(.33+.07*np.abs(C(th*4))))-.012)*(p<.7),L(.33,.15,.045)*.75); pinta(st(.02,-.01,r-(.15+.07*C(th*8)))*(r>.05),L(.36,.17,.05)*.8)
    pelo=banda(N,300,90); t=ruido(N,1.7); gasto=st(.62,.1,p+.10*t)*st(-1.2,1.3,ruido(N,1.6)); c*=(1+.22*pelo+.12*t)[...,None]; c=mix(c,L(.13,.045,.034),gasto*.38); fio=S(y*N*pi/3.0); grava('tapete',c,.8*pelo+.35*fio+.3*t-gasto*.4,1.0,.93-.04*pelo,cavs=(3,.35))
def veludo(): n=ruido(N,1.9,an=(1.6,.6)); f=banda(N,330,90); grava('veludo',np.ones((N,N,3))*(.5+.10*n+.06*f)[...,None],1.6*n+.35*f,1.0,.8+.04*n)
def det(nome,h,k,rug=.5): 
    n=normal(h,k); cv2.imwrite(OUT+nome+'.webp',(n*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90]); print(nome,flush=True)
def detalhes():
    global N,x,y; N=512; y,x=np.mgrid[0:N,0:N]/N; n=ruido(N,1.2)
    q=32; det('d_la',np.abs(S((x*q+y*q)*pi))**.8*.9*(.8+.2*np.abs(S((x*q-y*q)*pi*2)))+.35*banda(N,120,50)+.2*n,1.1)
    q=40; u=S(x*q*pi*2/2)**2; v=S(y*q*pi*2/2)**2; ch=(np.floor(x*q)+np.floor(y*q))%2; det('d_linho',np.where(ch>0,u,v)*1.1+.35*n,1.2)
    pts=rg.random((900,2)); from scipy.spatial import cKDTree
    t=cKDTree(np.concatenate([pts+[a,b] for a in(-1,0,1) for b in(-1,0,1)])); d,_=t.query(np.c_[x.ravel(),y.ravel()],k=2); e=(d[:,1]-d[:,0]).reshape(N,N)*30; det('d_couro',1.6*np.minimum(1,e*1.6)**.6+.35*n+.15*banda(N,150,60),1.6)
    pts=rg.random((2600,2)); t=cKDTree(np.concatenate([pts+[a,b] for a in(-1,0,1) for b in(-1,0,1)])); d,_=t.query(np.c_[x.ravel(),y.ravel()],k=2); e=(d[:,1]-d[:,0]).reshape(N,N)*50; pr=np.exp(-(d[:,0].reshape(N,N)*150)**2); det('d_pele',.9*np.minimum(1,e*1.2)**.7-1.3*pr*(rg.random((1,))+.5)+.4*banda(N,40,20)+.2*n,1.1)
    det('d_cabelo',1.3*banda(N,70,34,an=(1,33.3333))+1.0*banda(N,150,50,an=(1,33.3333))+.7*banda(N,24,10,an=(1,20)),1.7)
if __name__=='__main__':
    for f in (sys.argv[1:] or ['damasco','nogueira','marmore','coluna','ouro','tapete','veludo','detalhes']): globals()[f]()
